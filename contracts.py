from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class MemoryStation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    station_index: int = Field(..., ge=1, le=20)
    landmark_name: str = Field(..., min_length=2, max_length=80)
    concept_title: str = Field(..., min_length=2, max_length=100)
    vivid_story: str = Field(..., min_length=10, max_length=500)
    symbol_shape: Literal["crystal", "orb", "totem", "lantern"] = "crystal"
    accent_hex: str = Field(default="#38bdf8", pattern=r"^#[0-9a-fA-F]{6}$")


class MemoryPalacePlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic: str = Field(..., min_length=2, max_length=120)
    trail_theme: str = Field(..., min_length=2, max_length=120)
    atmosphere_mood: Literal["misty_dawn", "golden_forest", "twilight_ridge"] = "misty_dawn"
    stations: list[MemoryStation] = Field(..., min_length=3, max_length=12)


class ReviewRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    palace_id: int
    topic: str
    station_count: int
    interval_days: int = Field(default=1, ge=1)
    next_review_utc: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
