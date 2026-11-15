# One image for the app, the worker and the migrate job (compose.yaml).
FROM python:3.12.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
RUN useradd --create-home --uid 10001 app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY alembic.ini .
COPY src ./src

# Uploaded files live in the `storage` volume mounted here (2 GiB total, 10 MB per file).
ENV PYTHONPATH=/app/src \
    JOBSBOARD_STORAGE_DIR=/data/storage
RUN mkdir -p /data/storage && chown -R app:app /data

USER app
EXPOSE 8000
CMD ["uvicorn", "jobsboard.api:app", "--host", "0.0.0.0", "--port", "8000"]
