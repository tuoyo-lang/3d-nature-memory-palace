from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from contracts import MemoryPalacePlan, ReviewRecord


class PalaceStore:
    """Deterministic SQLite store with explicit read/write separation."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS palaces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    trail_theme TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    interval_days INTEGER NOT NULL DEFAULT 1,
                    next_review_utc TEXT NOT NULL,
                    created_utc TEXT NOT NULL
                )
                """
            )
            conn.commit()

    # --- WRITE TOOL ---
    def save_palace(self, plan: MemoryPalacePlan) -> ReviewRecord:
        now = datetime.now(timezone.utc)
        next_review = (now + timedelta(days=1)).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO palaces (topic, trail_theme, plan_json, interval_days, next_review_utc, created_utc)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    plan.topic,
                    plan.trail_theme,
                    plan.model_dump_json(),
                    1,
                    next_review,
                    now.isoformat(),
                ),
            )
            conn.commit()
            palace_id = int(cursor.lastrowid)
        return ReviewRecord(
            palace_id=palace_id,
            topic=plan.topic,
            station_count=len(plan.stations),
            interval_days=1,
            next_review_utc=next_review,
        )

    # --- READ TOOL ---
    def list_palaces(self) -> list[ReviewRecord]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, topic, plan_json, interval_days, next_review_utc
                FROM palaces
                ORDER BY id DESC
                """
            ).fetchall()
        records: list[ReviewRecord] = []
        for row_id, topic, plan_json, interval_days, next_review_utc in rows:
            station_count = len(json.loads(plan_json).get("stations", []))
            records.append(
                ReviewRecord(
                    palace_id=row_id,
                    topic=topic,
                    station_count=station_count,
                    interval_days=interval_days,
                    next_review_utc=next_review_utc,
                )
            )
        return records
