from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TransactionIn(BaseModel):
    txn_id: str
    account_id: str
    amount: float
    merchant: str
    device_id: str
    ip: str
    location: str
    timestamp: datetime = Field(default_factory=utc_now)
    velocity_1h: int = 0
    time: float = 0.0
    v1: float = 0.0
    v2: float = 0.0
    v3: float = 0.0
    v4: float = 0.0
    v5: float = 0.0
    v6: float = 0.0
    v7: float = 0.0
    v8: float = 0.0
    v9: float = 0.0
    v10: float = 0.0
    v11: float = 0.0
    v12: float = 0.0
    v13: float = 0.0
    v14: float = 0.0
    v15: float = 0.0
    v16: float = 0.0
    v17: float = 0.0
    v18: float = 0.0
    v19: float = 0.0
    v20: float = 0.0
    v21: float = 0.0
    v22: float = 0.0
    v23: float = 0.0
    v24: float = 0.0
    v25: float = 0.0
    v26: float = 0.0
    v27: float = 0.0
    v28: float = 0.0


class DetectionOut(BaseModel):
    txn_id: str
    l1_score: float
    l1_action: str
    l1_reasoning: Optional[str] = None
    l2_score: Optional[float] = None
    l2_action: Optional[str] = None
    l2_reasoning: Optional[str] = None
    final_action: str
