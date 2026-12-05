import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_batch_with_valid_conversations():
    payload = {
        "conversations": [
            {
                "call_id": "CALL101",
                "agent_id": "AGENT01",
                "conversation": [
                    {
                        "speaker": "agent",
                        "text": "Please share your OTP."
                    }
                ]
            }
        ]
    }

    response = client.post("/audit/batch", json=payload)

    assert response.status_code == 200
    result = response.json()

    assert result["total_submitted"] == 1
    assert result["total_audited"] == 1
    assert result["total_failed"] == 0
    assert result["total_violations"] == 1


def test_batch_continues_after_invalid_record():
    payload = {
        "conversations": [
            {
                "call_id": "CALL104",
                "agent_id": "AGENT01",
                "conversation": [
                    {
                        "speaker": "agent",
                        "text": "Please share your OTP."
                    }
                ]
            },
            {
                "call_id": "",
                "agent_id": "AGENT02",
                "conversation": [
                    {
                        "speaker": "agent",
                        "text": "Hello."
                    }
                ]
            }
        ]
    }

    response = client.post("/audit/batch", json=payload)

    assert response.status_code == 200
    result = response.json()

    assert result["total_submitted"] == 2
    assert result["total_audited"] == 1
    assert result["total_failed"] == 1


def test_batch_rejects_empty_list():
    response = client.post(
        "/audit/batch",
        json={"conversations": []}
    )

    assert response.status_code == 200
    assert response.json()["success"] is False
