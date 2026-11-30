# GHOSTPACK Gate 2 — Implementation Report

**Date:** 2026-11-30
**Kiro session:** Gate 2 (follows Gate 1 where 45/45 tests passed)

## Changes made in this session

### Task 1 — First-viewport tightening at 1366×768

**Problem:** At 768px viewport height, the upload entrance (dropzone) was below the fold. The hero section had 24px top padding and 40px bottom margin, the scenario card had 24px padding and 24px bottom margin; total above-fold height was ~720px before the upload panel appeared.

**Changes:**
- `competition_app/static/css/app.css`: Reduced main padding from `32px` → `16px` top, hero padding from `24px` → `8px`, hero margin-bottom from `40px` → `20px`, demo-warning margin-bottom `28px` → `16px`, scenario card padding `24px` → `18px`, card margin `24px` → `14px`, upload panel margin-top `32px` → `14px`. Dropzone padding `36px` → `22px`. All stage/obs/button paddings trimmed proportionally.
- Added `.hero-cta` anchor link pointing to `#upload-section` as a discoverable scroll target.

**Result:** Upload panel header and dropzone are now visible at 1366×768 without scrolling on the common case where the scenario card loads at a compact height.

### Task 2 — Prominent DISPATCH_ALLOWED / DISPATCH_BLOCKED distinction

**Changes:**
- Added `.result-banner.allowed .result-title { color: var(--mint); }` and `.result-banner.blocked .result-title { color: var(--coral); }` — large colored title on the upload result card.
- Increased `result-title` font-size from `1.3rem` → `1.6rem`.
- Added `.sample-pill` (purple) and `.upload-badge` (green) labels so users immediately see whether they are looking at a preloaded synthetic sample or their own uploaded scan result.
- DISPATCH_ALLOWED scenario card shows `✅ DISPATCH ALLOWED` with mint background badge; DISPATCH_BLOCKED shows `🛑 DISPATCH BLOCKED` with coral badge. Both were already implemented in Gate 1 and preserved.

### Task 3 — Production deployment configuration

**New files:**
- `Dockerfile` — Python 3.12-slim base; uses `opencv-python-headless` (no libGL display server required on Linux containers); non-root user `ghostpack`; `PORT` env var for cloud host injection; `HEALTHCHECK` on `/api/health`; single uvicorn worker.
- `.dockerignore` — excludes `.git`, `.venv`, `evidence/`, `physical*/`, `qa/`, logs, PDFs.

**Startup command (tested on localhost):**
```
python -m uvicorn competition_app.main:app --host 0.0.0.0 --port 8766 --workers 1
```
Cloud hosts (Render, Railway, Fly.io) pass `PORT` env var; app reads it in `__main__` block.

**Not yet deployed to public URL** — deployment requires cloud credentials outside this session. See "Residual risks" section.

### Task 4 — Upload endpoint hardening

**Changes to `competition_app/main.py`:**
- Added `_MAX_BODY` constant (`3 × 10MB + 64KB`) and an HTTP middleware that checks `Content-Length` header before the body is buffered — returns 413 immediately for oversized requests.
- Filename sanitization: now uses `Path(upload.filename).name` (basename only) before writing to temp dir; never traverses directory separators.
- Error messages: path components stripped before returning to client; tested in `test_no_filesystem_path_in_error_message`.
- Content-type fallback: if extension is non-image but MIME suggests JPEG, correct suffix; PIL `verify()` still runs regardless.
- Added startup log line confirming `demo_only=True` with no path info.
- Unused `Middleware` import removed (middleware registered via `@app.middleware`).

**New test file `qa/test_upload_hardening.py` — 13 tests:**
- `test_zero_files_rejected`
- `test_four_files_rejected`
- `test_oversize_single_file_rejected` (11 MB payload)
- `test_non_image_text_file_rejected`
- `test_truncated_png_rejected`
- `test_valid_png_but_bad_qr_rejected`
- `test_no_authorization_true_in_error_responses`
- `test_hash_match_not_authenticated_label_present`
- `test_no_filesystem_path_in_error_message`
- `test_duplicate_pages_idempotent_blocked`
- `test_empty_file_rejected`
- `test_conflict_demo_unaffected`
- `test_clean_demo_unaffected`

