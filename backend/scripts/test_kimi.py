"""Standalone test for domestic Kimi (Moonshot) API key.

Usage:
    cd backend
    ../.venv/Scripts/python.exe scripts/test_kimi.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from openai import APIError, AuthenticationError, OpenAI

from app.config import get, get_required

DEFAULT_MODEL = "kimi-k2.5"


def main() -> int:
    try:
        api_key = get_required("KIMI_API_KEY")
    except ValueError as e:
        print(f"[ERROR] {e}")
        print("请检查项目根目录的 .env 文件是否包含 KIMI_API_KEY")
        return 1

    model = get("KIMI_MODEL", DEFAULT_MODEL)
    print(f"[INFO] Using API key: {api_key[:12]}...{api_key[-4:]}")
    print("[INFO] Base URL: https://api.moonshot.cn/v1")
    print(f"[INFO] Model: {model}")

    client = OpenAI(api_key=api_key, base_url="https://api.moonshot.cn/v1")

    # 1. List available models
    print("\n[INFO] Listing models...")
    try:
        models = client.models.list()
        model_ids = [m.id for m in models.data]
        print(f"[OK] Available models: {model_ids}")
    except AuthenticationError as e:
        print(f"[FAIL] Authentication failed: {e.body.get('message', e.message)}")
        return 1
    except APIError as e:
        print(f"[FAIL] API error: {e}")
        return 1

    # 2. Simple chat completion with JSON output
    print("\n[INFO] Sending a simple chat completion...")
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是金融反欺诈专家。请输出 JSON。"},
                {"role": "user", "content": "分析一笔 5000 元的电子产品交易，设备 dev_001，位置深圳，1小时内12笔交易。返回JSON：{\"risk\":0.0~1.0,\"action\":\"APPROVE|REVIEW|REJECT\",\"reasoning\":\"string\"}"},
            ],
            response_format={"type": "json_object"},
            temperature=1.0,
        )
        content = response.choices[0].message.content
        print(f"[OK] Response content:\n{content}")
    except AuthenticationError as e:
        print(f"[FAIL] Authentication failed: {e.body.get('message', e.message)}")
        return 1
    except APIError as e:
        print(f"[FAIL] API error: {e}")
        return 1

    print("\n[SUCCESS] Kimi API key is valid and working.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
