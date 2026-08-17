# Google Cloud Run Deployment Guide: SelectQuote Media Studio

This guide details how to build, deploy, and scale the **SelectQuote Media Studio** on **Google Cloud Run** in `olbm-demo` (`us-central1`).

---

## 🌟 Architecture on Cloud Run

When hosted on Cloud Run, the application runs as a fully managed, auto-scaling container serving:
1. **The Interactive Web GUI**: Single-page workbench with 4-step workflow, click-to-pop lightbox, collapsible QC diagnostics, and custom change prompt editor.
2. **The FastAPI REST API**: Endpoints for prompt expansion (`/api/expand-prompt`), multi-sample generation (`/api/generate`), Vision QC (`/api/vision-qc`), remediation (`/api/remediate`), and multi-channel export (`/api/export`).
3. **Google GenAI & GCS Integration**: Connects to `gemini-3.6-flash`, `gemini-3.1-flash-image` / `imagen-4-ultra`, and direct Google Cloud Storage bucket synchronization.

```mermaid
flowchart LR
    User["Marketing Analyst (Browser)"] -->|"HTTPS / Custom Domain"| CloudRun["Google Cloud Run (selectquote-media-agent)<br/><i>2 vCPU • 2GiB RAM • Serverless Auto-scale</i>"]
    
    subgraph "Containerized Application"
        FastAPI["FastAPI & Uvicorn (Port 8080)"]
        MediaAgent["SelectQuoteMediaAgent (Google ADK)"]
        FastAPI --> MediaAgent
    end

    CloudRun --- FastAPI
    MediaAgent -->|"Prompt & QC"| Gemini["Google Gemini 3.6 Flash"]
    MediaAgent -->|"Visual Generation"| Imagen["Gemini Flash Image / Imagen 4"]
    MediaAgent -->|"Archive & Assets"| GCS["Google Cloud Storage Bucket"]
```

---

## 🚀 Deployment Methods

### Method 1: 1-Click Automated Deployment Script (Recommended)

From the project root directory, run:

```bash
./scripts/deploy_cloud_run.sh
```

This script:
1. Validates `olbm-demo` project configuration.
2. Enables necessary APIs (`run.googleapis.com`, `cloudbuild.googleapis.com`, `storage.googleapis.com`, `aiplatform.googleapis.com`).
3. Uses Google Cloud Build to containerize the source code and deploy directly to Cloud Run in `us-central1`.
4. Outputs the live public HTTPS service URL.

---

### Method 2: Manual `gcloud` Command

You can also deploy directly using `gcloud run deploy`:

```bash
gcloud run deploy cloud-media-studio \
    --source . \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --cpu 2 \
    --memory 2Gi \
    --min-instances 0 \
    --max-instances 10 \
    --timeout 300 \
    --set-env-vars "GCP_PROJECT_ID=your-project-id,GCP_REGION=us-central1,GCS_STAGING_BUCKET=gs://your-media-staging-bucket,GEMINI_API_KEY=YOUR_GEMINI_API_KEY,GEMINI_REASONING_MODEL=gemini-3.6-flash,IMAGEN_GENERATION_MODEL=gemini-3.1-flash-image" \
    --project your-project-id
```

---

## 🔧 Environment Variables Reference

| Variable | Recommended Value | Purpose |
| :--- | :--- | :--- |
| **`GCP_PROJECT_ID`** | `your-project-id` | Target Google Cloud project. |
| **`GCP_REGION`** | `us-central1` | Primary deployment region. |
| **`GCS_STAGING_BUCKET`** | `gs://your-media-staging-bucket` | Default Google Cloud Storage bucket for campaign archives. |
| **`GEMINI_API_KEY`** | *(Your API Key)* | Google GenAI API key for live generation and Vision QC. |
| **`GEMINI_REASONING_MODEL`** | `gemini-3.6-flash` | Model for prompt synthesis and 4-pillar Vision QC. |
| **`IMAGEN_GENERATION_MODEL`**| `imagen-4-ultra` | Photorealistic image generation model. |
| **`PORT`** | `8080` | Container listener port (injected automatically by Cloud Run). |

---

## 🔒 Security & Scaling Best Practices

1. **Auto-Scaling**: Configured with `--min-instances 0` to scale down to zero when idle (zero compute cost), and up to `--max-instances 10` during active campaign generation.
2. **Service Account Permissions**: Assign the Service Account the following roles:
   * `Vertex AI User` (`roles/aiplatform.user`)
   * `Storage Object Admin` (`roles/storage.objectAdmin`)
3. **Custom Domain**: In Cloud Run console, navigate to **Manage Custom Domains** to map `media.selectquote.com` or an internal enterprise domain with automatic Google-managed SSL.
