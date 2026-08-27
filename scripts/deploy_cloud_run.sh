#!/usr/bin/env bash
# ==============================================================================
# Google Cloud Media Studio - Cloud Run Deployment Script
# ==============================================================================
set -euo pipefail

# Configuration Defaults
PROJECT_ID="${GCP_PROJECT_ID:-olbm-demo}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-ge-media-agent}"
STAGING_BUCKET="${GCS_STAGING_BUCKET:-gs://olbm-demo-media-studio-staging}"
GEMINI_API_KEY="${GEMINI_API_KEY:-}"

if [ -z "${GEMINI_API_KEY}" ] && [ -f .env ]; then
    GEMINI_API_KEY=$(grep -E "^(GEMINI_API_KEY|GOOGLE_API_KEY)=" .env | cut -d '=' -f2- | tr -d '"' | tr -d "'" | tr -d '\r' | head -n 1 || true)
fi

echo "================================================================="
echo " Deploying Gemini Enterprise Media Studio Agent to Cloud Run"
echo "================================================================="
echo " Project ID:      ${PROJECT_ID}"
echo " Region:          ${REGION}"
echo " Service Name:    ${SERVICE_NAME}"
echo " Staging Bucket:  ${STAGING_BUCKET}"
echo "================================================================="

# Set active GCP Project
gcloud config set project "${PROJECT_ID}" --quiet

# Ensure staging bucket exists
gcloud storage buckets create "${STAGING_BUCKET}" --location="${REGION}" --project="${PROJECT_ID}" 2>/dev/null || true

# Enable required GCP APIs
echo "Enabling Cloud Run, Artifact Registry, and Cloud Build APIs..."
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    storage.googleapis.com \
    --project="${PROJECT_ID}"

# Deploy directly from source directory using Cloud Build
echo "Building container and deploying to Cloud Run..."
gcloud run deploy "${SERVICE_NAME}" \
    --source . \
    --region="${REGION}" \
    --platform=managed \
    --allow-unauthenticated \
    --cpu=2 \
    --memory=2Gi \
    --min-instances=0 \
    --max-instances=10 \
    --timeout=300 \
    --set-env-vars="GCP_PROJECT_ID=${PROJECT_ID},GCP_REGION=${REGION},GCS_STAGING_BUCKET=${STAGING_BUCKET},GEMINI_API_KEY=${GEMINI_API_KEY},GEMINI_REASONING_MODEL=gemini-3.6-flash,IMAGEN_GENERATION_MODEL=gemini-3.1-flash-image" \
    --project="${PROJECT_ID}"

echo ""
echo "================================================================="
echo " Deployment Complete!"
echo " Service URL:"
gcloud run services describe "${SERVICE_NAME}" --platform=managed --region="${REGION}" --format="value(status.url)"
echo "================================================================="
