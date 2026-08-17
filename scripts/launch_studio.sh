#!/usr/bin/env bash
# ==============================================================================
# Google Cloud Media Studio - Authenticated Cloud Run Launcher
# ==============================================================================
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-olbm-demo}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-cloud-media-studio}"
PORT="${PORT:-8080}"

echo "================================================================="
echo " Connecting to Google Cloud Media Studio via Google Auth Proxy"
echo "================================================================="
echo " Project:   ${PROJECT_ID}"
echo " Region:    ${REGION}"
echo " Service:   ${SERVICE_NAME}"
echo " Local URL: http://localhost:${PORT}"
echo "================================================================="

# Verify active gcloud authentication
ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)" 2>/dev/null || true)
if [ -z "${ACTIVE_ACCOUNT}" ]; then
    echo "⚠️  No active Google Cloud account found. Authenticating..."
    gcloud auth login
    ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)")
fi

echo "✓ Authenticated as: ${ACTIVE_ACCOUNT}"
echo "🚀 Starting authenticated proxy tunnel..."
echo "👉 Opening http://localhost:${PORT} in your browser..."

# Open browser in background after 1.5 seconds
(sleep 1.5 && (open "http://localhost:${PORT}" 2>/dev/null || xdg-open "http://localhost:${PORT}" 2>/dev/null || true)) &

# Run authenticated Cloud Run proxy
exec gcloud run services proxy "${SERVICE_NAME}" \
    --project="${PROJECT_ID}" \
    --region="${REGION}" \
    --port="${PORT}"
