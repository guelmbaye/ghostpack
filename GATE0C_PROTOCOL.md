# GHOSTPACK Gate 0C — Positive Physical Case + Same-Outcome Benchmarks

## Status
Gate 0P: on the user's own Windows machine, 30/30 tests pass and four conflict-case camera protocols pass with actual A/B/C photos. `PHOTO_ORIGIN_UNVERIFIED` is an evidence provenance flag, not a scan failure. A positive physical case and commercial superiority are **not yet demonstrated**.

## Priority 1: positive physical print-to-recovery test

Use `GHOSTPACK_Gate0C_Clean_Kit.pdf` in this patch, **not** the earlier ORD-1042-CONFLICT kit. Its case ID is `ORD-1043-CLEAN`.

1. Print pages A/B/C (A4, scale to fit; keep all corner squares). Mark: A:T01 YES, A:T02 YES; B:T02 YES, B:T03 YES. Page C has no decisions.
2. Photograph A and B in full, and optionally C, with square fiducials visible. Name images `physical_clean/A.jpg`, `physical_clean/B.jpg`, `physical_clean/C.jpg`.
3. Run `python human_gate.py recover physical_clean/A.jpg physical_clean/B.jpg --out evidence/physical-clean.json`.
4. Expected: `case=ORD-1043-CLEAN`, all T01/T02/T03 `DONE`, `DISPATCH_ALLOWED`, `VERIFIED_CHAIN`.
5. Repeat `human_gate.py recover physical_clean/A.jpg physical_clean/C.jpg`. Expected: missing manual B observations; `DISPATCH_BLOCKED`. This is an important contrast to the *valid* complete A/B recovery.
6. Never mix pages from ORD-1043-CLEAN with ORD-1042-CONFLICT.

No fabricated screenshots, no automatic auto-approval of real shipments; use demonstration data only.

## Priority 2: B0 manual same-outcome test

Use the **same original conflict paper forms** A/B previously photographed, and prepare a manual transcription of the four cells:

```csv
page,task,mark
A,T01,YES
A,T02,YES
B,T02,NO
B,T03,YES
```

Save this as `evidence/manual_observed_B.csv` after reading the actual paper. If the actual ink differs, transcribe what is physically present; do not change marks to agree with the software.

**Timed conditions**:
- B0 manual starts when the operator sees the sheets; stop after entering all observations into the CSV and obtaining a decision with independent `oracle_shipment.py`. Record total seconds using an external stopwatch.
- GHOSTPACK starts when the operator begins photographing/collecting sheets; stop once final decision appears; record total seconds. Do **not** compare only `compute_only_seconds` with a full manual workflow.
- Record the count of **human actions** in each workflow using a consistent definition (e.g. page capture/transfer, check/entry, verification step). Report operator and setup status. Use the same hardware and inputs, no internet, preinstalled runtimes for both.
- Run several repetitions where feasible. One operator/trial cannot establish a median improvement.

```powershell
.\.venv\Scripts\python.exe gate0c_compare.py `
  --a .\physical\A.jpg --b .\physical\B.jpg `
  --manual-csv .\evidence\manual_observed_B.csv `
  --expected-case ORD-1042-CONFLICT `
  --ghost-total-seconds 45 --manual-total-seconds 75 `
  --ghost-steps 4 --manual-steps 8 `
  --out .\evidence\gate0c-B0.json
```

**Numbers above are examples only — substitute stopwatch observations and genuine counts.** Omit timing/step flags if not measured; this records SAME-OUTCOME only.

The B0 comparison can show a practical gain against manual re-entry, but must **never** be labelled as superiority over software competitors.

## Priority 3: B1 integrated alternative (still NOT RUN)

The strongest known adjacent products include `qr-backup` for redundant paper backup and ODK-X Scan for data extraction. Measure a well-designed offline stack combining QR/OMR and the same business-rule oracle, allowing pre-generated templates and runtime preparation. Do not claim they lack workflow reconciliation solely because their product pages don't mention it.

Freeze the same outputs: `case`, per-task state, conflict evidence, `DISPATCH_ALLOWED/BLOCKED`, source page list, missing pages and warnings. Count manual handling, operator time, erroneous approvals, scan failures and setup effort. Judge accuracy first; only compare speed after both pipelines achieve equivalent outputs.

## Decision
- Physical conflict: PASS on user's reported run.
- Positive physical all-YES: PENDING.
- B0 manual same-outcome timings: PENDING.
- B1 integrated competitor comparison: PENDING.
- Human comprehension by independent user: NOT MEASURED.
- Deep Kiro implementation: NOT YET VERIFIED.

Due to hackathon deadline (Dec 4), **start actual Kiro application work in parallel**; do not block all implementation on competition benchmarking. Keep initial code as separate reference and log Kiro specs/agent work in submitted project.
