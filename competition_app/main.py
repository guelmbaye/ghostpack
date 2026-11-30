# GHOSTPACK competition_app — Kiro-built FastAPI adapter over the verified Gate 0 core
import io
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image as _PIL

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import human_gate  # verified Gate 0H core — do not reimplement

DEMO_WARNING = 'Training simulation; not a real dispatch authorization'
MAX_FILES = 3
MAX_BYTES = 10 * 1024 * 1024

# Hard-cap request body to slightly over 3 × MAX_BYTES + multipart overhead
_MAX_BODY = MAX_FILES * MAX_BYTES + 65536

# Synthetic (non-personal) demo images shipped with the repo
DEMO_CONFLICT = [ROOT / 'shipment' / 'B' / 'filled_synthetic' / 'A.png',
                  ROOT / 'shipment' / 'B' / 'filled_synthetic' / 'B.png']
DEMO_CLEAN = [ROOT / 'competition_demo' / 'clean' / 'A.png',
               ROOT / 'competition_demo' / 'clean' / 'B.png']

app = FastAPI(title='GHOSTPACK Gate 2', docs_url=None, redoc_url=None, openapi_url=None)

# Enforce a hard content-length cap before the full body is buffered.
# Per-file payload sizes are checked again below for chunked transfers.


@app.middleware('http')
async def enforce_body_size(request: Request, call_next):
    if request.method == 'POST':
        cl = request.headers.get('content-length')
        if cl and int(cl) > _MAX_BODY:
            return JSONResponse(
                status_code=413,
                content={'error': {'code': 'REQUEST_TOO_LARGE',
                                   'message': f'Request body exceeds {_MAX_BODY // 1024 // 1024} MB limit.'},
                         'demo_only': True})
    return await call_next(request)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Flatten our RecoveryError detail dict into top-level JSON keys."""
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={'error': {'code': 'ERROR', 'message': str(exc.detail)}, 'demo_only': True})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={'error': {'code': 'VALIDATION_ERROR', 'message': 'Malformed request.'}, 'demo_only': True})


class RecoveryError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(status_code=status_code,
                         detail={'error': {'code': code, 'message': message},
                                 'demo_only': True})


def present(report: dict) -> dict:
    # Derive every field from the real core output; never invent data
    ref = report['reference_output']
    observations = {tid: {page: list(vals) for page, vals in
                          (state.get('observations') or {}).items()}
                    for tid, state in ref['states'].items()}
    return {
        'case': report['case'],
        'status': report['status'],
        'reason': report['reason'],
        'states': report['states'],
        'source_pages': report['source_pages'],
        'missing_pages': report['missing_pages'],
        'observations': observations,
        'integrity': report['integrity'],
        'demo_only': True,
        'warning': DEMO_WARNING,
    }


def recover_paths(paths) -> dict:
    try:
        report = human_gate.recover_images([str(p) for p in paths])
    except ValueError as exc:
        message = str(exc)
        code = ('MIXED_KITS' if 'mixed or inconsistent kits' in message
                else 'INSUFFICIENT_PAGES' if 'at least two different pages' in message
                else 'UNVERIFIED_MARKS' if 'fiducial' in message or 'unreadable' in message or 'QR unreadable' in message
                else 'READ_ERROR')
        # Never leak filesystem paths back to the client
        message = message.replace('\\', '/').split('/')[-1] if '/' in message else message
        raise RecoveryError(400, code, human_message(code, message))
    except Exception:
        raise RecoveryError(400, 'READ_ERROR', 'Recovery refused: the images could not be read as a valid GHOSTPACK kit. Fail closed; no dispatch decision was made.')
    return report


def human_message(code: str, detail: str) -> str:
    texts = {
        'MIXED_KITS': 'These pages come from two different GHOSTPACK kits. A mixed set cannot be reconciled. Upload all pages from one case only.',
        'INSUFFICIENT_PAGES': 'At least two different pages of the same kit are required to reconstruct the record. Upload 2 or 3 pages.',
        'UNVERIFIED_MARKS': 'A page could not be scanned reliably (missing corner fiducials, unreadable QR, or indeterminate marks). Recrop the full page and retry.',
        'READ_ERROR': 'One image could not be decoded or does not belong to a GHOSTPACK kit. Re-photograph the page so all four corners and the QR code are visible.',
    }
    return texts.get(code, detail or 'Recovery refused; no dispatch decision was made.')


@app.get('/api/health')
def health():
    return {'status': 'ok', 'demo_only': True}


@app.get('/api/kit/blank.zip',
         summary='Download a printable blank GHOSTPACK kit (3 pages)',
         response_class=StreamingResponse)
def kit_blank():
    """Stream a ZIP of the blank printable kit pages (A, B, C).
    These are synthetic training pages only — no personal data.
    Print at A4 / Letter, full page, all four corner squares must be visible.
    """
    kit_dir = ROOT / 'shipment' / 'B' / 'blank'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for page in ('A', 'B', 'C'):
            p = kit_dir / f'{page}.png'
            if p.exists():
                zf.write(p, f'GHOSTPACK_blank_page_{page}.png')
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type='application/zip',
        headers={'Content-Disposition': 'attachment; filename="GHOSTPACK_blank_kit.zip"'},
    )


@app.get('/api/demo/conflict')
def demo_conflict():
    return present(recover_paths(DEMO_CONFLICT))


@app.get('/api/demo/clean')
def demo_clean():
    return present(recover_paths(DEMO_CLEAN))


@app.post('/api/recover')
async def recover(images: list[UploadFile] = File(...)):
    if len(images) < 2:
        raise RecoveryError(400, 'INSUFFICIENT_PAGES',
                            'Upload at least 2 pages of the same kit (2 or 3 JPEG/PNG images).')
    if len(images) > MAX_FILES:
        raise RecoveryError(413, 'TOO_MANY_FILES',
                            'At most 3 images can be uploaded at once.')
    tempdir = Path(tempfile.mkdtemp(prefix='ghostpack-'))
    try:
        paths = []
        for upload in images:
            # Sanitize: use only the basename, never a path
            safe_name = Path(upload.filename or 'page').name if upload.filename else 'page'
            payload = await upload.read()
            if len(payload) > MAX_BYTES:
                raise RecoveryError(413, 'FILE_TOO_LARGE',
                                    'Each image must be 10 MB or smaller.')
            if not payload:
                raise RecoveryError(400, 'READ_ERROR', 'One uploaded image is empty.')
            suffix = Path(safe_name).suffix.lower()
            if suffix not in ('.png', '.jpg', '.jpeg'):
                # Accept if content-type is image but extension is wrong; fall back to .png
                ct = (upload.content_type or '').lower()
                if 'jpeg' in ct or 'jpg' in ct:
                    suffix = '.jpg'
                else:
                    suffix = '.png'
            # Verify actual image decoding, not just content-type (R3.7)
            try:
                img = _PIL.open(io.BytesIO(payload))
                img.verify()
            except Exception:
                raise RecoveryError(400, 'READ_ERROR',
                                    f'"{safe_name}" could not be decoded as a valid image. '
                                    'Upload a JPEG or PNG photograph of the full GHOSTPACK page.')
            p = tempdir / f'page-{len(paths)}{suffix}'
            p.write_bytes(payload)
            paths.append(p)
        return present(recover_paths(paths))
    finally:
        shutil.rmtree(tempdir, ignore_errors=True)


@app.get('/')
def index():
    return FileResponse(ROOT / 'competition_app' / 'static' / 'index.html')


app.mount('/static', StaticFiles(directory=ROOT / 'competition_app' / 'static'), name='static')


@app.on_event('startup')
async def on_startup():
    import logging
    logging.getLogger('uvicorn').info(
        'GHOSTPACK demo app started — demo_only=True, no real dispatch'
    )


if __name__ == '__main__':
    import os
    import uvicorn
    port = int(os.environ.get('PORT', 8766))
    uvicorn.run('competition_app.main:app', host='0.0.0.0', port=port, workers=1)
