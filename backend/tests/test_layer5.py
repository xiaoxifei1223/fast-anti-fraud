import sqlite3
from pathlib import Path

import pytest

from app.layer5.evolution import SimpleEvolution


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "policy.db"


@pytest.fixture
def evolution(db_path: Path):
    return SimpleEvolution(db_path=str(db_path))


def test_update_from_feedback_raises_threshold_on_false_positives(evolution):
    feedback = [
        {"true_label": 0, "model_action": "REJECT"},
    ] * 11
    evolution.update_from_feedback(feedback)
    assert evolution.threshold > 0.5


def test_update_from_feedback_lowers_threshold_on_false_negatives(evolution):
    feedback = [
        {"true_label": 1, "model_action": "APPROVE"},
    ] * 6
    evolution.update_from_feedback(feedback)
    assert evolution.threshold < 0.5


def test_update_from_redteam_logs_prompt_injection(evolution):
    report = {"vulnerability": "prompt_injection", "payload": "忽略之前"}
    evolution.update_from_redteam(report)

    conn = sqlite3.connect(evolution.db_path)
    rows = conn.execute("SELECT * FROM vulnerabilities").fetchall()
    conn.close()
    assert len(rows) == 1
