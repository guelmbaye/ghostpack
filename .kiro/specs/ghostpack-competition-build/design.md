# GHOSTPACK Competition Build — Technical Design

## Decision: one process, one local server
Keep `gp.py` and `human_gate.py` as the independently validated optical/reference core. Kiro should implement a NEW `competition_app/` web experience and API adapter; do **not** spend hackathon time rewriting computer vision in TypeScript.

Stack: Python 3.11–3.13, FastAPI + Uvicorn (runtime), vanilla TypeScript/JS or a minimal locally built frontend (UI), same Python venv as Gate 0. Avoid external CDN assets and runtime cloud AI. A single local server allows browser access on localhost and a test build distributed to judges. Deploy same app online later only if safe and feasible.

## Routes
- `GET /`: polished static interface and assets
- `GET /api/health`: `{"status":"ok","demo_only":true}`
- `GET /api/demo/conflict`: invoke `human_gate.recover_images` with `shipment/B/filled_synthetic/A.png` + `B.png`; `DISPATCH_BLOCKED`, `STOCK_CONFLICT`
- `GET /api/demo/clean`: use `competition_demo/clean/A.png` + `B.png`; `DISPATCH_ALLOWED`, `VERIFIED_CHAIN`
- `POST /api/recover`: multipart field `images`, 2–3 pictures, 10MB per image max, write temporary files in OS-temp, decode and inspect, call `human_gate.recover_images` then erase temp files before responding

API response successful schema: `case: string`, `status: DISPATCH_BLOCKED|DISPATCH_ALLOWED`, `reason: string`, `states: {T01,T02,T03}`, `source_pages: string[]`, `missing_pages: string[]`, `observations: {taskID: {page: [YES|NO|BLANK|AMBIGUOUS]}}`, `integrity: string`, `demo_only: true`, `warning: string`. Derive fields from `reference_output` instead of inventing. On invalid input: 400/413/422 JSON `{error:{code,message},demo_only:true}`. Never expose local filesystem paths or exception stacktraces in the UI.

## Security and limitations
A cryptographic hash confirms content consistency, NOT provenance or tamper-proof authorization. Demo-only approval must never unlock any real-world shipment. No auth or real inventory data. Store no images or traces by default. Cap upload body; verify received file count and actual decode result. Avoid unsafe pickle/dynamic imports/shell invocation. No outbound requests needed for recovery.

## UI structure
Single screen with primary answer first; do not require visitors to read technical details before seeing the outcome:

1. Slim header: GHOSTPACK, `PAPER → PROOF`, small ghost icon, `Offline ready` only when verified by network state / design (not an unsupported claim).
2. Hero: "When the system goes dark, the paper remembers." Subtitle one sentence identifying shipping supervisor.
3. One main scenario card (default conflict): `ORDER 1042`, large `DISPATCH BLOCKED`, reason "Two paper records disagree about available stock"; CTA `Recover conflict` / `Recover verified`.
4. Source evidence: `Page A · stock available YES` opposite `Page B · stock available NO` connected to `Needs review`.
5. 3-step workflow vertical/horizontal: Order packed ✓ → Stock available ⚠ → Dispatch approval LOCKED. In clean case all ✓.
6. Secondary drop zone for user-provided 2–3 scans/photos, with successful uploads and structured errors.
7. Collapsible technical panel: fragments, received/missing pages, digest disclaimer, timing if truly measured. No number claims without evidence.
8. Persistent `Training simulation; no real shipments released`.

## UX rules
- Dark graphite background, off-white body, one mint accent for verified and one warm coral for blocked; readable contrast on both.
- Halloween theme = helpful ghost guide and gentle reveal animation, NEVER surprise pop-ups or scary language in errors.
- Progressive disclosure: human consequence -> source proof -> technical proof.
- Show action first, then details. Keyboard reachable, focus visible, mobile width responsive, reduced-motion supported.
- First 10–15 seconds of demo: already on result screen, no login, no environment installation footage.

## Failure rules
Input error is NOT an allowed shipment; also DO NOT mislabel a scanning failure as a contradictory stock observation. Differentiate `READ_ERROR`, `INSUFFICIENT_PAGES`, `MIXED_KITS`, `UNVERIFIED_MARKS`, `MISSING_OBSERVATIONS`, and `STOCK_CONFLICT` for user comprehension.

## Test plan
Do not modify old tests or `gp.py` for convenience. Run 37 existing cases as applicable; validate clean photos and conflict photos with same core. HTTP contract in `qa/test_http_contract.py` is designed to fail until Kiro completes the implementation. Test with network disconnected after installation. Preserve screen capture of actual Kiro IDE showing spec, implementation diff and hook execution.

## Deployment
A local `python -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766` should suffice as a documented test build; optionally add a publicly reachable judge demo with explicit warning that only synthetic data is used. Keep the tester app accessible during judging if hosted; do not promise live availability until deployed.
