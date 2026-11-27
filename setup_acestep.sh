#!/usr/bin/env bash
set -euo pipefail

# mkdir /workspace

cd /workspace

# Install uv if not available
if ! command -v uv >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

# Download ACE-Step source
if [ ! -d ACE-Step-1.5 ]; then
    git clone https://github.com/ace-step/ACE-Step-1.5.git
fi

cd ACE-Step-1.5

# Install Python dependencies
# ACE-Step's Linux image uses Python 3.11. Be explicit here so uv does not
# silently select a newer system Python with a different dependency set.
uv python install 3.11

# CUDA/PyTorch packages are large and uv's normal progress UI is easy to miss
# in a non-interactive SSH session. Verbose output makes ongoing work visible.
export UV_HTTP_TIMEOUT=600
export UV_LINK_MODE=copy
echo "Installing ACE-Step dependencies (this can take several minutes)..."
uv sync --frozen --no-dev --python 3.11 --verbose

# Avoid hf_transfer errors
export HF_HUB_ENABLE_HF_TRANSFER=0

# Download required models
uv run acestep-download

uv run acestep-download --model acestep-v15-xl-turbo

echo "ACE-Step installation completed."
