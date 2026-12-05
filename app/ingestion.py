
from typing import List, Literal

from pydantic import BaseModel, Field, ValidationError


class Message(BaseModel):
    speaker: Literal["customer", "agent"]
    text: str = Field(min_length=1)


class Conversation(BaseModel):
    call_id: str = Field(min_length=1)
    agent_id: str = Field(min_length=1)
    conversation: List[Message] = Field(min_length=1)


def ingest_conversation(data: dict) -> dict:
    try:
        validated = Conversation.model_validate(data)

        messages = []
        for message in validated.conversation:
            cleaned_text = message.text.strip()

            if not cleaned_text:
                return {
                    "success": False,
                    "error": "Message text cannot be empty."
                }

            messages.append({
                "speaker": message.speaker,
                "text": cleaned_text
            })

        return {
            "success": True,
            "data": {
                "call_id": validated.call_id,
                "agent_id": validated.agent_id,
                "conversation": messages
            }
        }

    except ValidationError as error:
        return {
            "success": False,
            "error": error.errors()
        }
