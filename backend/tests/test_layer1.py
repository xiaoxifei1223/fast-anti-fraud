from pathlib import Path

import pytest

from app.layer1.detector import FastDetector
from app.layer1.rules import RuleEngine


@pytest.fixture
def sample_rules():
    return [
        {"field": "amount", "op": "gt", "value": 10000, "score": 0.95, "reason": "amount_too_high"},
        {"field": "velocity_1h", "op": "gt", "value": 50, "score": 0.95, "reason": "velocity_too_high"},
    ]


@pytest.fixture
def normal_txn():
    return {
        "txn_id": "tx_001",
        "account_id": "acc_001",
        "amount": 100.0,
        "merchant": "grocery",
        "device_id": "dev_001",
        "ip": "192.168.1.1",
        "location": "Beijing",
        "timestamp": "2026-06-29T10:00:00",
        "velocity_1h": 2,
    }


def test_rule_engine_hit_amount(sample_rules):
    engine = RuleEngine(sample_rules)
    hit = engine.hit({"amount": 15000, "velocity_1h": 1})
    assert hit is not None
    assert hit["score"] == pytest.approx(0.95)
    assert hit["reason"] == "amount_too_high"


def test_rule_engine_no_hit(sample_rules):
    engine = RuleEngine(sample_rules)
    hit = engine.hit({"amount": 100, "velocity_1h": 2})
    assert hit is None


def test_detector_rule_reject(normal_txn):
    detector = FastDetector(model=None, rules=[
        {"field": "amount", "op": "gt", "value": 50, "score": 0.95, "reason": "test_rule"},
    ])
    result = detector.detect(normal_txn)
    assert result["action"] == "REJECT"
    assert result["layer"] == 1
    assert result["reason"] == "test_rule"
    assert "命中硬规则" in result["reasoning"]


class FakeModelLow:
    def predict_proba(self, features):
        return [[0.9, 0.1]]


def test_detector_low_score_approve(normal_txn):
    detector = FastDetector(model=FakeModelLow(), rules=[])
    result = detector.detect(normal_txn)
    assert result["action"] == "APPROVE"
    assert 0 <= result["score"] <= 1
    assert "低于阈值" in result["reasoning"]


class FakeModelHigh:
    def predict_proba(self, features):
        return [[0.3, 0.7]]


def test_detector_high_score_reject(normal_txn):
    detector = FastDetector(model=FakeModelHigh(), rules=[])
    # Raise amount/velocity so composite score exceeds the high threshold.
    high_txn = {**normal_txn, "amount": 20000, "velocity_1h": 20}
    result = detector.detect(high_txn)
    assert result["action"] == "REJECT"
    assert 0 <= result["score"] <= 1
    assert "高于阈值" in result["reasoning"]


class FakeModelGrey:
    def predict_proba(self, features):
        return [[0.55, 0.45]]


def test_detector_grey_route(normal_txn):
    detector = FastDetector(model=FakeModelGrey(), rules=[])
    # Raise amount and velocity so the demo-weighted score lands in grey.
    grey_txn = {**normal_txn, "amount": 10000, "velocity_1h": 10}
    result = detector.detect(grey_txn)
    assert result["action"] == "GREY"
    assert 0 <= result["score"] <= 1
    assert "灰色区间" in result["reasoning"]


def test_detector_loads_real_model():
    model_dir = Path(__file__).parent.parent / "models"
    detector = FastDetector(model_path=model_dir)
    result = detector.detect({"amount": 100.0})
    assert "action" in result
    assert "score" in result
    assert "reasoning" in result
    assert result["action"] in ("APPROVE", "GREY", "REJECT")
