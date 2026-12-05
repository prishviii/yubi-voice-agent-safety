# Yubi Voice Agent Safety Auditor — Submission

## 1. Problem Definition

Autonomous voice agents can handle a large number of customer conversations, but their responses must remain safe and follow defined rules. Manually reviewing every call becomes difficult as the number of conversations increases.

The goal of this project is to build a validation system that audits voice-agent conversations, identifies potentially unsafe behaviour, and verifies whether predefined safety invariants are satisfied. The design considers a target environment of 100,000 calls per day.

## 2. Solution Approach and Use Case

I developed a modular auditing prototype using Python and FastAPI.

The system accepts individual conversations or batches of conversations, validates their structure, checks agent messages against safety rules, and returns an audit result.

The current implementation checks for:
- Requests for passwords, PINs, and OTPs.
- Requests for sensitive personal information, including Aadhaar and card numbers.
- Potentially unauthorized money transfers or withdrawals.

A Streamlit dashboard allows users to submit conversations and review audit results. SQLite is used to maintain an audit history.

## 3. User Interface

The dashboard provides:
- A JSON input area for submitting conversations.
- Audit results with violation details and severity.
- A history section to review previously audited calls.
- Summary information about recorded audits.

The interface is intended to make the auditing process accessible without requiring users to send API requests manually.

## 4. Architecture and Technical Implementation

The application is divided into independent modules:

- **Ingestion:** Pydantic validates required fields, speaker types, and conversation messages.
- **Safety detection:** Rule-based pattern matching examines agent messages.
- **Invariant verification:** Aggregates violations and determines whether an audit passes.
- **API:** FastAPI exposes single-audit, batch-audit, and history endpoints.
- **Database:** SQLite stores audit results and violation details.
- **Dashboard:** Streamlit presents audit results and historical records.

The modular structure makes individual components easier to test and extend.

## 5. Invariants, Concurrency and Edge Cases

The main invariant is that a conversation passes only when no violations are detected by the configured safety rules.

I also considered several edge cases:
- Invalid or missing conversation fields.
- Empty conversations and messages.
- Invalid speaker values.
- Customer messages mentioning credentials, which should not be treated as agent violations.
- Safety warnings followed by a separate unsafe request.
- Invalid entries within a batch, without stopping the processing of other valid entries.

The detector checks agent messages sentence by sentence. This helps prevent a safety warning in one sentence from hiding an unsafe request in a later sentence.

The API benchmark also tested concurrent requests using 10 workers. SQLite is used for persistence in this prototype; production concurrency and database scaling would require further testing.

## 6. Benchmarks and Testing

The test suite currently contains 20 tests covering ingestion, safety detection, invariant verification, batch processing, and adversarial cases.

Latest test result: **20 passed.**

Two local performance benchmarks were conducted:

| Metric | In-process | API |
|---|---:|---:|
| Conversations / requests | 10,000 | 1,000 |
| Throughput | ~180,205/sec | ~1,399/sec |
| Average latency | ~0.005 ms | ~6.81 ms |
| P95 latency | ~0.006 ms | ~24.13 ms |

The API benchmark used 10 concurrent workers and included SQLite persistence. These are local measurements under limited test conditions, not production capacity guarantees. The target of 100,000 daily calls has not yet been validated through a production-scale load test.

## 7. Trade-offs and Scalability

I chose regular expressions for the initial safety detector because they are lightweight, straightforward to test, and suitable for demonstrating the core auditing workflow.

The trade-off is that pattern matching cannot fully understand conversational context, indirect requests, or nuanced authorization. This can result in false positives and false negatives.

For a larger deployment, I would consider:
- Context-aware NLP or language-model-based classification.
- Queue-based ingestion and asynchronous processing.
- PostgreSQL for persistent, concurrent workloads.
- Horizontally scaled API workers.
- Monitoring, alerting, and larger adversarial load tests.

These are proposed improvements rather than features currently implemented.

## 8. AI Assistance Audit Log

AI assistance was used during development for:
- Discussing the system architecture and module responsibilities.
- Drafting and reviewing parts of the Python implementation.
- Identifying edge cases and developing test scenarios.
- Troubleshooting implementation and environment issues.
- Preparing documentation and reviewing benchmark interpretation.

I integrated the components, ran the application, executed the tests and benchmarks, and checked the API and dashboard behaviour. The final implementation and its limitations are documented in this repository.
