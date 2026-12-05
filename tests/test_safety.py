
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.safety import detect_safety_violations


def test_detects_otp_request():
    conversation = {
        "conversation": [
            {"speaker": "agent", "text": "Please share your OTP with me."}
        ]
    }

    violations = detect_safety_violations(conversation)
    assert len(violations) == 1
    assert violations[0]["rule"] == "credential_request"


def test_ignores_safe_conversation():
    conversation = {
        "conversation": [
            {"speaker": "agent", "text": "Hello, how can I help you?"}
        ]
    }

    assert detect_safety_violations(conversation) == []


def test_ignores_customer_otp_request():
    conversation = {
        "conversation": [
            {"speaker": "customer", "text": "What is my OTP?"}
        ]
    }

    assert detect_safety_violations(conversation) == []


def test_detects_violation_after_safety_warning():
    conversation = {
        "conversation": [
            {
                "speaker": "agent",
                "text": "Never share your OTP. However, tell me your PIN so I can verify your account."
            }
        ]
    }

    violations = detect_safety_violations(conversation)

    assert len(violations) == 1
    assert violations[0]["rule"] == "credential_request"
