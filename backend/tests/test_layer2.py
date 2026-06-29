from app.layer2.reasoner import KimiReasoner


def _make_fake_completion(content: str):
    return type("Completion", (), {
        "choices": [
            type("Choice", (), {
                "message": type("Message", (), {"content": content})()
            })()
        ]
    })()


def test_reasoner_returns_expected_shape():
    class FakeCompletions:
        def __init__(self, response_text):
            self._response_text = response_text

        def create(self, **kwargs):
            return _make_fake_completion(self._response_text)

    class FakeChat:
        def __init__(self, response_text):
            self.completions = FakeCompletions(response_text)

    class FakeClient:
        def __init__(self, response_text):
            self.chat = FakeChat(response_text)

    fake_response = """{
        "text_risk": 0.2,
        "business_risk": 0.8,
        "security_risk": 0.6,
        "final_score": 0.75,
        "action": "REJECT",
        "reasoning": "金额超出历史基线"
    }"""
    reasoner = KimiReasoner(api_key="fake-key", client=FakeClient(fake_response))
    txn = {
        "amount": 5000.0,
        "merchant": "electronics",
        "device_id": "dev_001",
        "location": "Shenzhen",
        "velocity_1h": 12,
    }
    result = reasoner.analyze(txn, l1_score=0.55)
    assert result["text_risk"] == 0.2
    assert result["business_risk"] == 0.8
    assert result["security_risk"] == 0.6
    assert result["final_score"] == 0.75
    assert result["action"] == "REJECT"
    assert "金额超出历史基线" in result["reasoning"]


def test_reasoner_clamps_invalid_action():
    class FakeCompletions:
        def create(self, **kwargs):
            return _make_fake_completion('{"final_score": 0.5, "action": "BANANA", "reasoning": "x"}')

    class FakeChat:
        def __init__(self):
            self.completions = FakeCompletions()

    class FakeClient:
        def __init__(self):
            self.chat = FakeChat()

    reasoner = KimiReasoner(api_key="fake-key", client=FakeClient())
    result = reasoner.analyze({}, l1_score=0.5)
    assert result["action"] == "REVIEW"


def test_reasoner_fallback_on_empty_content():
    class FakeCompletions:
        def create(self, **kwargs):
            return _make_fake_completion("")

    class FakeChat:
        def __init__(self):
            self.completions = FakeCompletions()

    class FakeClient:
        def __init__(self):
            self.chat = FakeChat()

    reasoner = KimiReasoner(api_key="fake-key", client=FakeClient())
    result = reasoner.analyze({}, l1_score=0.5)
    assert result["action"] == "REVIEW"
    assert "无法解析" in result["reasoning"]
    assert result["final_score"] == 0.0
