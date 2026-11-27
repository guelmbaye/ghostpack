---
inclusion: always
---
# Technology choices and constraints

Existing evidence-backed Python core: `gp.py`, `human_gate.py`, `oracle_shipment.py`; do not rewrite unless a newly observed failure demands it. Preserve regression tests. Kiro writes a new FastAPI adapter and web UI in `competition_app/`.
All recovery operations must work without outbound network access after packages have been installed. No CDN fonts/scripts, no cloud LLM calls. Use small simple dependencies and same Python environment.
File input: 2 or 3 JPEG/PNG scans, max 10MB each, only in OS-temp for duration of request; no storage by default. Never handle arbitrary filesystem paths from remote clients. Structured errors; fail closed.
Use Git history to demonstrate actual code developed through Kiro. `.kiro/` must not be ignored.
