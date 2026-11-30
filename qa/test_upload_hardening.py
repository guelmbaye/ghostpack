r"""Gate 2 adversarial upload regression tests.

Run AFTER starting the server:
    .\.venv\Scripts\python.exe -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766

    $env:GHOSTPACK_TEST_URL = 'http://127.0.0.1:8766'
    .\.venv\Scripts\python.exe -m unittest -v qa.test_upload_hardening
"""
import io
import json
import os
from pathlib import Path
import struct
import unittest
import urllib.error
import urllib.request
import uuid
import zlib

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get('GHOSTPACK_TEST_URL', 'http://127.0.0.1:8766').rstrip('/')

# Helpers shared with test_http_contract
def request(path, method='GET', data=None, content_type=None):
    headers = {'Accept': 'application/json'}
    if content_type:
        headers['Content-Type'] = content_type
    req = urllib.request.Request(BASE + path, method=method, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def build_multipart(*parts):
    """parts: list of (filename, mime, bytes)"""
    boundary = 'GPTEST-' + uuid.uuid4().hex
    body = bytearray()
    for filename, mime, data in parts:
        body += (f'--{boundary}\r\n'
                 f'Content-Disposition: form-data; name="images"; filename="{filename}"\r\n'
                 f'Content-Type: {mime}\r\n\r\n').encode('ascii')
        body += data + b'\r\n'
    body += f'--{boundary}--\r\n'.encode('ascii')
    return bytes(body), f'multipart/form-data; boundary={boundary}'


def valid_png():
    """Minimal valid 1×1 white PNG."""
    png = (b'\x89PNG\r\n\x1a\n'
           b'\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde'
           b'\x00\x00\x00\x0cIDATx\x9cc\xfc\xff\xff?\x00\x05\xfe\x02\xfe\xdc\xccy\x1b'
           b'\x00\x00\x00\x00IEND\xaeB`\x82')
    return png


class UploadHardeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(BASE + '/api/health', timeout=5) as r:
                r.read()
        except Exception as exc:
            raise RuntimeError(f'No server at {BASE}. Start the app first. ({exc})') from exc

    # ── count checks ──────────────────────────────────────────────────────────

    def test_zero_files_rejected(self):
        boundary = 'NOFILES'
        body = f'--{boundary}--\r\n'.encode()
        status, data = request('/api/recover', 'POST', body,
                               f'multipart/form-data; boundary={boundary}')
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)
        self.assertNotEqual(data.get('authorization'), True)

    def test_four_files_rejected(self):
        p = ROOT / 'shipment' / 'B' / 'filled_synthetic' / 'A.png'
        body, ct = build_multipart(
            ('A.png', 'image/png', p.read_bytes()),
            ('A2.png', 'image/png', p.read_bytes()),
            ('A3.png', 'image/png', p.read_bytes()),
            ('A4.png', 'image/png', p.read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)

    # ── size checks ───────────────────────────────────────────────────────────

    def test_oversize_single_file_rejected(self):
        """11 MB of valid-looking PNG header + garbage body."""
        big_payload = valid_png() + b'\x00' * (11 * 1024 * 1024)
        body, ct = build_multipart(
            ('big.png', 'image/png', big_payload),
            ('B.png',   'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)

    # ── content-type / decode checks ──────────────────────────────────────────

    def test_non_image_text_file_rejected(self):
        """A .txt file sent with image/png mime must be rejected after decode check."""
        body, ct = build_multipart(
            ('not_an_image.png', 'image/png', b'this is plaintext not an image'),
            ('B.png', 'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)

    def test_truncated_png_rejected(self):
        """Valid PNG header, truncated IDAT."""
        truncated = valid_png()[:20]  # cut off before IDAT
        body, ct = build_multipart(
            ('trunc.png', 'image/png', truncated),
            ('B.png', 'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)

    def test_valid_png_but_bad_qr_rejected(self):
        """Valid PNG image decoding passes PIL verify but should fail QR scan in core."""
        body, ct = build_multipart(
            ('solid.png', 'image/png', valid_png()),
            ('B.png', 'image/png', valid_png()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        # May be 400 (bad QR) — must not be 200 with authorization=true
        self.assertNotEqual(data.get('authorization'), True)
        self.assertNotIn('DISPATCH_ALLOWED', str(data.get('status', '')))

    # ── security / integrity checks ───────────────────────────────────────────

    def test_no_authorization_true_in_error_responses(self):
        """Error responses must never carry authorization:true."""
        body, ct = build_multipart(
            ('fake.png', 'image/png', b'garbage'),
            ('B.png', 'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        _, data = request('/api/recover', 'POST', body, ct)
        self.assertNotEqual(data.get('authorization'), True)

    def test_hash_match_not_authenticated_label_present(self):
        """Successful recovery must label digest as HASH_MATCH_NOT_AUTHENTICATED, not 'authenticated'."""
        root = ROOT / 'shipment' / 'B' / 'filled_synthetic'
        body, ct = build_multipart(
            ('A.png', 'image/png', (root/'A.png').read_bytes()),
            ('B.png', 'image/png', (root/'B.png').read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertEqual(status, 200)
        self.assertEqual(data.get('integrity'), 'HASH_MATCH_NOT_AUTHENTICATED')

    def test_no_filesystem_path_in_error_message(self):
        """Error messages must not expose absolute filesystem paths."""
        body, ct = build_multipart(
            ('evil.png', 'image/png', b'not an image'),
            ('B.png', 'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        _, data = request('/api/recover', 'POST', body, ct)
        msg = json.dumps(data)
        # Must not contain Windows or Unix absolute path patterns
        self.assertNotRegex(msg, r'[A-Z]:\\\\|[A-Z]:/|/home/|/Users/')

    def test_duplicate_pages_idempotent_blocked(self):
        """Same page A twice from conflict kit — must still block, not authorise."""
        p = ROOT / 'shipment' / 'B' / 'filled_synthetic' / 'A.png'
        body, ct = build_multipart(
            ('A.png', 'image/png', p.read_bytes()),
            ('A_copy.png', 'image/png', p.read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        # Should be a 400 (insufficient pages — same page twice) or 200 blocked; never DISPATCH_ALLOWED
        if status == 200:
            self.assertNotEqual(data.get('status'), 'DISPATCH_ALLOWED')
        else:
            self.assertGreaterEqual(status, 400)
            self.assertIn('error', data)

    def test_empty_file_rejected(self):
        body, ct = build_multipart(
            ('empty.png', 'image/png', b''),
            ('B.png', 'image/png', (ROOT/'shipment'/'B'/'filled_synthetic'/'B.png').read_bytes()),
        )
        status, data = request('/api/recover', 'POST', body, ct)
        self.assertGreaterEqual(status, 400)
        self.assertIn('error', data)

    # ── clean and conflict demo still work after hardening ────────────────────

    def test_conflict_demo_unaffected(self):
        status, data = request('/api/demo/conflict')
        self.assertEqual(status, 200)
        self.assertEqual(data['status'], 'DISPATCH_BLOCKED')
        self.assertEqual(data['reason'], 'STOCK_CONFLICT')

    def test_clean_demo_unaffected(self):
        status, data = request('/api/demo/clean')
        self.assertEqual(status, 200)
        self.assertEqual(data['status'], 'DISPATCH_ALLOWED')
        self.assertIs(data['demo_only'], True)
        self.assertTrue(data.get('warning'))


if __name__ == '__main__':
    unittest.main()
