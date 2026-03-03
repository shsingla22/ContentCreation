#!/bin/bash
# ===========================================
# Run the News Curation Engine in Docker
# Useful for cloud deployment (AWS, GCP, etc.)
# ===========================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Build the Docker image
docker build -t news-curation-engine .

# Run with environment variables from .env
docker run --rm \
    --env-file .env \
    -v "$(pwd)/output:/app/output" \
    news-curation-engine "$@"
