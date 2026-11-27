# GHOSTPACK Competition Build — Requirements (Kiro Spec)

Status: implementation to be completed in Kiro. Existing `gp.py` and `human_gate.py` are verified independent reference implementations, NOT evidence of Kiro implementation.

## Product lock
When an outage forces warehouse employees onto paper, a shipping supervisor needs to reconstruct work completed without silently missing, duplicating, or contradicting critical decisions.

Category: Frankenstein (paper + resilient QR payloads + OMR + workflow dependency reconciliation).
Primary persona: small distribution/warehouse shipping supervisor during outage recovery.
Demo-only: never control physical shipments. One shipment is enough. No dashboards, login, subscriptions, chatbot, cloud inference, or real dispatch integration.

## Requirement 1 — Immediate human answer
**R1.1:** WHEN the visitor opens `/`, THE APPLICATION SHALL show a concrete conflict case and explain its consequence in under 15 seconds without requiring registration or configuration.
**R1.2:** THE APPLICATION SHALL offer two prominent sample actions: `Recover a conflict` and `Recover a verified case`.
**R1.3:** WHEN a case is recovered, THE APPLICATION SHALL show its case ID, the received/missing pages, whether the shipment is blocked, and one plain-English reason.
**R1.4:** THE APPLICATION SHALL distinguish `DISPATCH_BLOCKED` from `DISPATCH_ALLOWED` with text and icons as well as color.

## Requirement 2 — True paper-to-digital restoration
**R2.1:** WHEN 2–3 JPEG/PNG scans/photos are uploaded, THE APPLICATION SHALL call the same validated optical/reconciliation core used in Gate 0 and return exactly the observed source marks and task states.
**R2.2:** IF two independent observations for stock are inconsistent, THE APPLICATION SHALL preserve both sources and mark T02 `CONFLICT` and T03 `BLOCKED`.
**R2.3:** IF all required observations are coherent, THE APPLICATION SHALL return `DISPATCH_ALLOWED` for the demonstration and T01/T02/T03 `DONE`.
**R2.4:** IF a marked page is absent, THE APPLICATION SHALL report unknown state and block, not infer its missing marks from QR parity.
**R2.5:** IF inputs are malformed, single-page only, from mixed cases, ambiguous or unreadable, THE APPLICATION SHALL fail closed and give an actionable human-readable explanation.
**R2.6:** Repeated/reordered uploads SHALL not duplicate decisions or change the result.
**R2.7:** Keep `HASH_MATCH_NOT_AUTHENTICATED` truthful; never misrepresent a checksum as a signed record.

## Requirement 3 — Upload and API contracts
**R3.1:** `GET /api/health` SHALL return HTTP 200 JSON with `status:"ok"`, `demo_only:true`.
**R3.2:** `GET /api/demo/conflict` SHALL recover provided synthetic conflict photos via the real core and return `case`, `status`, `reason`, `states`, `source_pages`, `missing_pages`.
**R3.3:** `GET /api/demo/clean` SHALL recover synthetic positive photos via the real core and return the same schema.
**R3.4:** `POST /api/recover` SHALL accept multipart field `images` (2 or 3 JPEG/PNG files), use the real core, and return the same schema; no mock result tables.
**R3.5:** Invalid inputs SHALL return 4xx JSON with an `error.code` and readable `error.message`, no `authorization:true`.
**R3.6:** No API shall persist uploaded photos beyond the request, call cloud services, or accept arbitrary server file paths.
**R3.7:** Hard caps: max 3 uploaded files; max 10MB per file; verify actual image decoding, not just content-type.

## Requirement 4 — Accessible offline-first presentation
**R4.1:** THE APPLICATION SHALL run on `localhost` with all JavaScript/CSS/fonts/assets served locally. Internet disconnected after preinstallation must not affect recovery.
**R4.2:** The experience SHALL work on mobile and desktop, with clear upload feedback and status explanation in text.
**R4.3:** Operator SHALL see source evidence A:YES and B:NO for T02, not only a red badge.
**R4.4:** A small ghost character may guide the operator, but shall never obscure an error or a critical decision.
**R4.5:** Always display `Training demo — not a real dispatch authorization` near results.

## Requirement 5 — Kiro provenance and competition readiness
**R5.1:** Kiro SHALL implement substantial new work (API, UI, error UX and tests) guided by this Spec.
**R5.2:** Keep `.kiro/specs`, `.kiro/steering`, and `.kiro/hooks` in public GitHub; document the Kiro features actually used.
**R5.3:** Run original Gate 0/0H/0P/0C tests and HTTP acceptance tests; attach results from real executions.
**R5.4:** Provide setup instructions, license, screenshots, public YouTube video <3 min, and a working app/test build.
**R5.5:** Do not put uploaded physical photos, secrets, logs containing paths, `.env`, or personal data in public Git history.

## Non-claims
No measured competitive speedup; no user-study comprehension result; no authenticated origin; no safety certification; no recovery of handwritten observations on a lost page.
