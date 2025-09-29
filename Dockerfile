# ───────── Base image ─────────
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ───────── Install dependencies ─────────
WORKDIR /app

# Install system deps (untuk requests, lxml, bs4 dsb)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# ───────── Copy project files ─────────
COPY . .

# ───────── Run with Uvicorn (Gunicorn recommended for prod) ─────────
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
