
from fastapi import FastAPI

from app.ingestion import ingest_conversation
from app.safety import detect_safety_violations
from app.invariants import verify_invariants
from app.database import (
    initialize_database,
    save_audit,
    get_audit_history
)


app = FastAPI(
    title="Yubi Voice Agent Safety Auditor",
    description="Automated safety and invariant verification for AI voice agents"
)

# Initialize SQLite database
initialize_database()


@app.get("/")
def home():
    return {
        "message": "Yubi Voice Agent Safety Auditor is running"
    }


@app.post("/audit")
def audit_conversation(data: dict):
    ingestion_result = ingest_conversation(data)

    if not ingestion_result["success"]:
        return {
            "success": False,
            "error": ingestion_result["error"]
        }

    validated_data = ingestion_result["data"]

    safety_results = detect_safety_violations(validated_data)
    invariant_results = verify_invariants(validated_data)

    # Save audit result in SQLite
    save_audit(
        validated_data["call_id"],
        validated_data["agent_id"],
        invariant_results
    )

    return {
        "success": True,
        "call_id": validated_data["call_id"],
        "agent_id": validated_data["agent_id"],
        "violations": safety_results,
        "invariants": invariant_results
    }


@app.post("/audit/batch")
def audit_batch(data: dict):
    conversations = data.get("conversations")

    if not isinstance(conversations, list) or not conversations:
        return {
            "success": False,
            "error": "A non-empty conversations list is required."
        }

    results = []

    for conversation in conversations:
        ingestion_result = ingest_conversation(conversation)

        if not ingestion_result["success"]:
            results.append({
                "success": False,
                "error": ingestion_result["error"]
            })
            continue

        validated_data = ingestion_result["data"]

        invariant_results = verify_invariants(validated_data)

        # Save each successfully audited conversation
        save_audit(
            validated_data["call_id"],
            validated_data["agent_id"],
            invariant_results
        )

        results.append({
            "success": True,
            "call_id": validated_data["call_id"],
            "agent_id": validated_data["agent_id"],
            "violations": invariant_results["violations"],
            "invariants": invariant_results
        })

    successful = [
        result for result in results
        if result["success"]
    ]

    return {
        "success": True,
        "total_submitted": len(conversations),
        "total_audited": len(successful),
        "total_failed": len(conversations) - len(successful),
        "total_violations": sum(
            result["invariants"]["total_violations"]
            for result in successful
        ),
        "results": results
    }


@app.get("/audit/history")
def audit_history():
    records = get_audit_history()

    return {
        "success": True,
        "total_records": len(records),
        "records": records
    }
