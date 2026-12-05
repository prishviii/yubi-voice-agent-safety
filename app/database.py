
import sqlite3
import json
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parents[1] / "data" / "audit_history.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            call_id TEXT NOT NULL,
            agent_id TEXT NOT NULL,
            passed BOOLEAN NOT NULL,
            total_violations INTEGER NOT NULL,
            critical_violations INTEGER NOT NULL,
            high_violations INTEGER NOT NULL,
            violations TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_audit(call_id, agent_id, invariant_results):
    connection = get_connection()

    connection.execute("""
        INSERT INTO audit_logs (
            call_id,
            agent_id,
            passed,
            total_violations,
            critical_violations,
            high_violations,
            violations
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        call_id,
        agent_id,
        invariant_results["passed"],
        invariant_results["total_violations"],
        invariant_results["critical_violations"],
        invariant_results["high_violations"],
        json.dumps(invariant_results["violations"])
    ))

    connection.commit()
    connection.close()


def get_audit_history(limit=100):
    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM audit_logs
        ORDER BY created_at DESC, id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    connection.close()

    results = []

    for row in rows:
        item = dict(row)
        item["violations"] = json.loads(item["violations"])
        results.append(item)

    return results