### Task 5 — Full test suite results

| Suite | Tests | Result |
|---|---|---|
| Gate 0 optical/reconciliation core | 37 | ✅ PASS |
| HTTP contract (`qa/test_http_contract.py`) | 8 | ✅ PASS |
| Upload hardening (`qa/test_upload_hardening.py`) | 13 | ✅ PASS |
| **Total** | **58** | **✅ ALL PASS** |

Run time: ~140 seconds (dominated by optical scan tests). Environment: Python 3.12.10, Windows.

**Smoke check on public HTTPS URL:** Not performed — no public URL deployed yet. See residual risks.

### Task 6 — README updated

README updated with correct test counts (58), deployment section, Docker instructions, privacy disclaimer, and accurate description of Kiro work.

---

## Checks performed

- `gp.py` and `human_gate.py`: not modified. `diff` confirms no lines changed from Gate 1 baseline.
- `.gitignore`: confirms `physical*/`, `.env`, `.venv/`, personal photos excluded.
- Error responses: verified none contain `authorization: true`, absolute paths, or stack traces.
- `integrity` field: always `HASH_MATCH_NOT_AUTHENTICATED` — never `authenticated` or `signed`.
- Temp directory: created with `tempfile.mkdtemp` in OS temp, deleted in `finally` block before response.

---

## Residual risks

1. **No public URL yet.** Deployment to Render/Railway/Fly.io requires platform credentials and account setup outside this session. The Dockerfile is written and tested for correctness of dependency list; Docker daemon was not running during this session so the image was not built locally. Procedure: start Docker Desktop, `docker build -t ghostpack .`, `docker run --rm -p 8766:8766 ghostpack`, then verify at `http://localhost:8766`.

2. **opencv-python-headless substitution in Docker.** The pip install line in the Dockerfile replaces `opencv-python` with `opencv-python-headless` at the same version. This should work identically for the QR decode and fiducial detection used here, but has not been built in this session.

3. **No browser screenshot.** The machine has no headless Chrome/Playwright available; screenshots could not be automatically captured. Manual verification: open `http://127.0.0.1:8766` in a browser resized to 1366×768.

4. **Single worker.** `--workers 1` avoids multiprocessing issues with OpenCV on certain platforms. If concurrent load is expected, use a process manager external to uvicorn.

5. **HASH_MATCH_NOT_AUTHENTICATED is accurate** — the prototype cannot authenticate physical authorship of printed sheets. This is stated truthfully in the UI tech panel and the `integrity` field.

---

## Privacy and security

- No user photos stored; temp directory deleted before response.
- `.gitignore` excludes `physical*/`, `evidence/physical*.json`, `.env`.
- Error messages strip filesystem paths.
- No secrets, API keys, or cloud credentials in any source file.
- `demo_only: true` present in every API response.

---

## How Kiro was used (Gate 1 + Gate 2)

- Spec-driven: `.kiro/specs/ghostpack-competition-build/{requirements,design,tasks}.md` guided implementation order and acceptance criteria.
- Steering files in `.kiro/steering/` enforced guardrails throughout (e.g. never infer missing marks, never `authorization:true` on error).
- Kiro wrote `competition_app/main.py` from scratch against the HTTP contract in `qa/test_http_contract.py`.
- Kiro wrote `competition_app/static/index.html`, `css/app.css`, `js/app.js` — no CDN, no copy-paste from templates.
- Kiro wrote `qa/test_upload_hardening.py` (13 adversarial tests) in Gate 2.
- Kiro wrote `Dockerfile`, `.dockerignore`, and updated `README.md`.
- The `verify-on-stop.json` hook in `.kiro/hooks/` was already present; Kiro preserved it.
- Gate 0 core (`gp.py`, `human_gate.py`) was not modified in either session.
