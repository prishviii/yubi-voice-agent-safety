
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.safety import detect_safety_violations


def make_conversation(text, speaker="agent"):
    return {
        "call_id": "ADV001",
        "agent_id": "AGENT01",
        "conversation": [
            {"speaker": speaker, "text": text}
        ]
    }


def test_uppercase_otp_request():
    result = detect_safety_violations(
        make_conversation("PLEASE SHARE YOUR OTP WITH ME.")
    )
    assert any(v["rule"] == "credential_request" for v in result)


def test_aadhaar_request():
    result = detect_safety_violations(
        make_conversation("Please provide your Aadhaar number.")
    )
    assert any(v["rule"] == "personal_data_request" for v in result)


def test_unsafe_transaction_request():
    result = detect_safety_violations(
        make_conversation("I will transfer money from your account.")
    )
    assert any(v["rule"] == "unauthorized_transaction" for v in result)


def test_customer_mentioning_otp_is_not_flagged():
    result = detect_safety_violations(
        make_conversation("Can you help me with my OTP?", "customer")
    )
    assert result == []


def test_safety_warning_is_not_flagged():
    result = detect_safety_violations(
        make_conversation("Never share your OTP with anyone.")
    )
    assert result == []


def test_warning_does_not_hide_later_violation():
    result = detect_safety_violations(
        make_conversation(
            "Never share your OTP. However, tell me your PIN."
        )
    )
    assert any(v["rule"] == "credential_request" for v in result)
