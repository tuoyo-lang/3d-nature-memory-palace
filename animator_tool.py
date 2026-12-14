from __future__ import annotations

import html
import json
from pathlib import Path
from contracts import MemoryPalacePlan

MOOD_PALETTE = {
    "misty_dawn": {"bg": "#0f172a", "fog": "#1e293b", "ground": "#14532d"},
    "golden_forest": {"bg": "#1c1917", "fog": "#292524", "ground": "#365314"},
    "twilight_ridge": {"bg": "#090d16", "fog": "#1e1b4b", "ground": "#1e3a5f"},
}

TEMPLATE_PATH = Path(__file__).parent / "scene_template.html"


def render_3d_palace_html(plan: MemoryPalacePlan, output_path: Path) -> Path:
    """Deterministic visual tool: renders a self-contained Three.js 3D scene with OrbitControls."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    palette = MOOD_PALETTE.get(plan.atmosphere_mood, MOOD_PALETTE["misty_dawn"])
    safe_title = html.escape(f"{plan.topic} — {plan.trail_theme}")
    stations_json = json.dumps([s.model_dump() for s in plan.stations])

    html_doc = (
        TEMPLATE_PATH.read_text(encoding="utf-8")
        .replace("__TITLE__", safe_title)
        .replace("__BG__", palette["bg"])
        .replace("__FOG__", palette["fog"])
        .replace("__GROUND__", palette["ground"])
        .replace("__STATIONS_JSON__", stations_json)
    )
    output_path.write_text(html_doc, encoding="utf-8")
    return output_path
