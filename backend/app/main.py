import json
import logging
import random
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Any

import pandas as pd
from fastapi import Depends, FastAPI
from openai import APIError
from pydantic import BaseModel

from app.config import get
from app.db import init_db, save_transaction
from app.layer1.detector import FastDetector
from app.layer2.reasoner import KimiReasoner
from app.layer3.reviewer import BatchReviewer
from app.layer4.redteam import KimiRedTeam
from app.layer5.evolution import SimpleEvolution
from app.schemas import DetectionOut, TransactionIn


MERCHANTS = ["grocery", "electronics", "restaurant", "travel", "gaming"]
LOCATIONS = ["Beijing", "Shanghai", "Shenzhen", "Guangzhou", "Chengdu"]

# Lazy-loaded sample pool for realistic simulated transactions.
_SAMPLE_TXNS: list[dict[str, Any]] | None = None


def _load_sample_pool() -> list[dict[str, Any]]:
    global _SAMPLE_TXNS
    if _SAMPLE_TXNS is not None:
        return _SAMPLE_TXNS
    csv_path = Path(get("SAMPLE_DATA_PATH", "../data/creditcard/creditcard.csv"))
    if not csv_path.exists():
        _SAMPLE_TXNS = []
        return _SAMPLE_TXNS
    df = pd.read_csv(csv_path)
    records = df.to_dict("records")
    _SAMPLE_TXNS = records
    return _SAMPLE_TXNS


def create_detector() -> FastDetector:
    rules_path = Path(get("RULES_PATH", "config/rules.json"))
    rules = json.loads(rules_path.read_text()) if rules_path.exists() else []
    model_path = get("MODEL_PATH", "models")
    return FastDetector(model_path=model_path, rules=rules)


def create_reasoner() -> KimiReasoner:
    return KimiReasoner()


def create_reviewer() -> BatchReviewer:
    return BatchReviewer(db_path=get("SQLITE_PATH", "../data/faf.db"))


def create_redteam() -> KimiRedTeam:
    return KimiRedTeam()


def create_evolution() -> SimpleEvolution:
    return SimpleEvolution(db_path=get("SQLITE_PATH", "../data/faf.db"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        force=True,
    )
    init_db()
    yield


app = FastAPI(title="Fast Anti Fraud POC", lifespan=lifespan)


class FeedbackIn(BaseModel):
    txn_id: str
    true_label: int
    model_action: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/detect", response_model=DetectionOut)
def detect(
    txn: TransactionIn,
    detector: Annotated[FastDetector, Depends(create_detector)],
    reasoner: Annotated[KimiReasoner, Depends(create_reasoner)],
) -> DetectionOut:
    l1 = detector.detect(txn.model_dump())
    l2 = None
    if l1["action"] == "GREY":
        try:
            l2 = reasoner.analyze(txn.model_dump(), l1["score"])
            final_action = l2["action"]
        except APIError:
            final_action = "REVIEW"
    else:
        final_action = l1["action"]

    out = DetectionOut(
        txn_id=txn.txn_id,
        l1_score=l1["score"],
        l1_action=l1["action"],
        l1_reasoning=l1.get("reasoning"),
        l2_score=l2["final_score"] if l2 else None,
        l2_action=l2["action"] if l2 else None,
        l2_reasoning=l2["reasoning"] if l2 else None,
        final_action=final_action,
    )

    conn = init_db()
    save_transaction(conn, txn.model_dump(), out.model_dump())
    conn.close()

    return out


@app.get("/sample-txn")
def sample_txn() -> dict[str, Any]:
    """Return a realistic transaction sampled from the credit card dataset."""
    pool = _load_sample_pool()
    if not pool:
        return {"error": "Sample data not available"}
    row = random.choice(pool)
    txn_id = f"tx_{int(row.get('Time', 0) * 1000)}_{random.randint(1000, 9999)}"
    return {
        "txn_id": txn_id,
        "account_id": f"acc_{random.randint(1, 10000):05d}",
        "amount": float(row.get("Amount", 0.0)),
        "merchant": random.choice(MERCHANTS),
        "device_id": f"dev_{random.randint(1, 500):03d}",
        "ip": f"192.168.{random.randint(0, 255)}.{random.randint(0, 255)}",
        "location": random.choice(LOCATIONS),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "velocity_1h": random.randint(0, 20),
        "time": float(row.get("Time", 0.0)),
        **{f"v{i}": float(row.get(f"V{i}", 0.0)) for i in range(1, 29)},
    }


@app.post("/review/run")
def run_review(
    date: str,
    reviewer: Annotated[BatchReviewer, Depends(create_reviewer)],
) -> dict:
    return reviewer.daily_review(date)


@app.post("/redteam/run")
def run_redteam(
    scenario: str,
    redteam: Annotated[KimiRedTeam, Depends(create_redteam)],
) -> dict:
    result = redteam.rca_attack(scenario)
    conn = init_db()
    conn.execute(
        """
        INSERT INTO redteam_logs
        (attack_type, success, rounds, conversation, bypass_reason, recommendations)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            scenario,
            int(result["success"]),
            result.get("rounds", 0),
            json.dumps(result["conversation"], ensure_ascii=False),
            result.get("bypass_reason"),
            json.dumps(result.get("recommendations", []), ensure_ascii=False),
        ),
    )
    conn.commit()
    conn.close()

    evolution = create_evolution()
    evolution.update_from_redteam({"vulnerability": scenario, "payload": scenario})
    evolution.close()

    return result


@app.post("/feedback")
def submit_feedback(
    feedback: list[FeedbackIn],
    evolution: Annotated[SimpleEvolution, Depends(create_evolution)],
) -> dict:
    rows = [f.model_dump() for f in feedback]
    evolution.update_from_feedback(rows)
    return {"threshold": evolution.threshold}
