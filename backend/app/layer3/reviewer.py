import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import networkx as nx

from app.db import init_db


class BatchReviewer:
    """Layer 3: T+1 batch review with graph analysis."""

    DEFAULT_THRESHOLD = 0.3

    def __init__(self, db_path: str = "data/faf.db"):
        self.db_path = db_path
        self.conn: sqlite3.Connection | None = None
        self.G = nx.Graph()
        self.transactions: list[dict[str, Any]] = []
        self.communities: list[set] = []
        self.steps: list[str] = []

    def _connect(self) -> sqlite3.Connection:
        if self.conn is None:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            self.conn = init_db(self.db_path)
        return self.conn

    def load_date(self, date: str) -> None:
        self.steps = []
        conn = self._connect()
        start = f"{date}T00:00:00"
        end = f"{date}T23:59:59"
        rows = conn.execute(
            """
            SELECT txn_id, account_id, device_id, ip, final_action
            FROM transactions
            WHERE timestamp BETWEEN ? AND ?
            """,
            (start, end),
        ).fetchall()
        self.transactions = [
            {
                "txn_id": r[0],
                "account_id": r[1],
                "device_id": r[2],
                "ip": r[3],
                "final_action": r[4],
            }
            for r in rows
        ]
        self.steps.append(f"加载 {len(self.transactions)} 笔交易")
        self._build_graph()

    def _build_graph(self) -> None:
        self.G = nx.Graph()
        account_set = set()
        device_set = set()
        ip_set = set()
        for txn in self.transactions:
            account = txn["account_id"]
            device = txn["device_id"]
            ip = txn["ip"]
            account_set.add(account)
            device_set.add(device)
            ip_set.add(ip)
            self.G.add_edge(account, device, type="device")
            self.G.add_edge(account, ip, type="ip")
        self.steps.append(
            f"构图: {len(account_set)} 账户 + {len(device_set)} 设备 + {len(ip_set)} IP "
            f"= {self.G.number_of_nodes()} 节点 / {self.G.number_of_edges()} 边"
        )

    def detect_communities(self) -> list[set]:
        if self.G.number_of_edges() == 0:
            self.communities = []
            self.steps.append("图中无边，跳过社区检测")
            return self.communities
        self.communities = nx.community.louvain_communities(self.G, seed=42)
        self.steps.append(f"Louvain 社区检测: 发现 {len(self.communities)} 个社区")
        return self.communities

    def calc_fraud_rate(self, members: set[str]) -> float:
        fraud_count = 0
        total = 0
        for txn in self.transactions:
            if txn["account_id"] in members:
                total += 1
                if txn["final_action"] == "REJECT":
                    fraud_count += 1
        if total == 0:
            return 0.0
        return fraud_count / total

    def find_suspicious(self, threshold: float = DEFAULT_THRESHOLD) -> list[dict[str, Any]]:
        communities = self.detect_communities()
        suspicious = []
        for idx, comm in enumerate(communities):
            rate = self.calc_fraud_rate(comm)
            if rate > threshold:
                suspicious.append({"id": idx, "members": sorted(comm), "fraud_rate": rate})
        self.steps.append(
            f"按欺诈率 > {threshold} 标记可疑团伙: {len(suspicious)} / {len(communities)}"
        )
        return suspicious

    def _graph_data(self) -> dict[str, Any]:
        """Return graph nodes/edges suitable for ECharts force layout."""
        node_community = {}
        for idx, comm in enumerate(self.communities):
            for node in comm:
                node_community[node] = idx

        nodes = []
        for node in self.G.nodes():
            category = "account"
            if node.startswith("dev_") or node.startswith("device_"):
                category = "device"
            elif "." in node:
                category = "ip"
            nodes.append(
                {
                    "id": node,
                    "name": node,
                    "category": category,
                    "community": node_community.get(node, -1),
                    "symbolSize": 8 if category == "account" else 5,
                }
            )

        links = [
            {"source": u, "target": v, "relation": data.get("type", "")}
            for u, v, data in self.G.edges(data=True)
        ]
        return {"nodes": nodes, "links": links}

    def save_review(self, date: str, suspicious: list[dict[str, Any]]) -> None:
        conn = self._connect()
        conn.execute(
            "INSERT INTO review_reports (date, suspicious_accounts, fraud_clusters) VALUES (?, ?, ?)",
            (
                date,
                json.dumps([s["members"] for s in suspicious]),
                json.dumps(suspicious),
            ),
        )
        conn.commit()

    def daily_review(self, date: str, threshold: float = DEFAULT_THRESHOLD) -> dict[str, Any]:
        self.load_date(date)
        suspicious = self.find_suspicious(threshold)
        self.save_review(date, suspicious)
        graph = self._graph_data()
        return {
            "date": date,
            "analyzed": len(self.transactions),
            "nodes": len(graph["nodes"]),
            "edges": len(graph["links"]),
            "communities": len(self.communities),
            "suspicious": suspicious,
            "graph": graph,
            "steps": self.steps,
        }

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None
