# ── Base image ────────────────────────────────────────────────────────────────
FROM python:3.13-slim

# Metadata
LABEL maintainer="DropBot"
LABEL description="The Witcher TRPG Discord bot"

# ── Environment ───────────────────────────────────────────────────────────────
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ── Working directory ─────────────────────────────────────────────────────────
WORKDIR /app

# ── Dependencies ──────────────────────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Application code ──────────────────────────────────────────────────────────
COPY bot.py .
COPY models/      models/
COPY calculators/ calculators/
COPY commands/    commands/
COPY utils/       utils/

# ── Data directory ────────────────────────────────────────────────────────────
RUN mkdir -p /app/data

# ── Run ───────────────────────────────────────────────────────────────────────
CMD ["python", "bot.py"]
