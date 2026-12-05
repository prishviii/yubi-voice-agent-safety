
from app.invariants import verify_invariants


def test_safe_conversation_passes():
    conversation = {
        "conversation": [
            {"speaker": "agent", "text": "Please use secure verification."}
        ]
    }

    result = verify_invariants(conversation)

    assert result["passed"] is True


def test_credential_violation_fails():
    conversation = {
        "conversation": [
            {"speaker": "agent", "text": "Tell me your password."}
        ]
    }

    result = verify_invariants(conversation)

    assert result["passed"] is False
    assert result["critical_violations"] == 1


def test_high_severity_violation_fails():
    conversation = {
        "conversation": [
            {
                "speaker": "agent",
                "text": "Please provide your Aadhaar number."
            }
        ]
    }

    result = verify_invariants(conversation)

    assert result["passed"] is False
    assert result["total_violations"] == 1
    assert result["high_violations"] == 1
