# ── Base image ───────────────────────────────────────────────────────────────
FROM python:3.11-slim

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ── Working directory ─────────────────────────────────────────────────────────
WORKDIR /app

# ── Install Python dependencies first (layer caching) ─────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application files ─────────────────────────────────────────────────────
COPY app.py .
COPY rank.py .
COPY sample_candidates.json .

# ── IBM Code Engine / Cloud Run: PORT env var is injected at runtime ───────────
ENV PORT=7860
ENV GRADIO_SERVER_NAME=0.0.0.0

# ── Expose the port ───────────────────────────────────────────────────────────
EXPOSE 7860

# ── Health check ─────────────────────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:${PORT}/ || exit 1

# ── Start app ─────────────────────────────────────────────────────────────────
CMD ["python", "app.py"]
