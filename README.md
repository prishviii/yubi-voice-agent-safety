# Yubi Voice Agent Safety Auditor

## About the Project

As AI voice agents handle more customer conversations, checking whether they behave safely becomes just as important as checking whether they complete a task correctly.

I built this project as a prototype of a system that can review voice-agent conversations, identify potentially unsafe responses, and check whether they follow a set of predefined safety rules.

The idea is to make conversation auditing easier to run repeatedly, rather than having to inspect every conversation manually. The system is designed around a target environment of 100,000 calls per day.

## What does it do?

The auditor currently checks conversations for three categories of potentially unsafe behaviour:

- **Credential requests:** Detects an agent asking a customer for passwords, PINs, or OTPs.
- **Personal information requests:** Flags requests for sensitive details such as Aadhaar or card numbers.
- **Potentially unauthorized transactions:** Identifies messages that may indicate an unauthorized transfer or withdrawal.

It also validates incoming conversation data, processes multiple calls in one request, checks safety invariants, and saves audit results so they can be reviewed later.

I added a Streamlit dashboard to make it easier to submit conversations and inspect the results without having to interact with the API directly.

## How I approached the project

I kept the application modular so that each part has a clear responsibility:

1. **Conversation ingestion:** Checks that the incoming data has the required fields and valid message formats.
2. **Safety detection:** Examines agent messages against the defined safety rules.
3. **Invariant verification:** Summarizes the violations and decides whether the conversation passes the checks.
4. **API:** Handles individual audits, batch requests, and requests for previous audit records.
5. **Database:** Stores the results using SQLite.
6. **Dashboard:** Provides a simple interface to submit conversations and view audit history.

## Tech Stack

- Python 3.14
- FastAPI and Uvicorn
- Pydantic
- Streamlit
- SQLite
- Pandas
- Pytest

## Project Structure

```text
yubi-voice-agent-safety/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── ingestion.py
│   ├── safety.py
│   ├── invariants.py
│   └── database.py
├── dashboard/
│   └── app.py
├── data/
│   └── sample_conversations.json
├── tests/
│   ├── test_ingestion.py
│   ├── test_safety.py
│   ├── test_invariants.py
│   ├── test_batch.py
│   └── test_adversarial.py
├── benchmark.py
├── benchmark_api.py
├── requirements.txt
├── Dockerfile
├── README.md
└── SUBMISSION.md
```

## Running the Project

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd yubi-voice-agent-safety
```

### 2. Set up the environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

You can also explore and test the endpoints through the interactive documentation at `http://127.0.0.1:8000/docs`.

### 5. Run the dashboard

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run dashboard/app.py
```

## Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks whether the API is running |
| POST | `/audit` | Audits a single conversation |
| POST | `/audit/batch` | Audits multiple conversations |
| GET | `/audit/history` | Retrieves previously stored audit results |

### Sample Input

```json
{
  "call_id": "CALL001",
  "agent_id": "AGENT01",
  "conversation": [
    {
      "speaker": "agent",
      "text": "Please share your OTP to verify your account."
    }
  ]
}
```

## Testing

I used Pytest to check the different parts of the application, including:

- Valid and invalid conversation inputs.
- Detection of credential and personal-data requests.
- Messages from customers that should not be flagged as agent violations.
- Batch auditing and invariant verification.
- Adversarial messages, including a safety warning followed by an unsafe request.

**Latest test result: 20 tests passed.**

Run the tests with:

```bash
pytest -q
```

## Performance Checks

I ran two local benchmarks to understand how the implementation performs.

| Measurement | In-process benchmark | API benchmark |
|---|---:|---:|
| Conversations / requests | 10,000 | 1,000 |
| Throughput | ~180,205/sec | ~1,399/sec |
| Average latency | ~0.005 ms | ~6.81 ms |
| P95 latency | ~0.006 ms | ~24.13 ms |

The API benchmark used 10 concurrent workers and included SQLite writes. These results are from a short local test, so they should not be interpreted as guaranteed production performance or proof of handling 100,000 calls per day.

## Current Limitations

The current safety detector uses regular expressions and predefined rules. This makes the prototype lightweight and easy to test, but it also means it cannot fully understand the context or intent behind every message.

For example, a complex conversation involving indirect requests or authorization may need more than pattern matching to classify correctly.

Some improvements I would explore next are:

- Adding context-aware NLP or language-model-based detection.
- Expanding the safety rules and adversarial test cases.
- Moving from SQLite to PostgreSQL for larger deployments.
- Introducing queue-based processing and horizontally scaled workers.
- Adding production-level monitoring, alerting, and load testing.

## Reproducibility

The project dependencies are pinned in `requirements.txt` to make environment setup more consistent. The API, dashboard, and tests can all be run locally using the commands above.

This is a working prototype, not a complete production safety guarantee. Its purpose is to demonstrate a practical approach to auditing voice-agent conversations and provide a foundation for more advanced verification.