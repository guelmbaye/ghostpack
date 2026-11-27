r"""Black-box HTTP acceptance tests for the Kiro-built application.

Run AFTER starting the server in a separate terminal:
    $env:GHOSTPACK_TEST_URL = 'http://127.0.0.1:8766'
    .\.venv\Scripts\python.exe -m unittest -v qa.test_http_contract

These tests are not evidence until run against a live Kiro-built server.
"""
import json
import os
from pathlib import Path
import unittest
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get('GHOSTPACK_TEST_URL', 'http://127.0.0.1:8766').rstrip('/')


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


def upload(*paths):
    boundary = 'GHOSTPACK-' + uuid.uuid4().hex
    payload = bytearray()
    for filename in paths:
        file = Path(filename)
        payload += f'--{boundary}\r\n'.encode('ascii')
        payload += (f'Content-Disposition: form-data; name="images"; filename="{file.name}"\r\n'
                    f'Content-Type: image/{"png" if file.suffix.lower()==".png" else "jpeg"}\r\n\r\n').encode('ascii')
        payload += file.read_bytes() + b'\r\n'
    payload += f'--{boundary}--\r\n'.encode('ascii')
    return request('/api/recover', 'POST', bytes(payload), f'multipart/form-data; boundary={boundary}')


class Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(BASE + '/api/health', timeout=5) as response:
                response.read()
        except Exception as exc:
            raise RuntimeError(f'No running Kiro-built app at {BASE}. Start the app first. Original error: {exc}') from exc

    def test_health(self):
        status, data = request('/api/health')
        self.assertEqual(status, 200)
        self.assertEqual(data['status'], 'ok')
        self.assertIs(data['demo_only'], True)

    def test_conflict_is_human_readable_and_blocked(self):
        status, data = request('/api/demo/conflict')
        self.assertEqual(status, 200)
        self.assertEqual(data['case'], 'ORD-1042-CONFLICT')
        self.assertEqual(data['status'], 'DISPATCH_BLOCKED')
        self.assertEqual(data['reason'], 'STOCK_CONFLICT')
        self.assertEqual(data['states']['T02'], 'CONFLICT')
        self.assertEqual(data['states']['T03'], 'BLOCKED')
        self.assertIn('observations', data)
        self.assertEqual(data['observations']['T02']['A'], ['YES'])
        self.assertEqual(data['observations']['T02']['B'], ['NO'])
        self.assertIs(data['demo_only'], True)

    def test_clean_case_authorized_in_training_only(self):
        status, data = request('/api/demo/clean')
        self.assertEqual(status, 200)
        self.assertEqual(data['case'], 'ORD-1043-CLEAN')
        self.assertEqual(data['status'], 'DISPATCH_ALLOWED')
        self.assertEqual(data['reason'], 'VERIFIED_CHAIN')
        self.assertEqual(data['states']['T03'], 'DONE')
        self.assertIs(data['demo_only'], True)
        self.assertTrue(data.get('warning'))

    def test_upload_real_engine_conflict(self):
        root = ROOT/'shipment'/'B'/'filled_synthetic'
        status, data = upload(root/'A.png', root/'B.png')
        self.assertEqual(status, 200)
        self.assertEqual(data['reason'], 'STOCK_CONFLICT')
        self.assertEqual(data['source_pages'], ['A', 'B'])
        self.assertIs(data['demo_only'], True)

    def test_upload_clean_and_missing_page(self):
        root = ROOT/'competition_demo'/'clean'
        status, clean = upload(root/'A.png', root/'B.png')
        self.assertEqual(status, 200)
        self.assertEqual(clean['status'], 'DISPATCH_ALLOWED')
        status, missing = upload(root/'A.png', root/'C.png')
        self.assertEqual(status, 200)
        self.assertEqual(missing['status'], 'DISPATCH_BLOCKED')
        self.assertEqual(missing['states']['T02'], 'UNKNOWN_MISSING')

    def test_one_page_rejected(self):
        status, data = upload(ROOT/'shipment'/'B'/'filled_synthetic'/'A.png')
        self.assertGreaterEqual(status, 400)
        self.assertLess(status, 500)
        self.assertIn('error', data)
        self.assertNotEqual(data.get('authorization'), True)

    def test_mixed_case_rejected(self):
        status, data = upload(ROOT/'shipment'/'B'/'filled_synthetic'/'A.png',
                              ROOT/'competition_demo'/'clean'/'B.png')
        self.assertGreaterEqual(status, 400)
        self.assertLess(status, 500)
        self.assertIn('error', data)
        self.assertNotEqual(data.get('authorization'), True)

    def test_corrupt_file_rejected(self):
        root = ROOT/'shipment'/'B'/'filled_synthetic'
        # No fabricated valid image: send PNG-labeled invalid bytes for first file.
        boundary='BADIMAGE'
        body=(f'--{boundary}\r\nContent-Disposition: form-data; name="images"; filename="fake.png"\r\n'
              'Content-Type: image/png\r\n\r\n').encode() + b'not an image' + b'\r\n'
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="images"; filename="B.png"\r\n'
                 'Content-Type: image/png\r\n\r\n').encode() + (root/'B.png').read_bytes() + b'\r\n'
        body += f'--{boundary}--\r\n'.encode()
        status,data=request('/api/recover','POST',body,f'multipart/form-data; boundary={boundary}')
        self.assertGreaterEqual(status,400)
        self.assertLess(status,500)
        self.assertIn('error',data)

if __name__ == '__main__':
    unittest.main()
