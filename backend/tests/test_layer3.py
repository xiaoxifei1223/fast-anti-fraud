import sqlite3
from pathlib import Path

import networkx as nx
import pytest

from app.layer3.reviewer import BatchReviewer


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def reviewer(db_path: Path):
    return BatchReviewer(db_path=str(db_path))


def seed_transactions(conn: sqlite3.Connection) -> None:
    rows = [
        ("tx_1", "acc_a", "dev_1", "ip_1", 0),
        ("tx_2", "acc_b", "dev_1", "ip_1", 1),
        ("tx_3", "acc_c", "dev_1", "ip_2", 1),
        ("tx_4", "acc_d", "dev_2", "ip_3", 0),
        ("tx_5", "acc_e", "dev_3", "ip_4", 0),
    ]
    conn.executemany(
        """
        INSERT INTO transactions (txn_id, account_id, device_id, ip, final_action, timestamp)
        VALUES (?, ?, ?, ?, ?, '2026-06-29T10:00:00')
        """,
        [(r[0], r[1], r[2], r[3], "REJECT" if r[4] else "APPROVE") for r in rows],
    )
    conn.commit()


def test_build_graph_connects_shared_device(reviewer, db_path):
    from app.db import init_db

    conn = init_db(db_path)
    seed_transactions(conn)
    conn.close()

    reviewer.load_date("2026-06-29")
    assert reviewer.G.has_edge("acc_a", "dev_1")
    assert reviewer.G.has_edge("acc_b", "dev_1")
    assert reviewer.G.has_edge("acc_c", "dev_1")
    # All three accounts should be reachable through the shared device.
    assert nx.has_path(reviewer.G, "acc_a", "acc_c")


def test_calc_fraud_rate(reviewer, db_path):
    from app.db import init_db

    conn = init_db(db_path)
    seed_transactions(conn)
    conn.close()

    reviewer.load_date("2026-06-29")
    rate = reviewer.calc_fraud_rate({"acc_a", "acc_b", "acc_c"})
    # acc_a=0, acc_b=1, acc_c=1 -> 2/3
    assert rate == pytest.approx(2 / 3)


def test_find_suspicious_communities(reviewer, db_path):
    from app.db import init_db

    conn = init_db(db_path)
    seed_transactions(conn)
    conn.close()

    reviewer.load_date("2026-06-29")
    suspicious = reviewer.find_suspicious(threshold=0.3)
    assert len(suspicious) >= 1
    members = set(suspicious[0]["members"])
    assert "acc_b" in members or "acc_c" in members


def test_save_review_report(reviewer, db_path):
    from app.db import init_db

    conn = init_db(db_path)
    seed_transactions(conn)
    conn.close()

    reviewer.load_date("2026-06-29")
    suspicious = reviewer.find_suspicious(threshold=0.3)
    reviewer.save_review("2026-06-29", suspicious)

    conn = sqlite3.connect(db_path)
    row = conn.execute("SELECT * FROM review_reports WHERE date = ?", ("2026-06-29",)).fetchone()
    conn.close()
    assert row is not None
