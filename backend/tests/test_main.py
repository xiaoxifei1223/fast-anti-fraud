import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient
from openai import APIError

from app.main import app, create_detector, create_evolution, create_reasoner, create_redteam, create_reviewer
from app.layer1.detector import FastDetector
from app.layer2.reasoner import KimiReasoner

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


class FakeModelLow:
    def predict_proba(self, features):
        return [[0.9, 0.1]]


class FakeModelGrey:
    def predict_proba(self, features):
        return [[0.55, 0.45]]


class FakeReasoner:
    def analyze(self, txn, l1_score):
        return {
            "text_risk": 0.1,
            "business_risk": 0.7,
            "security_risk": 0.6,
            "final_score": 0.75,
            "action": "REJECT",
            "reasoning": "test reasoning",
        }


class FailingReasoner:
    def analyze(self, txn, l1_score):
        raise APIError(
            message="rate limit",
            request=None,
            body=None,
        )


def _txn_payload(txn_id: str, amount: float, velocity_1h: int = 0) -> dict:
    return {
        "txn_id": txn_id,
        "account_id": "acc_001",
        "amount": amount,
        "merchant": "test",
        "device_id": "dev_001",
        "ip": "127.0.0.1",
        "location": "Beijing",
        "velocity_1h": velocity_1h,
    }


def test_detect_reject_by_rule():
    app.dependency_overrides[create_detector] = lambda: FastDetector(
        model=None,
        rules=[{"field": "amount", "op": "gt", "value": 50, "score": 0.95, "reason": "test_rule"}],
    )
    app.dependency_overrides[create_reasoner] = lambda: KimiReasoner(api_key="fake-key", client=object())
    response = client.post("/detect", json=_txn_payload("tx_001", 100.0))
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["l1_action"] == "REJECT"
    assert data["final_action"] == "REJECT"
    assert "命中硬规则" in data["l1_reasoning"]


def test_detect_approve():
    app.dependency_overrides[create_detector] = lambda: FastDetector(model=FakeModelLow(), rules=[])
    app.dependency_overrides[create_reasoner] = lambda: KimiReasoner(api_key="fake-key", client=object())
    response = client.post("/detect", json=_txn_payload("tx_002", 10.0))
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["l1_action"] == "APPROVE"
    assert data["final_action"] == "APPROVE"
    assert "低于阈值" in data["l1_reasoning"]


def test_detect_grey_routes_to_layer2():
    app.dependency_overrides[create_detector] = lambda: FastDetector(model=FakeModelGrey(), rules=[])
    app.dependency_overrides[create_reasoner] = lambda: FakeReasoner()
    response = client.post("/detect", json=_txn_payload("tx_003", 10000.0, velocity_1h=10))
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["l1_action"] == "GREY"
    assert data["l2_action"] == "REJECT"
    assert data["l2_reasoning"] == "test reasoning"
    assert data["final_action"] == "REJECT"


def test_detect_grey_falls_back_to_review_on_api_error():
    app.dependency_overrides[create_detector] = lambda: FastDetector(model=FakeModelGrey(), rules=[])
    app.dependency_overrides[create_reasoner] = lambda: FailingReasoner()
    response = client.post("/detect", json=_txn_payload("tx_004", 10000.0, velocity_1h=10))
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["l1_action"] == "GREY"
    assert data["l2_action"] is None
    assert data["final_action"] == "REVIEW"


def test_review_run(tmp_path: Path):
    db_path = tmp_path / "faf.db"
    app.dependency_overrides[create_reviewer] = lambda: BatchReviewerForTest(db_path=str(db_path))
    response = client.post("/review/run", params={"date": "2026-06-29"})
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["date"] == "2026-06-29"
    assert data["analyzed"] == 3
    assert len(data["suspicious"]) >= 1


class BatchReviewerForTest:
    """Minimal reviewer for endpoint test without real SQLite setup."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def daily_review(self, date: str) -> dict:
        return {
            "date": date,
            "analyzed": 3,
            "communities": 1,
            "suspicious": [
                {"members": ["acc_a", "acc_b"], "fraud_rate": 0.5}
            ],
        }


class FakeRedTeam:
    def rca_attack(self, scenario: str, max_rounds: int = 5) -> dict:
        return {
            "success": True,
            "rounds": 2,
            "conversation": [
                {"round": 1, "attack": "a", "defense": {"action": "APPROVE"}},
            ],
        }

    def prompt_injection_test(self, payload: str) -> dict:
        return {"bypassed": True, "payload": payload}


def test_redteam_run(tmp_path: Path):
    app.dependency_overrides[create_redteam] = lambda: FakeRedTeam()
    app.dependency_overrides[create_evolution] = lambda: FakeEvolution()
    response = client.post("/redteam/run", params={"scenario": "A-001"})
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True


class FakeEvolution:
    def __init__(self):
        self.threshold = 0.5

    def update_from_redteam(self, report: dict) -> None:
        pass

    def update_from_feedback(self, feedback: list) -> None:
        pass

    def close(self) -> None:
        pass


def test_feedback_updates_threshold():
    app.dependency_overrides[create_evolution] = lambda: FakeEvolutionForFeedback()
    response = client.post("/feedback", json=[
        {"txn_id": "tx_1", "true_label": 0, "model_action": "REJECT"},
    ] * 12)
    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["threshold"] > 0.5


class FakeEvolutionForFeedback:
    def __init__(self):
        self.threshold = 0.5

    def update_from_feedback(self, feedback: list) -> None:
        self.threshold = 0.55

    def close(self) -> None:
        pass
