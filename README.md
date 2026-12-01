# GHOSTPACK — Paper → Proof

**When the system goes dark, the paper remembers.**

Recover operational workflows from paper after a system outage, detect contradictory decisions, and identify what needs human review before work can resume.

[Live Demo](https://ghostpack.e-ntsi.com) · [Devpost](https://devpost.com/software/ghostpack) · [Demo Video](https://youtu.be/vmdnzo8TvvM) · [MIT License](LICENSE)

**Kiroween 2026 · Frankenstein category · Built with Kiro**

[![GHOSTPACK — Paper to Proof](docs/images/ghostpack-cover.jpg)](https://youtu.be/vmdnzo8TvvM)

> **Training prototype:** GHOSTPACK demonstrates decision recovery using simulated shipments. It is not a production dispatch authorization system.

## The problem

When warehouse software becomes unavailable, employees may continue working using printed forms. Once digital services return, someone must establish what was completed, what is missing, and whether different paper records agree.

Consider an order whose stock availability is confirmed by one employee and rejected by another. Simply digitizing the two forms does not resolve the contradiction. The shipment needs review before it can proceed.

GHOSTPACK brings the recorded observations and their workflow dependencies back together, without silently choosing between conflicting records or inventing missing information.

## Try it in 30 seconds

Open **[ghostpack.e-ntsi.com](https://ghostpack.e-ntsi.com)**. No account or credentials are required.

| Action | Expected result |
| --- | --- |
| **Recover conflict** | `ORD-1042-CONFLICT` — stock observations disagree; simulated dispatch is blocked. |
| **Recover verified** | `ORD-1043-CLEAN` — the required observations agree; simulated dispatch is allowed. |
| **Scan & recover** | Recover a workflow from your own photographs of a GHOSTPACK kit. |
| **Technical details** | Inspect the recovered observations, page identifiers, states, and integrity status. |

The preloaded examples use synthetic training documents. The upload path processes the images supplied by the user through the recovery engine.

### Try real paper recovery

1. [Download the blank printable kit](https://ghostpack.e-ntsi.com/api/kit/blank.zip), or use the download link in the application.
2. Print the pages at A4 or Letter size, keeping all four corner markers and the QR code visible.
3. On page A, mark **YES** for T01 and T02. On page B, mark **NO** for T02 and **YES** for T03. Page C carries redundancy data and requires no handwritten decisions.
4. Photograph each page separately in good light. Upload A and B, optionally including C, as JPEG or PNG files (up to 10 MB each).
5. Select **Scan & recover**. The expected result is `DISPATCH_BLOCKED` with reason `STOCK_CONFLICT`.

For a positive counterexample, use a fresh set of forms and mark **YES** for all four observations. Do not mark both boxes for a single decision or mix pages from different kits.

## How it works

```mermaid
flowchart LR
    A[Workflow definition] --> B[Printable recovery kit]
    B --> C[Handwritten observations]
    C --> D[Photographed pages]
    D --> E[QR decoding and optical mark recognition]
    E --> F[Workflow reconstruction]
    F --> G[Evidence reconciliation]
    G --> H[Consistent / Conflict / Missing]
    H --> I[Simulated decision and review]
```

GHOSTPACK combines four mechanisms:

- **Paper recovery kits:** human-readable instructions and decision boxes alongside QR-encoded workflow fragments.
- **Redundant workflow encoding:** two data fragments and an XOR parity fragment allow the encoded model to be reconstructed from any two distinct valid pages of the same kit.
- **Computer vision:** OpenCV locates page markers, decodes QR payloads and reads handwritten marks.
- **Dependency-aware reconciliation:** a deterministic engine preserves disagreements, identifies unavailable observations and evaluates dependent tasks conservatively.

Redundancy protects the encoded workflow model, not handwritten information added later. If a page containing a decision is lost, the missing observation cannot be recovered from parity data.

### Demonstrated workflow

| Task | Conflict case | Consistent case |
| --- | --- | --- |
| T01 — Order packed | DONE | DONE |
| T02 — Stock available | CONFLICT | DONE |
| T03 — Dispatch approved | BLOCKED | DONE |
| **Simulated result** | **DISPATCH_BLOCKED** | **DISPATCH_ALLOWED** |

## Built with Kiro

Kiro IDE was used to turn the reference recovery engine into the competition web application and refine its behavior through explicit specifications and acceptance tests.

| Kiro capability | Contribution |
| --- | --- |
| **Specs** | Requirements, design and implementation tasks for the FastAPI adapter, user interface, recovery flow and acceptance criteria. |
| **Steering** | Project guardrails: preserve evidence, never infer missing marks, fail closed on invalid input, and distinguish integrity from authentication. |
| **AI-assisted implementation** | Web endpoints, responsive HTML/CSS/JavaScript, sample and upload separation, image validation, temporary-file handling and error reporting. |
| **Regression testing** | Additional upload-hardening tests covering invalid files, size limits, duplicate pages and conservative failure behavior. |

The root [`.kiro/`](.kiro/) directory contains the project specifications, steering and hook configuration. A regression hook is configured; its presence alone is not evidence of an executed hook.

The optical and reconciliation reference core (`gp.py` and `human_gate.py`) was created separately with ChatGPT assistance during the project, before the Kiro implementation sessions. Kiro integrated that core rather than rewriting it. Kiro was used during development; no Kiro or generative AI service is required at runtime.

See the [competition specification](.kiro/specs/ghostpack-competition-build/) for the development contract.

## Architecture and technology

| Component | Technology / responsibility |
| --- | --- |
| Recovery core | Python, NumPy, OpenCV, Pillow, qrcode |
| Workflow evaluation | Deterministic Python rules and dependency checks |
| API | FastAPI, Uvicorn, python-multipart |
| Interface | HTML, CSS and vanilla JavaScript; local assets |
| Testing | Python unittest, optical fixtures, independent decision oracle and HTTP contracts |
| Public deployment | Linux VPS, systemd, Plesk/nginx, HTTPS |

The recovery engine can run locally without a cloud AI API. The public web demonstration uses server-side processing: uploading an image sends it to the hosted application. Local operation requires the application and its dependencies to have been installed beforehand.

## Validation

The following results were recorded on November 30, 2026, on the developer's local environment and deployed HTTPS application.

| Validation | Result |
| --- | --- |
| Core recovery, reconciliation and comparison tests | 37/37 passed |
| HTTP acceptance tests | 8/8 passed |
| Upload-hardening tests | 13/13 passed |
| **Full local regression suite** | **58/58 passed** |
| Independent decision oracle | 81 combinations, no disagreements |
| Physical conflict-kit scenarios | 4/4 passed |
| Physical consistent-kit recovery | Passed |
| Public smoke checks (UI, health, conflict, clean) | 4/4 passed |
| HTTP acceptance tests repeated over HTTPS | 8/8 passed |

The public HTTP results are a repeat of the eight acceptance tests, not an additional eight distinct tests. Physical testing used printed sheets, pen marks and smartphone photographs. The current scanner was improved after thin checkmarks exposed a limitation in the initial synthetic-only tests.

A manual-transcription comparison produced matching decisions on the tested example. Operator time savings, superiority over integrated alternatives, broad user comprehension and production safety have not been established.

## Quick start

Use Python **3.12** (recommended; the local build was validated with Python 3.12.10 on Windows). The pinned dependencies are listed in [`requirements.txt`](requirements.txt). A compatible Python installation and internet access for initial dependency installation are required.

### Windows (PowerShell)

```powershell
git clone https://github.com/guelmbaye/ghostpack.git
cd ghostpack
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766
```

### Linux / macOS

```bash
git clone https://github.com/guelmbaye/ghostpack.git
cd ghostpack
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766
```

On Linux, the OpenCV wheel may require system libraries such as `libgl1` and GLib. Install the appropriate packages for your distribution if OpenCV cannot be imported. macOS installation has not been separately validated.

Open **http://127.0.0.1:8766** in your browser.

### Run the tests

Keep the application running in a separate terminal.

**Windows:**

```powershell
$env:GHOSTPACK_TEST_URL = "http://127.0.0.1:8766"
.\.venv\Scripts\python.exe -m unittest discover -s . -p "test_*.py" -v
```

**Linux / macOS:**

```bash
export GHOSTPACK_TEST_URL=http://127.0.0.1:8766
.venv/bin/python -m unittest discover -s . -p 'test_*.py' -v
```

The reference development run contained 58 passing tests. The optional regression using original camera photographs may be skipped on a fresh clone because private physical capture files are not distributed.

### Public smoke test

```bash
python scripts/smoke_public.py https://ghostpack.e-ntsi.com
```

This is a read-only functional check, not a security audit.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Service health and training-mode indicator |
| GET | `/api/demo/conflict` | Recover the packaged conflict example |
| GET | `/api/demo/clean` | Recover the packaged consistent example |
| GET | `/api/kit/blank.zip` | Download three blank printable training pages |
| POST | `/api/recover` | Recover a kit from multipart field `images` (2–3 JPEG/PNG files, maximum 10 MB per file) |

Recovery responses expose the case identifier, decision status, reason, task states, source and missing pages, observations, integrity label and training-mode warning. Errors are returned using a structured error code and message.

## Deployment

The competition demo is hosted on a Linux VPS without Docker. Uvicorn is managed by systemd, bound to a loopback port, and published over HTTPS through Plesk/nginx.

```text
Browser → HTTPS / nginx → Uvicorn (127.0.0.1:8766) → FastAPI → Recovery engine
```

For self-hosting, install the application and dependencies using the Linux quick start, then configure a dedicated non-root service account and a systemd unit using your own installation path. Configure the reverse proxy to forward requests to the loopback port and enforce an appropriate request-body limit (for example, 35 MiB for the multipart upload envelope). Keep the application-level limits active as well.

Use `/api/health` and the public smoke script to verify the service after deployment. Keep service credentials and host-specific configuration out of the public repository.

## Repository layout

```text
.kiro/              Kiro specifications, steering and hook configuration
competition_app/    FastAPI application and web interface
competition_demo/   Consistent-case demonstration fixtures
shipment/           Recovery kits and synthetic optical fixtures
qa/                 HTTP acceptance and upload-hardening tests
manual_baseline/    Manual comparison inputs
scripts/            Verification utilities
evidence/          Development and validation evidence
gp.py              Optical recovery and workflow reconstruction
human_gate.py      Shipment reconciliation and decision presentation
requirements.txt   Pinned Python dependencies
```

## Privacy, security and limitations

- The public demo is intended for synthetic training kits. Do not upload confidential or personal records.
- Images are processed using request-scoped temporary files. The application attempts cleanup at the end of the request; it does not implement permanent user-image storage.
- The application checks input sizes and validates image decoding before recovery. These controls and tests do not constitute an independent security or load audit.
- `HASH_MATCH_NOT_AUTHENTICATED` means the digest matches the reconstructed content. It does not prove who created a document, authenticate handwritten decisions or provide a cryptographic signature.
- Missing or ambiguous observations must not be guessed. Redundant model recovery does not restore lost handwritten marks.
- This prototype is limited to the demonstrated shipment workflow and supported GHOSTPACK form layout. It is not a general-purpose OCR or enterprise workflow restoration system.
- All dispatch decisions are simulated. Real operational use requires additional validation, authentication, access controls, and an appropriate human approval process.

## What's next

- Test more cameras, lighting conditions, handwriting styles and damaged documents.
- Evaluate the recovery process with operational users and compare time, effort and errors against competent alternatives.
- Strengthen document provenance and authentication.
- Extend the kit format to additional workflows and continuity scenarios.

## License

Released under the [MIT License](LICENSE). Third-party dependencies retain their respective licenses.
