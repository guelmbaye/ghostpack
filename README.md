# GHOSTPACK — Gate 0H: Human Winning Moment

**Stage: executable, synthetic proof — NOT the Kiroween submission.** This package extends the prior Gate 0 reference without replacing its runtime (`gp.py`). No Kiro run, physical printing/camera validation, user study, competitor integration, or external speed comparison is claimed.

## The human problem (10 seconds)

> The warehouse software crashes. One employee records “stock available” on paper, another records “stock unavailable.” When the computers return, a shipment could be released using the wrong information. GHOSTPACK recovers what happened from the paper and **holds the shipment for human review**.

**Target user:** shipping supervisor in a small distribution operation using manual paper forms during outages. **Scope:** demonstrator only, not a WMS or safety-certified dispatch system.

## What is inside

- `gp.py`: pre-existing QR + optical mark + conservative workflow-reconciliation core.
- `human_gate.py`: shipment scenario, paper-kit generation, recovery command and human-facing decision.
- `oracle_shipment.py`: independent rule-based oracle, deliberately does **not** import GHOSTPACK.
- `benchmark.py`: 81-case rule parity, optical A/B/A' runs, marked-page loss and insufficient-fragment checks.
- `test_human_gate.py`: eight new tests. `test_gate0_legacy.py`: twelve retained original tests.
- `shipment/{A,B,A_prime}/{blank,filled_synthetic}`: three independent kits with three pages each, blank and computer-filled.
- `GHOSTPACK_Gate0H_Print_3pages.pdf` in the delivery folder: printable blank **B-conflict** kit.
- `evidence/benchmark.json`: generated local results. `evidence/all_test_results.txt`: local test output.
- `manual_baseline/*.csv`: separately transcribed synthetic mark cases, not a timing study.
- `.kiro/`: spec handoff **to be implemented in Kiro**, not evidence of actual Kiro use.

## Windows PowerShell (Python 3.11–3.13 recommended)

```powershell
cd C:\Projects\ghostpack_human_gate
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v test_gate0_legacy test_human_gate
.\.venv\Scripts\python.exe benchmark.py .
```

### The 3 visually obvious cases

```powershell
# A — every observation is YES -> shipment allowed
.\.venv\Scripts\python.exe human_gate.py recover shipment\A\filled_synthetic\A.png shipment\A\filled_synthetic\B.png --out evidence\case-A.json

# B — two independent stock decisions contradict -> shipment blocked
.\.venv\Scripts\python.exe human_gate.py recover shipment\B\filled_synthetic\A.png shipment\B\filled_synthetic\B.png --out evidence\case-B.json

# A' — new case, both agree again -> shipment allowed
.\.venv\Scripts\python.exe human_gate.py recover shipment\A_prime\filled_synthetic\A.png shipment\A_prime\filled_synthetic\B.png --out evidence\case-A-prime.json

# Missing marked page: the manifest is recovered, but mark is UNKNOWN
.\.venv\Scripts\python.exe human_gate.py recover shipment\B\filled_synthetic\A.png shipment\B\filled_synthetic\C.png
```

### Offline physical validation — BLOCKING

1. Print all pages from the supplied `GHOSTPACK_Gate0H_Print_3pages.pdf` at A4, fit page, uncropped. A/B/C must keep all four black corner squares. Use the **blank** printed kit; do not print computer-filled evidence as a physical test.
2. A: fill **YES** for `T01 Order packed`, **YES** for `T02 Stock available`. B: fill **NO** for `T02 Stock available`, **YES** for `T03 Dispatch approved`. Completely fill the interior of each box with dark ink (not a thin tick). C is the unmarked parity page.
3. Take upright, full-page photos in even light and name them `physical\A.jpg`, `physical\B.jpg`. Keep originals unedited.
4. On a fresh folder, copy only `gp.py`, `human_gate.py`, `requirements.txt` and both photos, with Python packages preinstalled. Disconnect network. **Do not copy** the original workflow JSON, scenario input or generated pages.
5. Run `.\.venv\Scripts\python.exe human_gate.py recover physical\A.jpg physical\B.jpg --out physical-result.json` and preserve original photos, output, failures and the elapsed time. Expected: `T02=CONFLICT`, `T03=BLOCKED`, `DISPATCH_BLOCKED`.
6. Repeat with A+C: T02 `UNKNOWN_MISSING`, blocked. Repeat with A+B+B: idempotent, blocked. Note that C must be photographed/scanned too for A+C.

Stop and report actual failures. A failed scan is *not* a pass. Thin, shaded or perspective-distorted marks may abstain or fail entirely. This prototype has neither signature verification nor protection against deliberately forged sheets.

## Independent baseline and competitive honesty

Run the independent oracle on a **manually transcribed** test fixture:

```powershell
.\.venv\Scripts\python.exe oracle_shipment.py manual_baseline\B.csv
```

This produces the **same decision** as GHOSTPACK for identical supplied observations. That is useful parity, not a competitive win. This package does **not** execute ODK-X Scan, qr-backup, Interlace Health, a generic OMR+rules pipeline, or a measured human manual workflow. There is no observed time reduction or validated commercial demand yet.

External benchmark to perform (see `DECISION.md`): use competent baseline with the same printed observations, access to generic preinstalled tools, and no original application data. Measure setup, recovery, manual steps, errors, aborts, retrials, and completeness. No claims of cost or speed advantage until measured.

## Security / boundary

- `sha256` on the paper payload detects corruption but **does not authenticate who printed it**.
- Two-of-three XOR redundancy recovers a **manifest** after one parity shard loss; it does not resurrect lost handwritten updates.
- One paper page is insufficient; mixing two cases must fail.
- A case with a missing/ambiguous/conflicting validation must not authorize dispatch.
- This is a **synthetic illustrative scenario**; it must never dispatch a real package.
- `gp.py` has a fixed form geometry, and its core was developed outside Kiro as an independent reference. The submitted competition application must be **developed using Kiro**, with genuine session artifacts and Kiro work.
