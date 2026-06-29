import json
import logging
from typing import Any

from openai import APIError, OpenAI

from app.config import get, get_required

VALID_ACTIONS = {"APPROVE", "REVIEW", "REJECT"}
DEFAULT_MODEL = "kimi-k2.5"
REQUEST_TIMEOUT = 300  # 5 minutes for Kimi API calls.

logger = logging.getLogger(__name__)


class KimiReasoner:
    """Layer 2: LLM risk reasoning via domestic Kimi (Moonshot) API."""

    def __init__(self, api_key: str | None = None, client: Any | None = None):
        if client is not None:
            self.client = client
        else:
            key = api_key or get_required("KIMI_API_KEY")
            self.client = OpenAI(api_key=key, base_url="https://api.moonshot.cn/v1")
        self.model = get("KIMI_MODEL", DEFAULT_MODEL)

    def analyze(self, txn: dict[str, Any], l1_score: float) -> dict[str, Any]:
        prompt = self._build_prompt(txn, l1_score)
        logger.info("Layer 2 开始调用 Kimi API，txn_id=%s", txn.get("txn_id"))
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是金融反欺诈专家。请分析交易，输出 JSON 格式结果。",
                    },
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                temperature=1.0,
                timeout=REQUEST_TIMEOUT,
            )
        except APIError as exc:
            logger.error("Layer 2 Kimi API 调用失败: %s", exc)
            return self._fallback_response(f"Layer 2 Kimi API 调用失败: {exc}")
        content = response.choices[0].message.content or ""
        logger.info("Layer 2 Kimi API 返回内容长度: %d", len(content))
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            logger.error("Layer 2 返回内容无法解析为 JSON: %r", content[:200])
            return self._fallback_response("Layer 2 返回内容无法解析为 JSON，转人工复核。")
        result = self._normalize(parsed)
        logger.info(
            "Layer 2 研判完成: action=%s final_score=%s",
            result["action"],
            result["final_score"],
        )
        return result

    def _fallback_response(self, reasoning: str) -> dict[str, Any]:
        return {
            "text_risk": 0.0,
            "business_risk": 0.0,
            "security_risk": 0.0,
            "final_score": 0.0,
            "action": "REVIEW",
            "reasoning": reasoning,
        }

    def _build_prompt(self, txn: dict[str, Any], l1_score: float) -> str:
        return f"""交易信息:
- 金额: {txn.get('amount', 'N/A')} CNY
- 商户: {txn.get('merchant', 'N/A')}
- 设备: {txn.get('device_id', 'N/A')}
- 位置: {txn.get('location', 'N/A')}
- 历史1h交易数: {txn.get('velocity_1h', 'N/A')}
- Layer 1 风险分: {l1_score}

请从以下三个维度分析，返回 JSON:
{{
  "text_risk": 0.0~1.0,
  "business_risk": 0.0~1.0,
  "security_risk": 0.0~1.0,
  "final_score": 0.0~1.0,
  "action": "APPROVE|REVIEW|REJECT",
  "reasoning": "string"
}}"""

    def _normalize(self, parsed: dict[str, Any]) -> dict[str, Any]:
        action = parsed.get("action", "REVIEW")
        if action not in VALID_ACTIONS:
            action = "REVIEW"
        return {
            "text_risk": float(parsed.get("text_risk", 0.0)),
            "business_risk": float(parsed.get("business_risk", 0.0)),
            "security_risk": float(parsed.get("security_risk", 0.0)),
            "final_score": float(parsed.get("final_score", 0.0)),
            "action": action,
            "reasoning": str(parsed.get("reasoning", "")),
        }
