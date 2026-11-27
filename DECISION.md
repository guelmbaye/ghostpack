# Gate 0H — Human-first, Same-Outcome & Competitive-First decision

## One sentence for the jury

"When computers fail, paper keeps work moving. But when the system comes back, a mistaken import can ship an order that the warehouse rejected. GHOSTPACK sees contradictory paper records and holds that shipment for review."

## 15-second reveal (no technology explanation)

0–4 s: Show `Order 1042`, system **OFFLINE**, team still using printed forms.

4–9 s: Paper A says `STOCK AVAILABLE: YES`; paper B says `STOCK AVAILABLE: NO`; page B also says `DISPATCH: YES`.

9–15 s: Scan both pages on a blank recovery environment, show **STOCK CONFLICT — DISPATCH BLOCKED**.

Follow-up: "We didn't recover from a saved database. We recovered the available record from paper, and refused to guess when marks were missing."

## Real target, not all industries at once

**One target for the demo:** dispatch supervisor of a small warehouse that temporarily operates on paper when the order/warehouse system is unavailable. The demo does not establish that actual operators want GHOSTPACK; it is a narrowly understandable case, not a validated market segment.

## Human comprehension test (not performed)

For an independent person unaware of the architecture, present only the 15-second reveal. Ask three questions *without prompting*: (1) What went wrong? (2) What bad action was prevented? (3) What evidence is missing, if any? Record responses and whether all three answers are understood. Without participants, this remains an unverified hypothesis; do not report a comprehension percentage.

If no participants are available, perform a simpler **artifact-level test**: hide all implementation terminology from the opening screen, ensure the order number, conflict and blocked action are visible without explanation. This verifies presentation clarity, not human comprehension.

## Same-Outcome: three fair baselines

**B0:** real manual paper reconciliation + transcription. Record source sheets, operator, time, wrong entries and corrections. `manual_baseline/*.csv` are test fixtures; they are not observed human performance.

**B1:** competent combined `qr-backup` + suitable OMR equivalent (ODK-X Scan if appropriate) + deterministic rules engine. Allow all baseline tools to prepare templates, parity and an offline runtime just as GHOSTPACK does. The current run has NOT tested this stack.

**B2:** independent rules oracle on the same four observations. This was actually executed for all 3^4=81 combinations. All states matched, no apparent GHOSTPACK advantage in decision logic.

Fairness: both systems have the same physical paper information, pre-installed generic runtime, no original system state, identical target output and frozen ground truth. Count any manual extraction or rekeying on both sides; distinguish infrastructure installation from per-incident steps. Record invalid dispatch decisions as more important than speed.

### Independent oracle decisions

- All four YES -> T01/T02/T03 DONE, DISPATCH_ALLOWED.
- A:T02 YES, B:T02 NO -> T02 CONFLICT; T03 BLOCKED, even if B:T03 YES.
- Any missing physical marked page -> missing observations reported; no invented YES values.
- Duplicate scan -> no duplicate approval. Different kits -> refused.

## Go/no-go threshold (set prospectively, not measured)

**G0H technical exit:** all 20 tests + 81 oracle cases PASS; at least one physical A/B camera run and one A/C missing-mark test PASS. Current optical and synthetic tests PASS, physical still PENDING.

**G0H human/story exit:** the 15-second story is shown with evidence visible, no QR explanation needed; independent comprehension test if feasible. Currently NOT VERIFIED.

**G0H competitive exit:** no unauthorized dispatch, no output accuracy degradation vs B1, and either >=50% fewer *measured* manual transfer/verification steps or >=30% faster median offline recovery in like-for-like trials, with cold-setup cost separately recorded. This is a proposed challenge threshold, NOT an achieved result.

**Decision today:** Technical synthetic GO; physical, comprehension and competitive differentiation OPEN. Do not claim proven irreplaceable value or production readiness. Stay with GHOSTPACK; if B1 meets same outcome/time/effort, narrow the claim to packaging or stop claiming a unique technical result. Do not pivot categories automatically.
