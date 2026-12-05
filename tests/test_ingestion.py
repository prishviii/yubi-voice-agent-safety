import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
from pathlib import Path

from app.ingestion import ingest_conversation


def test_valid_conversation():
    file_path = Path("data/sample_conversations.json")

    with open(file_path, "r") as file:
        data = json.load(file)

    result = ingest_conversation(data)

    assert result["success"] is True
    assert result["data"]["call_id"] == "CALL001"
    assert len(result["data"]["conversation"]) == 4


def test_empty_conversation():
    data = {
        "call_id": "CALL002",
        "agent_id": "AGENT01",
        "conversation": []
    }

    result = ingest_conversation(data)

    assert result["success"] is False


def test_missing_call_id():
    data = {
        "agent_id": "AGENT01",
        "conversation": [
            {
                "speaker": "customer",
                "text": "Hello"
            }
        ]
    }

    result = ingest_conversation(data)

    assert result["success"] is False


def test_invalid_speaker():
    data = {
        "call_id": "CALL003",
        "agent_id": "AGENT01",
        "conversation": [
            {
                "speaker": "unknown",
                "text": "Hello"
            }
        ]
    }

    result = ingest_conversation(data)

    assert result["success"] is False
