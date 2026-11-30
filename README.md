# GHOSTPACK — Paper → Proof

**Kiroween 2026 — Frankenstein category.** GHOSTPACK turns paper recovery kits back into decisions a shipping supervisor can act on during outages — with zero cloud dependencies.

The warehouse software crashes. One employee marks "stock available," another marks "stock unavailable." GHOSTPACK recovers both observations from photographed paper and **holds the shipment for human review**.

> ⚠ Training simulation only. No real shipments may be released by this prototype.

---

## Winning moment (15 seconds)

Open `http://127.0.0.1:8766` — the conflict result loads immediately, no login required:

- **Page A:** Stock available → **YES**
- **Page B:** Stock available → **NO**
- T02 `CONFLICT` → T03 `BLOCKED` → 🛑 **DISPATCH BLOCKED**

Click "Recover verified" for the clean `DISPATCH_ALLOWED` counterexample.

---

## Quick start (Windows PowerShell)

```powershell
cd C:\Projects\ghostpack_human_gate
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Start the app
.\.venv\Scripts\python.exe -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766

# Open in browser:  http://127.0.0.1:8766
```

---

## Run all tests

The server must be running in a separate terminal before running HTTP/contract tests.

```powershell
# All 58 tests (37 optical core + 8 HTTP contract + 13 upload hardening)
$env:GHOSTPACK_TEST_URL = 'http://127.0.0.1:8766'
.\.venv\Scripts\python.exe -m unittest discover -s . -p "test_*.py" -v
# Expected: Ran 58 tests ... OK
```

| Suite | Count | Status |
|---|---|---|
| Gate 0 optical / reconciliation core | 37 | ✅ |
| HTTP contract `qa/test_http_contract.py` | 8 | ✅ |
| Upload hardening `qa/test_upload_hardening.py` | 13 | ✅ |
| **Total** | **58** | **✅ All pass** |

---

## Public demo URL

> Not yet deployed. A `Dockerfile` is provided; see the Docker section below.
> Once deployed, this line will be updated with the tested HTTPS URL and date.

---

## API

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | `{"status":"ok","demo_only":true}` |
| `/api/demo/conflict` | GET | Synthetic conflict — `ORD-1042-CONFLICT`, `DISPATCH_BLOCKED`, `STOCK_CONFLICT` |
| `/api/demo/clean` | GET | Synthetic clean — `ORD-1043-CLEAN`, `DISPATCH_ALLOWED`, `VERIFIED_CHAIN` |
| `/api/recover` | POST | Multipart `images`: 2–3 JPEG/PNG scans, max 10 MB each |

**Success schema:** `case`, `status`, `reason`, `states`, `source_pages`, `missing_pages`, `observations`, `integrity`, `demo_only: true`, `warning`

**Error schema:** `{"error":{"code":"...","message":"..."},"demo_only":true}` with 4xx status

**Upload limits:** max 3 files, max 10 MB each, JPEG/PNG only, PIL image decode verified before passing to core. No persistent storage of user images.

---

## Docker deployment

```bash
# Build (requires Docker Desktop running)
docker build -t ghostpack .

# Run locally
docker run --rm -p 8766:8766 ghostpack
# Health: GET http://localhost:8766/api/health

# Cloud hosts (Render, Fly.io, Railway) inject PORT env var automatically
# The app reads it: ENV PORT=8766 / CMD ... --port ${PORT}
```

The Dockerfile uses `opencv-python-headless` (no display server needed), runs as a non-root user, and includes a Docker HEALTHCHECK on `/api/health`.

**Note:** The Docker image was not built in this session (Docker daemon was offline). The Dockerfile dependency substitution (`opencv-python` → `opencv-python-headless`) is correct per OpenCV packaging, but should be verified on first build.

---

## Platform requirements

- Python 3.11–3.13 (tested on 3.12.10 / Windows)
- Dependencies: see `requirements.txt`
  - Core: `numpy`, `opencv-python`, `Pillow`, `qrcode`
  - Web layer: `fastapi`, `uvicorn[standard]`, `python-multipart`
- No internet access required after `pip install`

---

## Privacy and security

- **No user photos stored.** Uploaded images are written to OS temp during the request and deleted in the `finally` block before the response is returned.
- **No secrets or API keys.** The app makes no outbound network calls.
- **No personal data in git.** `.gitignore` excludes `physical*/`, `.env`, `.venv/`, logs.
- **Hash is not an authentication.** `integrity: "HASH_MATCH_NOT_AUTHENTICATED"` — the SHA-256 digest confirms content consistency only, not physical authorship.
- **demo_only: true** is present in every API response.

---

## How Kiro was used

The Gate 0 optical/reconciliation core (`gp.py`, `human_gate.py`) was developed independently before the Kiro sessions. Kiro implemented all of the following under spec guidance in `.kiro/specs/ghostpack-competition-build/`:

- `competition_app/main.py` — FastAPI routes, PIL decode verification, error schema, middleware, temp-file lifecycle
- `competition_app/static/index.html` — HTML structure, accessibility attributes, sample vs upload labeling
- `competition_app/static/css/app.css` — dark theme, responsive layout, viewport tightening
- `competition_app/static/js/app.js` — dropzone, preview, stage renderer, observations renderer, ghost guide
- `qa/test_upload_hardening.py` — 13 adversarial upload tests (Gate 2)
- `Dockerfile` and `.dockerignore`
- `docs/GATE2_REPORT.md`

Steering files in `.kiro/steering/` enforced: no inventing missing marks, no `authorization:true` on errors, `HASH_MATCH_NOT_AUTHENTICATED` label, fail-closed on bad input.

---

## Legacy Gate 0H commands

```powershell
# B — conflict case (command line, bypasses web layer)
.\.venv\Scripts\python.exe human_gate.py recover `
  shipment\B\filled_synthetic\A.png `
  shipment\B\filled_synthetic\B.png

# Clean demo
.\.venv\Scripts\python.exe human_gate.py recover `
  competition_demo\clean\A.png `
  competition_demo\clean\B.png
```

---

## License

MIT — see `LICENSE`.

No speedup, user-study result, safety certification, or competitive advantage is claimed. This is an illustrative demonstrator only.
