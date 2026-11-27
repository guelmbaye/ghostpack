---
inclusion: always
---
# Repository structure

- `gp.py`, `human_gate.py`: validated independent reference core.
- `competition_app/`: Kiro-built FastAPI routes, locally bundled HTML/CSS/JS and assets.
- `qa/`: HTTP contract tests and acceptance scripts.
- `shipment/`: synthetic cases, safe for public repo.
- `.kiro/specs/ghostpack-competition-build/`: requirements, design and tasks.
- `.kiro/steering/`: always-on product and engineering constraints.
- `.kiro/hooks/`: versioned Kiro hooks.
- `evidence/`: anonymized reproducible tests only, do not commit personal photo archives.
Use relative paths rooted in the project, pathlib, descriptive error messages, and read-only demo data.
