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

    # --- WRITE TOOLS ---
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

    def update_review_schedule(self, palace_id: int, passed: bool) -> ReviewRecord:
        """Double interval_days (capped at 30) on pass; reset to 1 day on miss."""
        now = datetime.now(timezone.utc)
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT topic, plan_json, interval_days FROM palaces WHERE id = ?",
                (palace_id,),
            ).fetchone()
            if not row:
                raise ValueError(f"Palace #{palace_id} not found.")

            topic, plan_json, current_interval = row
            new_interval = min(current_interval * 2, 30) if passed else 1
            next_review = (now + timedelta(days=new_interval)).isoformat()

            conn.execute(
                """
                UPDATE palaces
                SET interval_days = ?, next_review_utc = ?
                WHERE id = ?
                """,
                (new_interval, next_review, palace_id),
            )
            conn.commit()

        station_count = len(json.loads(plan_json).get("stations", []))
        return ReviewRecord(
            palace_id=palace_id,
            topic=topic,
            station_count=station_count,
            interval_days=new_interval,
            next_review_utc=next_review,
        )

    # --- READ TOOLS ---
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

    def get_palace_plan(self, palace_id: int) -> MemoryPalacePlan:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT plan_json FROM palaces WHERE id = ?",
                (palace_id,),
            ).fetchone()
        if not row:
            raise ValueError(f"Palace #{palace_id} not found.")
        return MemoryPalacePlan.model_validate_json(row[0])
