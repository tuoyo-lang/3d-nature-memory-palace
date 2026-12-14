# 3D Nature Memory Palace Agent

A lightweight Python AI agent built in **Prototype Mode** that transforms study topics into interactive 3D low-poly nature memory palaces using the Method of Loci, Three.js, Pydantic v2.14+, and SQLite spaced repetition.

## Architecture

- **`contracts.py`** — Strict Pydantic v2.14+ schemas (`MemoryStation`, `MemoryPalacePlan`, `ReviewRecord`).
- **`palace_store.py`** — Parameterized SQLite spaced-repetition store with explicit Read/Write separation.
- **`animator_tool.py`** — Deterministic Three.js 3D scene generator (low-poly terrain, atmospheric fog, clickable floating memory symbols).
- **`palace_agent.py`** — Single-model orchestrator combining Cartographer, Distiller, and Dreamweaver roles with an offline demo fallback.

## Quickstart

```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"   # Optional: falls back to offline demo if omitted
export GEMINI_MODEL="gemini-2.5-flash"      # Optional model override
python palace_agent.py
Open the generated HTML file in artifacts/palace_1.html in any browser to explore the 3D trail.

Build Mode & Security Note
Built in Prototype Mode for local, single-user creative study workflows:

Enforces Pydantic v2 output contracts, Read/Write tool separation, and parameterized SQLite queries.

Excludes local databases, .env files, and generated HTML artifacts via .gitignore.

Before multi-tenant deployment or untrusted external inputs, promote to Production Hardening Mode (RBAC gatekeeper, HITL staging, inbound/outbound injection firewalls, and hash-chained audit logs).


**Line-by-Line Explanation:**
*   Documents the 4-file architecture, one-command quickstart, and offline fallback so public visitors can run the repo in under 60 seconds.
*   Explicitly calls out **Prototype Mode** and the **Promotion Gate** so engineering reviewers see deliberate security judgment.
