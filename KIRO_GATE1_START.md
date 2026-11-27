# Kiro Spec: GHOSTPACK — One Human Winning Moment

**Hackathon deadline:** December 4, 2026 at 2:00 PM Pacific.
**Category:** Frankenstein.
**Scope:** a tiny offline-first web app, not a complete workflow SaaS.

## Product statement
When the warehouse system is offline, staff use paper. After service returns, GHOSTPACK recovers a shipment's paper activity and clearly flags contradictions before anything is dispatched.

## Demo v0.1 requirements (implement with Kiro, not merely retrofit the independent Python prototype)
1. **Drop/scan pages**: accept two or three images from a paper recovery kit. Display which pages were received and what's missing.
2. **Resurrection**: reconstruct task graph/operational state from QR payloads + checkbox observations and display the exact source of decisions. The reference implementation is in `gp.py`, but use Kiro to build new TypeScript code with explicit specs and tests.
3. **Decision**: `ORD-1042-CONFLICT` shows `STOCK CONFLICT / DISPATCH BLOCKED`, and `ORD-1043-CLEAN` shows `VERIFIED / DISPATCH ALLOWED` (demo-only label).
4. **Fail closed**: unreadable QR, wrong kit, mixed cases, missing marked pages, ambiguous checkboxes, duplicated pages, or dependency conflicts never auto-authorize anything.
5. **Use without Internet**: prepare everything before a simulated outage, disconnect network, clear app state, and restore from images alone. Local file selection or a genuinely precached PWA is acceptable; distinguish setup/download from recovery.
6. **Narrative first**: show a clear, humane error and protected decision in under 15 seconds. No exposed hash/QR implementation details in the first screen.

## No extra scope for v0.1
No accounts, chatbot, cloud model, multi-tenancy, warehouse integrations, roles, real dispatch control, subscriptions, analytics dashboard or simulated evidence labelled as physical.

## Tests / evidence
- Port Gate 0's 37 tests / invariants to relevant TypeScript tests. Protect all decision invariants.
- A/B/A' synthetic test; 2-of-3 packet recovery; physical camera scans from supplied files.
- Failure state always displays the reason and never guesses missing values.
- Screenshot Kiro specs, agent work, commit diffs, Playwright run, app UI and live camera demonstration. Do not claim Kiro usage until it's real.

## Kiro workflow
Use Kiro Spec-driven development: requirements -> design -> tasks -> implementation. Make the decisions/rules machine-testable; maintain `.kiro/` in the public repo. Run automated tests through Kiro hooks; keep logs in `evidence/`.

## Exit
On blank environment with the original instance unavailable: conflict paper B blocks; clean paper allows in training simulation; incomplete paper refuses. A human understands why before seeing technical implementation details.
