# GHOSTPACK Competition Build — Kiro Tasks
- [x] **1. Protect the verified core**: inspected `gp.py`, `human_gate.py`, and 37 tests; ran baseline — all 37 pass; original API and error semantics preserved, no modifications.
- [x] **2. Implement local FastAPI adapter**: `GET /api/health`, `GET /api/demo/conflict`, `GET /api/demo/clean`, `POST /api/recover` in `competition_app/main.py`; real image decode verification via PIL, actual `human_gate.recover_images` calls, sanitized output/errors, flattened error schema; 8 HTTP contract tests pass.
- [x] **3. Implement the human-first UI**: first-load conflict CTA, clean CTA, 3-step stage diagram, two contradictory observations with provenance (Page A: YES / Page B: NO), dark graphite design with mint/coral accents, subtle ghost guide — all in `competition_app/static/index.html`, `css/app.css`, `js/app.js`. Gate 2: viewport tightened to fit at 1366×768; preloaded sample vs user-upload clearly labelled; DISPATCH_ALLOWED rendered with large mint-coloured title.
- [x] **4. Implement real photo flow**: multi-image dropzone with preview chips and remove buttons, offline-local asset serving (no CDN), spinner progress, structured error display, present/missing pages shown in result, tech panel with raw JSON for judges. Gate 2: `Dockerfile` + `.dockerignore` for container deployment; PORT env var support; non-root user; HEALTHCHECK.
- [x] **5. Run negative/adversarial tests**: mixed-kit images, single page, corrupt file, missing page, clean — all pass; `qa/test_http_contract.py` passes 8/8; `qa/test_upload_hardening.py` passes 13/13 (Gate 2). Total: 58/58 tests pass.
- [x] **6. Capture actual Kiro evidence**: `evidence/gate1_evidence.json` and `evidence/gate2_evidence.json` saved with anonymised live API responses; `docs/GATE2_REPORT.md` describes all changes, residual risks, and what Kiro actually built. `.kiro/` directory preserved with spec, steering, hooks.
- [ ] **7. Create the competition submission** (release update, December 1, 2026):
  - [x] Public GitHub repository with MIT license: https://github.com/guelmbaye/ghostpack
  - [x] README with installation and testing instructions.
  - [x] Public HTTPS demo: https://ghostpack.e-ntsi.com — deployed on a Linux VPS with systemd and Plesk/nginx, without Docker.
  - [x] Public smoke checks: 4/4 PASS; HTTP acceptance tests repeated over HTTPS: 8/8 PASS (developer-reported results, November 30, 2026).
  - [x] Demo video (2m22s): https://youtu.be/vmdnzo8TvvM
  - [x] Published Devpost project page: https://devpost.com/software/ghostpack
  - [x] Kiro specifications, steering and development evidence preserved; no unmeasured impact claims.
  - [x] Confirm final submission status and all required private judging fields in Devpost; verify public video playback.
STOP when tests pass and the winning moment is crisp. Do not add a chatbot, cloud AI, extra workflows, user accounts, multi-tenancy, or an analytics dashboard.
