# Gate 1 — Kiro Competition Build Runbook

This pack is an implementation contract and Kiro handoff, NOT a finished Kiro-developed application. The original verified core stays in your `ghostpack_human_gate` directory.

## Install
1. Back up the project folder (or commit a snapshot). Extract this ZIP into `C:\Projects\ghostpack_human_gate`, merging the `.kiro` folder. Do not delete your existing `gp.py`, `human_gate.py`, `shipment/`, `physical/` folders. The ZIP does not overwrite those source files.
2. Open that folder in **Kiro IDE** (File > Open Folder). Ensure `.kiro/specs/ghostpack-competition-build` is visible.
3. Paste `KIRO_FIRST_PROMPT.md` into Kiro chat or paste its main contents; execute the tasks sequentially from the Specs panel. Kiro must implement the new `competition_app/` directory.
4. The provided `.kiro/hooks/verify-on-stop.json` is a Kiro IDE 1.x/CLI V3 `Stop` command hook; it runs legacy regression tests from your `.venv` on Windows when the session stops. Review its behavior in Kiro. It is **prepared**, not evidence that it was triggered.

## Commands after Kiro creates the app

```powershell
cd C:\Projects\ghostpack_human_gate
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart
.\.venv\Scripts\python.exe -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766
```

In a second PowerShell terminal:

```powershell
cd C:\Projects\ghostpack_human_gate
.\.venv\Scripts\python.exe -m unittest -v test_gate0_legacy test_human_gate test_physical_gate test_optical_fix test_gate0c_compare
$env:GHOSTPACK_TEST_URL = 'http://127.0.0.1:8766'
.\.venv\Scripts\python.exe -m unittest -v qa.test_http_contract
```

Until Kiro has built and launched the app, HTTP tests MUST fail with an actionable error; that is expected and is not a product failure.

## Human Winning Moment: 10-second view
- Open `http://127.0.0.1:8766`
- Initial view: "Order 1042 — Stock conflict — Dispatch blocked" and explanatory sources A YES / B NO.
- Click `Recover verified`: "Order 1043 — Verified — Simulation allowed".
- Click `Recover conflict`: return to blocked; no stale state.
- Upload photos from `physical/` and `physical_clean/` to show real camera recovery. For public demo, use synthetic fixtures only.

## Honest evidence
Known verified by the user on Windows: conflict and clean physical scan recovery, independent oracle parity, 30 original + 7 new tests (separate runs). Not yet measured: operational speed advantage, independent comprehension, software-competitor B1, authenticated paper signatures, remote public deployment.

## Public repository safeguards
- `.kiro/` must be tracked. Do not .gitignore it. Include open-source license at repo root.
- Keep `physical/`, `physical_clean/`, `.env`, raw camera photos and secrets out of Git. Before the first public push, check `git status --short` and `git ls-files` for paths and sensitive contents.
- Show actual Kiro specification and agent editing in the submission video; do not show only files planted in advance.

## Deadline and deployment
Official deadline: December 4, 2026 2:00 PM Pacific, equivalent to 22:00 UTC on that date (23:00 Morocco local time). Upload publicly accessible GitHub repo and public YouTube video <3 minutes. Provide test-build instructions and/or live URL that remains available through judging. The app should not need network connectivity for local recovery once installed.
