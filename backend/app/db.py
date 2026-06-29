import os
import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    txn_id TEXT PRIMARY KEY,
    account_id TEXT,
    amount REAL,
    merchant TEXT,
    device_id TEXT,
    ip TEXT,
    location TEXT,
    timestamp DATETIME,
    l1_score REAL,
    l1_action TEXT,
    l1_reasoning TEXT,
    l2_score REAL,
    l2_action TEXT,
    l2_reasoning TEXT,
    final_action TEXT,
    true_label INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS review_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    suspicious_accounts TEXT,
    fraud_clusters TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS redteam_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attack_type TEXT,
    success INTEGER,
    rounds INTEGER,
    conversation TEXT,
    bypass_reason TEXT,
    recommendations TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS policy (
    key TEXT PRIMARY KEY,
    value REAL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db_path() -> Path:
    return Path(os.environ.get("SQLITE_PATH", "../data/faf.db"))


def init_db(db_path: Path | str | None = None) -> sqlite3.Connection:
    if db_path is None:
        db_path = get_db_path()
    else:
        db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    _migrate_transactions(conn)
    _migrate_redteam_logs(conn)
    conn.commit()
    return conn


def _migrate_transactions(conn: sqlite3.Connection) -> None:
    """Add columns introduced in newer schema versions."""
    cols = {row[1] for row in conn.execute("PRAGMA table_info(transactions)")}
    missing = [
        ("l1_reasoning", "TEXT"),
        ("l2_reasoning", "TEXT"),
    ]
    for col, dtype in missing:
        if col not in cols:
            conn.execute(f"ALTER TABLE transactions ADD COLUMN {col} {dtype}")


def _migrate_redteam_logs(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(redteam_logs)")}
    missing = [
        ("bypass_reason", "TEXT"),
        ("recommendations", "TEXT"),
    ]
    for col, dtype in missing:
        if col not in cols:
            conn.execute(f"ALTER TABLE redteam_logs ADD COLUMN {col} {dtype}")


def _to_iso(value) -> str | None:
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def save_transaction(conn: sqlite3.Connection, txn: dict, result: dict) -> None:
    conn.execute(
        """
        INSERT OR REPLACE INTO transactions
        (txn_id, account_id, amount, merchant, device_id, ip, location, timestamp,
         l1_score, l1_action, l1_reasoning, l2_score, l2_action, l2_reasoning, final_action)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            txn["txn_id"],
            txn["account_id"],
            txn["amount"],
            txn["merchant"],
            txn["device_id"],
            txn["ip"],
            txn["location"],
            _to_iso(txn["timestamp"]),
            result["l1_score"],
            result["l1_action"],
            result.get("l1_reasoning"),
            result.get("l2_score"),
            result.get("l2_action"),
            result.get("l2_reasoning"),
            result["final_action"],
        ),
    )
    conn.commit()
