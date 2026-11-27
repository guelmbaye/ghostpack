# GHOSTPACK Competition Build — Kiro Tasks

All tasks below are **unchecked** deliberately. Kiro should implement and check them with committed evidence; prewritten specs do not count as Kiro usage.

- [ ] **1. Protect the verified core**: inspect `gp.py`, `human_gate.py`, the 37 tests; run original tests, record baseline; preserve original API and error semantics.
- [ ] **2. Implement local FastAPI adapter**: `GET /api/health`, `GET /api/demo/conflict`, `GET /api/demo/clean`, `POST /api/recover`; use real image decoding and `human_gate.recover_images`, sanitize output and errors, never fake data. Add API unit tests.
- [ ] **3. Implement the human-first UI**: first-load conflict and clean CTAs, stage diagram, two contradictory observations with provenance, dark readable visual design, subtle ghost feedback.
- [ ] **4. Implement real photo flow**: multi-image drop zone, preview, scan, progress, error states, show which pages present/missing, full offline-local runtime after install. Add UI tests.
- [ ] **5. Run negative/adversarial tests**: mixed-kit images, single page, ambiguous marks, duplicate image, malformed payload, no arbitrary authorization; run `qa/test_http_contract.py` against started app.
- [ ] **6. Capture actual Kiro evidence**: screenshot the spec task execution, files changed through Kiro, logs from hook runs, tests; commit `.kiro` without secrets or private photos.
- [ ] **7. Create the competition submission**: public repo, MIT license or another OSI license, concise README, public video <3 min, demo/test-build access, Devpost description and Built With Kiro; no fake impact metrics.

STOP when tests pass and the winning moment is crisp. Do not add a chatbot, cloud AI, extra workflows, user accounts, multi-tenancy, or an analytics dashboard.
