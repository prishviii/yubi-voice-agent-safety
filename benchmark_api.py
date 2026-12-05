
import time
import requests
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://127.0.0.1:8000/audit"
TOTAL_CALLS = 1000
WORKERS = 10

def audit_call(i):
    payload = {
        "call_id": f"API_BENCH_{i}",
        "agent_id": "AGENT01",
        "conversation": [
            {
                "speaker": "customer",
                "text": "I need help with my account."
            },
            {
                "speaker": "agent",
                "text": (
                    "Please share your OTP with me."
                    if i % 2 else
                    "I can help you check your account status."
                )
            }
        ]
    }

    start = time.perf_counter()

    response = requests.post(
        API_URL,
        json=payload,
        timeout=30
    )

    latency = (time.perf_counter() - start) * 1000

    if response.status_code != 200:
        raise RuntimeError(
            f"Call {i} failed: {response.status_code} {response.text}"
        )

    result = response.json()

    if not result.get("success"):
        raise RuntimeError(f"Audit failed for call {i}: {result}")

    return latency, result["invariants"]["total_violations"]


latencies = []
total_violations = 0

print(f"Running {TOTAL_CALLS} API audits with {WORKERS} workers...")

start_time = time.perf_counter()

with ThreadPoolExecutor(max_workers=WORKERS) as executor:
    futures = [
        executor.submit(audit_call, i)
        for i in range(TOTAL_CALLS)
    ]

    for future in as_completed(futures):
        latency, violations = future.result()
        latencies.append(latency)
        total_violations += violations

total_time = time.perf_counter() - start_time

latencies.sort()
p95 = latencies[int(0.95 * len(latencies)) - 1]

print("\n===== END-TO-END API BENCHMARK =====")
print(f"Total API calls: {TOTAL_CALLS}")
print(f"Successful calls: {len(latencies)}")
print(f"Total time: {total_time:.2f} seconds")
print(f"Throughput: {len(latencies) / total_time:.2f} calls/second")
print(f"Average latency: {statistics.mean(latencies):.2f} ms")
print(f"Median latency: {statistics.median(latencies):.2f} ms")
print(f"P95 latency: {p95:.2f} ms")
print(f"Total violations detected: {total_violations}")
print("====================================")
