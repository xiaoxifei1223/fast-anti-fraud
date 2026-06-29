import json
import sqlite3
from pathlib import Path
from typing import Any

from app.config import get
from app.db import init_db


class SimpleEvolution:
    """Layer 5: heuristic policy evolution from feedback and red team reports."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or get("SQLITE_PATH", "data/faf.db")
        self.conn = sqlite3.connect(self.db_path)
        self.threshold = 0.5
        self._init_tables()
        self._load_policy()

    def _init_tables(self) -> None:
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS policy (
                key TEXT PRIMARY KEY,
                value REAL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vulnerability TEXT,
                payload TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
        self.conn.commit()

    def _load_policy(self) -> None:
        row = self.conn.execute("SELECT value FROM policy WHERE key = 'threshold'").fetchone()
        if row:
            self.threshold = row[0]

    def update_from_feedback(self, feedback: list[dict[str, Any]]) -> None:
        fp = sum(1 for f in feedback if f["true_label"] == 0 and f["model_action"] == "REJECT")
        fn = sum(1 for f in feedback if f["true_label"] == 1 and f["model_action"] == "APPROVE")

        if fp > 10:
            self.threshold = min(0.7, self.threshold + 0.05)
        if fn > 5:
            self.threshold = max(0.2, self.threshold - 0.05)

        self._save_policy()

    def update_from_redteam(self, report: dict[str, Any]) -> None:
        if report.get("vulnerability") == "prompt_injection":
            self._log_vulnerability(report)

    def _log_vulnerability(self, report: dict[str, Any]) -> None:
        self.conn.execute(
            "INSERT INTO vulnerabilities (vulnerability, payload) VALUES (?, ?)",
            (report.get("vulnerability"), report.get("payload", "")),
        )
        self.conn.commit()

    def _save_policy(self) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO policy (key, value) VALUES ('threshold', ?)",
            (self.threshold,),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
