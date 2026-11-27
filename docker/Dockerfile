# Build from the official ACE-Step source checkout (see build.sh).
ARG CUDA_VERSION=12.8.1
FROM nvidia/cuda:${CUDA_VERSION}-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8
RUN apt-get update && apt-get install -y --no-install-recommends software-properties-common build-essential git curl libsndfile1 libsndfile1-dev ffmpeg libffi-dev libssl-dev && add-apt-repository ppa:deadsnakes/ppa && apt-get update && apt-get install -y --no-install-recommends python3.11 python3.11-dev python3.11-venv && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.7 /uv /uvx /bin/
WORKDIR /app
COPY . /app
RUN uv sync --frozen --no-dev --python python3.11 && mkdir -p /app/checkpoints /app/output
ENV ACESTEP_MODE=api ACESTEP_API_HOST=0.0.0.0 ACESTEP_API_PORT=8001 ACESTEP_CONFIG_PATH=acestep-v15-turbo ACESTEP_LM_MODEL_PATH=acestep-5Hz-lm-1.7B HF_HUB_ENABLE_HF_TRANSFER=0 TOKENIZERS_PARALLELISM=false
EXPOSE 8001
# Model weights are downloaded at first startup, not baked into the image.
# API key must be provided at runtime via ACESTEP_API_KEY.
COPY <<'SH' /app/start-api.sh
#!/usr/bin/env bash
set -euo pipefail
: "${ACESTEP_API_KEY:?Set ACESTEP_API_KEY at runtime}"
export HF_HUB_ENABLE_HF_TRANSFER=0
uv run acestep-download
exec uv run python -m acestep.api_server --host 0.0.0.0 --port 8001
SH
RUN chmod +x /app/start-api.sh
HEALTHCHECK --interval=60s --timeout=10s --start-period=600s --retries=5 CMD curl -fsS http://127.0.0.1:8001/health >/dev/null || exit 1
ENTRYPOINT ["/app/start-api.sh"]
