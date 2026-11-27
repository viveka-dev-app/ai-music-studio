#!/usr/bin/env bash
set -euo pipefail
: "${DOCKERHUB_USER:?Set DOCKERHUB_USER}"
TAG="${TAG:-v0.1}"
REPO="${ACE_REPO:-https://github.com/ace-step/ACE-Step-1.5.git}"
REV="${ACE_REV:-main}" # For production set to an immutable commit SHA.
ROOT="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git clone "$REPO" "$TMP/ACE-Step-1.5"
cd "$TMP/ACE-Step-1.5"
git checkout "$REV"
echo "ACE-Step revision: $(git rev-parse HEAD)"
cp "$ROOT/Dockerfile" ./Dockerfile.music-studio
docker buildx build --platform linux/amd64 -f Dockerfile.music-studio -t "${DOCKERHUB_USER}/ai-music-studio-acestep:${TAG}" --load .
echo "Built ${DOCKERHUB_USER}/ai-music-studio-acestep:${TAG}"
