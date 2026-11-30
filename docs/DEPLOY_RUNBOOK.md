# GHOSTPACK — Deployment Runbook

**Purpose:** reproducible steps to build, run and verify GHOSTPACK for the Kiroween 2026 public demo.

---

## 1. Prerequisites

| Requirement | Minimum | Notes |
|---|---|---|
| Docker | 24+ | daemon must be running |
| OR Python | 3.11–3.13 | venv without Docker |
| Free port | 8766 (or $PORT) | configurable |
| RAM | 512 MB | OpenCV + FastAPI |
| Disk | 500 MB | base image + pip deps |

No outbound internet access required at runtime after packages are installed.

---

## 2. Build the Docker image

```bash
# From the repository root
docker build -t ghostpack .

# Verify the image exists
docker images ghostpack
```

The Dockerfile uses `python:3.12-slim` and `opencv-python-headless` (no display server needed). The image installs from `requirements-docker.txt`.

**Expected build output (last lines):**
```
Successfully installed fastapi-0.115.6 ... uvicorn-0.32.1 ...
```

---

## 3. Run the container

### Local development / judging

```bash
docker run --rm -p 8766:8766 ghostpack
# Open: http://localhost:8766
```

### Cloud hosts that inject PORT (Render / Railway / Fly.io)

Cloud platforms set a `PORT` environment variable automatically. The app reads it:

```bash
docker run --rm -e PORT=10000 -p 10000:10000 ghostpack
```

No other environment variables are required. No secrets are needed.

---

## 4. Verify startup

```bash
# Health endpoint (expect: {"status":"ok","demo_only":true})
curl http://localhost:8766/api/health

# Conflict demo (expect: DISPATCH_BLOCKED, STOCK_CONFLICT)
curl http://localhost:8766/api/demo/conflict | python -m json.tool

# Clean demo (expect: DISPATCH_ALLOWED, VERIFIED_CHAIN)
curl http://localhost:8766/api/demo/clean | python -m json.tool
```

---

## 5. Run the smoke test against a public URL

```bash
# After deploying to HTTPS
python scripts/smoke_public.py https://your-demo.example
```

The smoke script checks UI rendering, health, conflict, and clean scenarios without uploading any data.

---

## 6. Run HTTP contract tests against any server

```bash
# Against localhost
export GHOSTPACK_TEST_URL=http://127.0.0.1:8766
python -m unittest -v qa.test_http_contract

# Against a public URL (requires the server to be accessible)
export GHOSTPACK_TEST_URL=https://your-demo.example
python -m unittest -v qa.test_http_contract
```

---

## 7. Run the full regression suite (local only)

The full suite includes optical scan tests that require OpenCV and the synthetic PNG fixtures.

```bash
# Server must be running in a separate terminal first
export GHOSTPACK_TEST_URL=http://127.0.0.1:8766
python -m unittest discover -s . -p "test_*.py" -v
# Expected: Ran 58 tests ... OK
```

---

## 8. Cloud deployment guide (Render.com — no cost tier available)

1. Push repo to GitHub (verify `.gitignore` excludes `physical*/`, `.env`, `.venv/`).
2. Create new Render **Web Service** → Docker environment → connect repo.
3. Render sets `PORT` automatically; the app's CMD reads it.
4. Health check path: `/api/health` → HTTP 200.
5. Set **disk storage to ephemeral** — no persistent uploads.
6. After deploy: run `python scripts/smoke_public.py https://your-app.onrender.com`.
7. Update README with the verified HTTPS URL and date.

**Note on free tier:** Render free services spin down after 15 minutes of inactivity. The first request after spin-down triggers a cold start (20–40 seconds). For judging, pre-warm with a health check curl.

---

## 9. Reverse proxy (nginx, if hosting on a VPS)

```nginx
server {
    listen 443 ssl;
    server_name your-demo.example;

    # SSL config (certbot / Let's Encrypt)
    ssl_certificate     /etc/letsencrypt/live/your-demo.example/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-demo.example/privkey.pem;

    # Cap upload body size matching application limit
    client_max_body_size 32m;

    location / {
        proxy_pass http://127.0.0.1:8766;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 90;
    }
}
```

---

## 10. Security checklist before making public

- [ ] `python scripts/preflight_public_repo.py` → PASS
- [ ] `python scripts/smoke_public.py https://PUBLIC_URL` → PASS
- [ ] No `.env`, `.venv/`, `physical*/` in `git ls-files`
- [ ] No secrets in `git log --all -p` output
- [ ] Error responses do not contain filesystem paths (covered by `test_no_filesystem_path_in_error_message`)
- [ ] `demo_only: true` in every API response (covered by contract tests)
- [ ] `integrity: "HASH_MATCH_NOT_AUTHENTICATED"` label present (covered by `test_hash_match_not_authenticated_label_present`)
- [ ] Container runs as non-root user `ghostpack`
- [ ] No writable persistent volume mounted

---

## 11. Startup command reference

| Environment | Command |
|---|---|
| Docker local | `docker run --rm -p 8766:8766 ghostpack` |
| Docker cloud (PORT injected) | `docker run --rm -e PORT=$PORT -p $PORT:$PORT ghostpack` |
| Python venv local | `.venv/Scripts/python -m uvicorn competition_app.main:app --host 127.0.0.1 --port 8766` |
| Python venv public | `.venv/bin/python -m uvicorn competition_app.main:app --host 0.0.0.0 --port 8766 --workers 1` |

---

## 12. Unresolved issues (at Gate 2B)

| Issue | Status | Required for public demo |
|---|---|---|
| Docker image not built (daemon was offline during Gate 2B session) | ⚠ Untested locally | Build with `docker build -t ghostpack .` after starting Docker Desktop |
| No live public HTTPS URL | ⚠ Not deployed | Required for Kiroween submission |
| Video not recorded | ⚠ Not done | Required for submission |
| `README.txt` untracked delivery note | ℹ Intentional | No action needed |
| Render free tier cold starts | ℹ Known | Pre-warm before judging |

---

## 13. Demonstration scenario not to be changed

`GET /api/demo/conflict` and `GET /api/demo/clean` call `human_gate.recover_images()` on synthetic PNG files from `shipment/B/filled_synthetic/` and `competition_demo/clean/`. These paths must remain in the container. The demo does not use hardcoded results.
