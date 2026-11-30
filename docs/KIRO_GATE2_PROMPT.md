# GHOSTPACK — Kiro Gate 2 instruction (paste into Kiro IDE)

Context: GHOSTPACK Gate 1 has been implemented with Kiro. The app works at `http://127.0.0.1:8766`, and the creator observed 45/45 full tests PASS plus 8/8 HTTP contract tests PASS. The verified Python optical/reconciliation engine MUST NOT be rewritten.

## Goal
Prepare a genuinely deployable, publicly testable, safe **training-only** competition demo for Kiroween 2026, and improve only high-impact UX issues. Category: Frankenstein.

## Read first
- `.kiro/specs/ghostpack-competition-build/requirements.md`, `design.md`, `tasks.md`
- `.kiro/steering/`, `.kiro/hooks/`
- Actual `competition_app/` implementation and `qa/test_http_contract.py`
- `docs/DEVPOST_INTRO.md` and `docs/VIDEO_2M40_STORYBOARD.md`

## Tasks (execute sequentially, not just plan)
1. Tighten the first viewport at 1366×768: hero + conflict + obvious demo action and photo-upload entrance should be discoverable without excessive scrolling. Keep current visual identity. Present the difference between *preloaded sample* and *actual user-upload scan*.
2. Ensure importing a clean kit gives a visually prominent `DISPATCH_ALLOWED` (training-only) and conflict gives `DISPATCH_BLOCKED` with Page A YES versus Page B NO. Show missing evidence as UNKNOWN, never infer.
3. Inspect the real dependencies, paths, and application process; create a minimal production deployment configuration suitable for the selected host (Docker + reverse proxy or other real Python host). Do **not** assume a Next.js static-only deployment is sufficient for FastAPI or OpenCV. Bind to the host-provided PORT, use headless OpenCV and health checks as needed, no privileged process. Document the tested startup command.
4. Harden the **public upload endpoint** without redesigning it: bound max count/bytes, explicit file-type validation, safe image decoding, no persistent user-photo storage, no secrets in logs, predictable client error messages; add regression tests for altered/oversize uploads and failures. Avoid describing prototype hashes as authentic signatures.
5. Re-run the entire test suite and HTTP contract on the built application. Run the read-only smoke check on the **public HTTPS** URL after deploying, not only on localhost.
6. Update README with tested public demo URL, test instructions, README hero pitch, platform requirements, licensing, privacy disclaimer and how Kiro was actually used (with specific paths and actual examples). Do not fabricate Kiro session evidence or claims of competitive advantage.

## Out of scope
No login, chatbot, multi-tenant SaaS, new workflow scenarios, database, payments, external APIs, or visual rewrite. Do not add decorative material unrelated to user clarity.

## Required evidence
- Before/after screenshots at 1366×768 and narrow mobile width
- Real tests outputs and actual public URL with date
- `.kiro/` directory committed; actual Kiro iteration/hook proof if used
- Repository privacy/security inspection
- A brief `docs/GATE2_REPORT.md` describing changes, checks, failures, residual risks

Stop and explain precisely if deployment requires credentials or infrastructure access. Never claim deployed until tested at its public URL.
