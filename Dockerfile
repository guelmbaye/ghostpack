# GHOSTPACK Gate 2B — production Dockerfile
#
# Uses opencv-python-headless (no display server required on Linux containers).
# Non-root user, PORT env var for cloud host injection, Docker HEALTHCHECK.
#
# Build:
#   docker build -t ghostpack .
#
# Run locally:
#   docker run --rm -p 8766:8766 ghostpack
#   curl http://localhost:8766/api/health
#
# Cloud (Render / Railway / Fly.io inject PORT automatically):
#   docker run --rm -e PORT=10000 -p 10000:10000 ghostpack

FROM python:3.12-slim

# libglib2 is required by opencv-python-headless on slim images
RUN apt-get update \
    && apt-get install -y --no-install-recommends libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies (separate layer for cache efficiency).
# requirements-docker.txt uses opencv-python-headless instead of opencv-python.
COPY requirements-docker.txt ./
RUN pip install --no-cache-dir -r requirements-docker.txt

# Copy application source and read-only synthetic fixtures.
# Never copy .venv, evidence/, physical*/, or personal photos.
COPY gp.py human_gate.py oracle_shipment.py ./
COPY competition_app/ ./competition_app/
COPY shipment/ ./shipment/
COPY competition_demo/ ./competition_demo/

# Non-root user — prevents container escape privilege escalation
RUN useradd --create-home --shell /bin/bash ghostpack
USER ghostpack

# PORT env var: cloud hosts inject this; default to 8766 for local runs
ENV PORT=8766
EXPOSE 8766

# Health check — cloud load balancers and docker-compose use this
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD python -c \
        "import urllib.request, os; \
         urllib.request.urlopen('http://localhost:' + os.environ.get('PORT','8766') + '/api/health', timeout=5)"

# Single uvicorn worker — avoids multiprocessing issues with OpenCV on some hosts
CMD ["sh", "-c", "python -m uvicorn competition_app.main:app --host 0.0.0.0 --port ${PORT} --workers 1 --no-access-log"]
