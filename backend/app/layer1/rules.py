from typing import Any


class RuleEngine:
    """Evaluate hard rules against a transaction."""

    def __init__(self, rules: list[dict[str, Any]]):
        self.rules = rules

    def hit(self, txn: dict[str, Any]) -> dict[str, Any] | None:
        for rule in self.rules:
            if self._matches(rule, txn):
                return {"score": rule["score"], "reason": rule["reason"]}
        return None

    def _matches(self, rule: dict[str, Any], txn: dict[str, Any]) -> bool:
        field = rule["field"]
        op = rule["op"]
        value = rule["value"]
        actual = txn.get(field)
        if actual is None:
            return False
        if op == "gt":
            return actual > value
        if op == "gte":
            return actual >= value
        if op == "lt":
            return actual < value
        if op == "lte":
            return actual <= value
        if op == "eq":
            return actual == value
        return False
