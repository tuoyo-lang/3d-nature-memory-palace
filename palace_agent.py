from __future__ import annotations

import os
from pathlib import Path
from contracts import MemoryPalacePlan, MemoryStation
from animator_tool import render_3d_palace_html
from palace_store import PalaceStore

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
ARTIFACTS_DIR = Path("artifacts")


def _load_api_key() -> str | None:
    """Read GEMINI_API_KEY from env or Colab Secrets without hardcoding."""
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        from google.colab import userdata  # type: ignore

        return userdata.get("GEMINI_API_KEY")
    except Exception:
        return None


def _offline_demo_plan(topic: str) -> MemoryPalacePlan:
    """Deterministic fallback so Prototype Mode runs even without an API key."""
    return MemoryPalacePlan(
        topic=topic,
        trail_theme="Misty Pine Ridge Trail",
        atmosphere_mood="misty_dawn",
        stations=[
            MemoryStation(
                station_index=1,
                landmark_name="Mossy Stone Arch",
                concept_title="Pydantic Output Contracts",
                vivid_story="A glowing blue crystal blocks the stone arch, only parting when every traveler presents a strictly typed passport.",
                symbol_shape="crystal",
                accent_hex="#38bdf8",
            ),
            MemoryStation(
                station_index=2,
                landmark_name="Whispering Creek Bridge",
                concept_title="Read vs. Write Tool Separation",
                vivid_story="A golden orb hovers over the creek, splitting clear reading water to the left and gated writing currents to the right.",
                symbol_shape="orb",
                accent_hex="#fbbf24",
            ),
            MemoryStation(
                station_index=3,
                landmark_name="Lantern Lookout Peak",
                concept_title="Spaced Repetition Recall",
                vivid_story="A tall violet totem pulses at the summit, reigniting each memory trail right before the fog can erase it.",
                symbol_shape="totem",
                accent_hex="#a78bfa",
            ),
        ],
    )


def generate_palace_plan(topic: str) -> MemoryPalacePlan:
    """Single-model Prototype Mode call: Cartographer + Distiller + Dreamweaver."""
    api_key = _load_api_key()
    if not api_key:
        print("[Prototype Mode] GEMINI_API_KEY not found; using deterministic offline demo plan.")
        return _offline_demo_plan(topic)

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    prompt = (
        f"Act as Cartographer, Distiller, and Dreamweaver. Build a 3D Nature Memory Palace "
        f"for the topic: '{topic}'. Return 3 to 5 memorable nature trail stations with vivid, "
        f"concrete imagery linking each landmark to a core concept."
    )
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MemoryPalacePlan,
        ),
    )
    return MemoryPalacePlan.model_validate_json(response.text)


def run_pipeline(topic: str) -> None:
    store = PalaceStore(ARTIFACTS_DIR / "palace.db")
    plan = generate_palace_plan(topic)
    record = store.save_palace(plan)
    html_path = render_3d_palace_html(plan, ARTIFACTS_DIR / f"palace_{record.palace_id}.html")

    print(f"Created Palace #{record.palace_id}: {plan.topic} ({plan.trail_theme})")
    print(f"Stations: {record.station_count} | Next Review (UTC): {record.next_review_utc}")
    print(f"3D Scene saved to: {html_path.resolve()}")
    print(f"Total stored palaces (Read Tool check): {len(store.list_palaces())}")


if __name__ == "__main__":
    run_pipeline("Core Principles of Deterministic AI Agents")
