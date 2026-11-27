# GHOSTPACK — Gate 0P: optical camera-mark fix

## Problem verified on the original three physical-photo uploads

The three QR packets decode correctly and agree on kit `ORD-1042-CONFLICT`. The original OMR code uses 44×44 pixels inside each mark box, declares 5–20% dark coverage ambiguous, and accepts marks only above 20%. Thin ballpoint checkmarks in the real photos occupy smaller areas; an adjacent printed border can also fall within the larger sampling window.

Observed before correction: T01/T02/T03 = UNCERTAIN on AB. `DISPATCH_BLOCKED` was a fail-closed outcome, not a successful recovery.

## Fix

`gp.py` is the only existing file changed. The scan routine now uses a 32×32-pixel central window, adaptive local-background contrast, a positive threshold of 6%, and an ambiguous zone of 2–6%. Double marks remain ambiguous. It does not alter the encoded paper packets, business rules, hashes, shards, model format, or original fixture generation.

This heuristic was validated against the *supplied* photographs and regression fixtures; it is not a universal computer-vision model. The scanner still requires reasonably aligned photos, and weak or badly positioned strokes may require rescanning / manual verification.

## Install safely on Windows PowerShell

From your existing `C:\Projects\ghostpack_human_gate` folder:

```powershell
Copy-Item .\gp.py .\gp.before-gate0p-optical.py
Expand-Archive -Path "C:\path\to\GHOSTPACK_Gate0P_Optical_Fix.zip" -DestinationPath . -Force
.\.venv\Scripts\python.exe -m unittest -v test_gate0_legacy test_human_gate test_physical_gate test_optical_fix
```

The additional real-photo regression test runs when the original images are present as `physical\A.jpg`, `physical\B.jpg`, `physical\C.jpg`; it is skipped otherwise. **On the supplied originals**, the suite gave 30/30 PASS.

Retest the physical gate:

```powershell
.\.venv\Scripts\python.exe physical_gate.py `
  --a .\physical\A.jpg `
  --b .\physical\B.jpg `
  --c .\physical\C.jpg `
  --capture-source PHYSICAL_PAPER_CAMERA `
  --out .\evidence\physical-gate-fixed.json
```

Expected: four scenarios with `passed: true`, and `all_protocol_scenarios_passed: true`.

Do **not** add `--operator-offline-attestation` unless the experiment was actually run in an isolated offline recovery environment. A source photo and printed page do not independently prove network isolation or provenance.

## Evidence boundary

- Supported: recognition of the three supplied camera photos; reconstruction of all required states, missing-page abstention, and duplicate idempotence; 30/30 tests in the original Python project.
- Not yet supported: independent photo provenance or offline verification, blind human comprehension study, a competent integrated competitor benchmark, and measured end-to-end speed advantage.
- The existing training warning remains: never use this reference prototype to authorize live shipments.
