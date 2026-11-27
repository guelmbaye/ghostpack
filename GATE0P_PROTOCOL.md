# GHOSTPACK — Gate 0P / Physical & Fair Baseline Proof

## Verdict carried into this gate

Gate 0H validated **20/20 tests** and **81/81 oracle decisions** on synthetic images (the user's local Windows run). Gate 0P requires actual paper-camera evidence. **No competitor advantage is yet proven.** Keep the same shipment scenario; do not pivot.

## 1. Physical capture, three pages

Print the existing `GHOSTPACK_Gate0H_Print_3pages.pdf` at A4, without clipping the four corner squares. Fill **solid black**, not check marks:

- A: `T01 YES`, `T02 YES`.
- B: `T02 NO`, `T03 YES`.
- C: no marks (parity page).

Photograph all three pages separately, upright and fully in frame, under diffuse lighting. Do **not** crop, rescale, enhance or replace the raw photographs; retain them as originals in `physical/A.jpg`, `physical/B.jpg`, `physical/C.jpg`. If the QR decoder fails, log that attempt as failure before taking new photos. Avoid leaving another case's pages in the batch.

## 2. Offline recovery, without original state

Provision Python dependencies while connected. Then use a **fresh recovery-only folder** containing the already-installed runtime, `gp.py`, `human_gate.py`, `oracle_shipment.py`, `physical_gate.py`, and the three photos; do not copy `shipment/`, `evidence/` or source model JSON. Disconnect Wi-Fi/Ethernet before the test. The runner cannot verify network isolation or provenance; if you attest offline mode, that is explicitly marked as operator attestation, not independent verification.

From your existing test directory, if performing a non-isolated dry run:

```powershell
mkdir physical -ErrorAction SilentlyContinue
# Put original A.jpg, B.jpg, C.jpg photos there
.\.venv\Scripts\python.exe physical_gate.py `
  --a physical\A.jpg --b physical\B.jpg --c physical\C.jpg `
  --capture-source PHYSICAL_PAPER_CAMERA `
  --operator-offline-attestation `
  --out evidence\physical-gate.json
```

A genuinely isolated test should be run in the fresh recovery-only folder and logged as such. The tool will check AB, ABB (idempotent), AC (missing marked page), and ABC (complete). It computes SHA-256 of each *original image file*, collects image dimensions, per-recovery compute time, status, rejected images, case ID and report states. This is not a cryptographic attestation of who authored the paper.

Expected:

| Test | Expected |
|---|---|
| A+B | T01=DONE; T02=CONFLICT; T03=BLOCKED; DISPATCH_BLOCKED |
| A+B+B | Same as A+B; no double counting |
| A+C | T01=DONE; T02=UNKNOWN_MISSING; T03=UNKNOWN_MISSING; DISPATCH_BLOCKED |
| A+B+C | Same decision as A+B |

Return code **0** means all four protocol assertions passed *on the supplied images*. It does **not** automatically prove that the images are physical or that the process is commercially competitive.

## 3. Full test suite

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_gate0_legacy test_human_gate test_physical_gate
```

Expected **24 tests**, consisting of 20 original tests and 4 *synthetic harness* tests. Only the photos make Gate 0P physical.

## 4. Fair baseline (same observation, not a strawman)

The independent human should look at the **same A/B images**, transcribe the four cells without seeing GHOSTPACK's result into a CSV file:

```csv
page,task,mark
A,T01,YES
A,T02,YES
B,T02,NO
B,T03,YES
```

Time the whole manual job separately from opening the images through reaching a dispatch decision, and retain the original transcript. Do not use the example CSV as measured human performance. Then add `--manual-csv physical/manual-B.csv` to the runner for a *result parity check*; the runner does not calculate a fair speed advantage because its `elapsed_compute_seconds` excludes photography and file handling.

For the integrated competitor baseline B1, allow the same resources (preinstalled runtime, templates, QR/OMR tools, rules engine, prepared offline kit), and test with the same pages. Record total preparation time separately, then end-to-end recovery time, number of manual corrections, abstentions, invalid dispatches, and lost observations. Compare to e.g. generic paper form capture + deterministic rule evaluation, not to deliberately weak manual-only entry. No automatic percentage claims.

### GO conditions

1. Physical A+B, A+C, A+B+B, A+B+C all PASS on untouched camera photos from a clean recovery environment.
2. The first 15-second demo displays **order / contradictory stock / dispatch blocked** without technology terms.
3. There is a measured like-for-like operational advantage vs the competent combined baseline (proposed threshold: >=50% fewer manual transfer/verification actions **or** >=30% faster median end-to-end recovery), with **no increase** in unsafe decisions or unreported missing data. A comparison that does not meet this bar must remain OPEN/NO DISTINCT ADVANTAGE rather than being rebranded a win.

**Do not begin Gate 1 on the strength of synthetic results alone.** Keep results as honest observational evidence, including failed photos or rescans.
