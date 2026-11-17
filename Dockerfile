# One image for the app, the worker and the migrate job (compose.yaml).
FROM python:3.12.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
# Install Debian security updates the base image does not have yet (Trivy found fixable
# HIGH vulnerabilities in apt and zlib1g on 2026-11-15).
# OCR (S-14 D5): Tesseract with English data, and the DejaVu font the accuracy test draws with.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 app

COPY requirements.txt .
# pip is needed only to install; it is removed afterwards because it (and the libraries it
# bundles: urllib3, msgpack, pkg_resources) carried fixable vulnerabilities (Trivy, 2026-11-15)
# and the running app never uses it.
RUN pip install -r requirements.txt && python -m pip uninstall -y pip

COPY alembic.ini .
COPY src ./src

# Uploaded files live in the `storage` volume mounted here (2 GiB total, 10 MB per file).
ENV PYTHONPATH=/app/src \
    JOBSBOARD_STORAGE_DIR=/data/storage
RUN mkdir -p /data/storage && chown -R app:app /data

USER app
EXPOSE 8000
# The app answers on /openapi.json once it is up. The worker overrides the command, so
# compose.yaml turns this check off for it.
HEALTHCHECK --interval=10s --timeout=5s --retries=10 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/openapi.json', timeout=3)"]
CMD ["uvicorn", "jobsboard.api:app", "--host", "0.0.0.0", "--port", "8000"]
