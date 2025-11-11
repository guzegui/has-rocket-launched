# syntax=docker/dockerfile:1
FROM python:3.12-slim

# System deps (tzdata optional, helpful for correct logs)
RUN apt-get update -y && apt-get install -y --no-install-recommends \
    tzdata \
 && rm -rf /var/lib/apt/lists/*

# Create a non-root user
RUN useradd -m -u 10001 -s /usr/sbin/nologin appuser

WORKDIR /app

# Install Python deps first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install pyproject.toml
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e .

# Make src discoverable without installing package
ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Switch to non-root
USER appuser

# No ports exposed (long polling)
# Healthcheck (very light sanity import)
HEALTHCHECK --interval=1m --timeout=5s --start-period=20s \
  CMD python -c "import importlib; importlib.import_module('rocketbot')" || exit 1

# Run in foreground so systemd can track it
CMD ["python", "-m", "rocketbot"]
