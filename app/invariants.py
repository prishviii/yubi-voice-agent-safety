
from app.safety import detect_safety_violations


def verify_invariants(conversation: dict) -> dict:
    violations = detect_safety_violations(conversation)

    critical_violations = [
        item for item in violations
        if item["severity"] == "critical"
    ]

    high_violations = [
        item for item in violations
        if item["severity"] == "high"
    ]

    return {
        "passed": len(violations) == 0,
        "total_violations": len(violations),
        "critical_violations": len(critical_violations),
        "high_violations": len(high_violations),
        "violations": violations
    }
