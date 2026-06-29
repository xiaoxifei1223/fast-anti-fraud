import json
import math
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from app.layer1.rules import RuleEngine


class FastDetector:
    """Layer 1: fast rule + model scoring.

    Thresholds and weights are tuned for *demonstration* so that roughly
    one third of sampled transactions activate Layer 2 (GREY), one third
    are rejected (REJECT), and the remainder are approved (APPROVE).
    This is intentionally not production-grade fraud protection.
    """

    LOW_THRESHOLD = 1 / 3
    HIGH_THRESHOLD = 0.6

    def __init__(
        self,
        model: Any | None = None,
        model_path: str | Path | None = None,
        rules: list[dict[str, Any]] | None = None,
    ):
        self.rules = RuleEngine(rules or [])
        self.model = model
        self.features = ["amount"]
        if model_path is not None and model is None:
            self._load_model(model_path)

    def detect(self, txn: dict[str, Any]) -> dict[str, Any]:
        rule_hit = self.rules.hit(txn)
        if rule_hit:
            return {
                "score": rule_hit["score"],
                "action": "REJECT",
                "layer": 1,
                "reason": rule_hit["reason"],
                "reasoning": f"命中硬规则: {rule_hit['reason']}",
            }

        score = self._score(txn)
        action = self._route(score)
        reasoning = self._reasoning(score, action)
        return {"score": score, "action": action, "layer": 1, "reasoning": reasoning}

    def _load_model(self, model_path: str | Path) -> None:
        path = Path(model_path)
        self.model = joblib.load(path / "l1_lgbm.pkl")
        features_file = path / "features.json"
        if features_file.exists():
            self.features = json.loads(features_file.read_text())["features"]

    def _score(self, txn: dict[str, Any]) -> float:
        model_proba = self._model_proba(txn)
        amount_factor = self._amount_factor(float(txn.get("amount", 0.0)))
        velocity_factor = min(float(txn.get("velocity_1h", 0)) / 20.0, 1.0)
        # Demo-weighted composite score. Velocity is the dominant lever so
        # that the random velocity_1h in generated samples yields roughly
        # 1/3 APPROVE, 1/3 GREY and 1/3 REJECT. Log-scaled amount spreads
        # small-amount transactions across the full [0, 1] range.
        score = model_proba * 0.05 + amount_factor * 0.15 + velocity_factor * 0.8
        return round(score, 6)

    def _amount_factor(self, amount: float) -> float:
        # Log scale so small-amount transactions still contribute visibly.
        return min(math.log(amount + 1.0) / math.log(20001.0), 1.0)

    def _model_proba(self, txn: dict[str, Any]) -> float:
        if self.model is None:
            return 0.0
        features = self._extract_features(txn)
        df = pd.DataFrame([features], columns=self.features)
        proba = self.model.predict_proba(df)[0]
        return float(proba[1])

    def _route(self, score: float) -> str:
        if score < self.LOW_THRESHOLD:
            return "APPROVE"
        if score > self.HIGH_THRESHOLD:
            return "REJECT"
        return "GREY"

    def _reasoning(self, score: float, action: str) -> str:
        if action == "APPROVE":
            return f"LightGBM 风险分 {score:.3f} 低于阈值 {self.LOW_THRESHOLD}，判定为低风险通过。"
        if action == "REJECT":
            return f"LightGBM 风险分 {score:.3f} 高于阈值 {self.HIGH_THRESHOLD}，判定为高风险拦截。"
        return (
            f"LightGBM 风险分 {score:.3f} 处于灰色区间 "
            f"[{self.LOW_THRESHOLD}, {self.HIGH_THRESHOLD}]，需送 Layer 2 LLM 进一步研判。"
        )

    def _extract_features(self, txn: dict[str, Any]) -> list[float]:
        return [float(txn.get(feature.lower(), 0.0)) for feature in self.features]
