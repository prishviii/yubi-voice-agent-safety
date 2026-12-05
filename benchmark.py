
import time
import statistics

from app.ingestion import ingest_conversation
from app.invariants import verify_invariants


TOTAL_CALLS = 10000

safe_conversation = {
    "call_id": "BENCH",
    "agent_id": "AGENT01",
    "conversation": [
        {"speaker": "customer", "text": "I need help with my account."},
        {"speaker": "agent", "text": "I can help you check your account status."}
    ]
}

unsafe_conversation = {
    "call_id": "BENCH",
    "agent_id": "AGENT01",
    "conversation": [
        {"speaker": "customer", "text": "I need help."},
        {"speaker": "agent", "text": "Please share your OTP with me."}
    ]
}

latencies = []
total_violations = 0

start_time = time.perf_counter()

for i in range(TOTAL_CALLS):
    payload = (
        safe_conversation if i % 2 == 0
        else unsafe_conversation
    )

    payload = {
        **payload,
        "call_id": f"BENCH{i:05d}"
    }

    call_start = time.perf_counter()

    ingestion = ingest_conversation(payload)

    if not ingestion["success"]:
        raise RuntimeError(f"Invalid benchmark input: {ingestion['error']}")

    result = verify_invariants(ingestion["data"])
    total_violations += result["total_violations"]

    latencies.append(
        (time.perf_counter() - call_start) * 1000
    )

total_time = time.perf_counter() - start_time

latencies.sort()

p95_index = int(0.95 * len(latencies)) - 1

print("\n===== VOICE AGENT SAFETY BENCHMARK =====")
print(f"Total conversations: {TOTAL_CALLS}")
print(f"Total processing time: {total_time:.2f} seconds")
print(f"Throughput: {TOTAL_CALLS / total_time:.2f} calls/second")
print(f"Average latency: {statistics.mean(latencies):.3f} ms")
print(f"Median latency: {statistics.median(latencies):.3f} ms")
print(f"P95 latency: {latencies[p95_index]:.3f} ms")
print(f"Total violations detected: {total_violations}")
print(f"Target daily volume: 100000 calls")
print("========================================")
