# Yubi Voice Agent Safety Auditor — Submission

**Problem Number & Title:** Problem 4 — AI Voice Agent Safety & Invariant Verification
**Candidate Name:** Prishvi Dalal
**Institution & Roll Identifier:** VIT Bhopal University — 23bai11295
**GitHub Repository Link:** https://github.com/prishviii/yubi-voice-agent-safety
**Target Commit Hash:** 54b3735cd40b5fdcfad0bcb43da0ea9892dbc1e9

## 1. Problem Definition

Autonomous voice agents can handle large volumes of customer conversations, but their responses must remain safe and comply with defined policies. Manually reviewing every call becomes difficult at scale.

This project provides a prototype that validates voice-agent conversations, detects potentially unsafe responses, and checks whether predefined safety invariants are satisfied. The design considers a target of 100,000 calls per day.

## 2. Solution Approach and Use Case

The system accepts individual conversations or batches, validates their structure, checks agent messages against configured safety rules, and stores the audit results.

**User workflow:**
1. An auditor submits a conversation through the dashboard or API.
2. The ingestion module validates its fields and message formats.
3. The safety detector examines agent messages for credential requests, sensitive personal-information requests, and potentially unauthorized transactions.
4. The invariant verifier determines whether violations were detected.
5. The result is returned and saved for later review.

The dashboard provides a simpler alternative to submitting API requests manually. Batch processing allows multiple conversations to be checked in one request.

## 3. User Interface Design

The Streamlit dashboard includes:
- A JSON input area for submitting conversations.
- Audit results with violation details and severity.
- An audit-history section.
- Summary information about recorded audits.

FastAPI also provides interactive API documentation for testing endpoints.

## 4. System Architecture & Technical Approach

The application uses Python, FastAPI, Pydantic, SQLite, and Streamlit.

- **Ingestion:** Pydantic models validate required fields, message structure, and speaker types.
- **Detection:** Regular expressions identify configured safety patterns in agent messages.
- **Invariant verification:** Aggregates detected violations and determines the audit outcome.
- **API:** Provides single-audit, batch-audit, and history endpoints.
- **Persistence:** SQLite stores audit results and violation details.
- **Dashboard:** Displays audit outcomes and historical records.

The detector uses sentence-level checks and configured negation patterns. This is lightweight and testable, but it is not a semantic language-understanding system.

## 5. Invariants, Concurrency & Edge Conditions

The primary invariant is that a conversation passes only when no violations are detected by the configured rules.

The automated tests cover:
- Missing or invalid conversation fields.
- Empty conversations and messages.
- Invalid speaker values.
- Credential mentions in customer messages.
- Safety warnings followed by unsafe requests in the same message.
- Invalid batch entries without stopping valid entries.

The detector checks sentences independently so that a warning in one sentence does not hide an unsafe request in another. The API benchmark also used 10 concurrent workers. SQLite persistence was tested locally, not under production-scale contention.

## 6. Empirical Benchmarks & Performance Metrics

The test suite contains 20 tests. Latest result: **20 passed**.

Two local benchmarks produced the following results:

| Metric | In-process | API |
|---|---:|---:|
| Conversations / requests | 10,000 | 1,000 |
| Throughput | ~180,205/sec | ~1,399/sec |
| Average latency | ~0.005 ms | ~6.81 ms |
| P95 latency | ~0.006 ms | ~24.13 ms |

The API benchmark used 10 concurrent workers and included SQLite writes. These were short local tests on the development machine; they are not production capacity guarantees. The 100,000-calls-per-day target has not been validated through a production-scale load test.

## 7. Trade-Off Analysis & Scalability Limits

Regular expressions were selected because they are lightweight, easy to test, and suitable for a first working prototype. However, they can miss indirect or context-dependent requests and may produce false positives.

At 10× the tested API workload, likely bottlenecks include SQLite write contention, database growth, and limited application-worker capacity. I would address these through PostgreSQL, asynchronous queue-based ingestion, horizontally scaled API workers, and monitoring. A larger adversarial load test would be required to measure the actual limits before deployment.

These are proposed improvements, not implemented features.

## 8. AI Assistance Audit Log

AI assistance was used for architecture discussions, implementation suggestions, test-case ideas, debugging, and documentation.

One flawed assumption arose during safety-detector development: an initial negation check could skip an entire message when it contained a safety warning. This could hide a later unsafe request in the same message. I identified the issue with an adversarial example and changed the detector to examine sentences independently. A regression test now checks that a warning followed by a request for a PIN is still flagged.

I ran the tests, benchmarks, and application locally and reviewed the implementation's limitations before documenting the results.