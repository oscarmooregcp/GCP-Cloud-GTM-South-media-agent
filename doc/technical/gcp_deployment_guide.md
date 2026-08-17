# GCP Agent Engine Deployment Guide: SelectQuote Media Agent

Comprehensive instructions to deploy the **SelectQuote Term Life Media-Generating Agent** directly to **GCP Agent Engine (Vertex AI Reasoning Engine)**.

---

## 📋 Architecture & Resource Summary

* **GCP Project ID**: `olbm-demo`
* **Region**: `us-central1`
* **Staging Cloud Storage Bucket**: `gs://olbm-selectquote-mediaagent-stagingbucket`
* **Reasoning & Vision QA Model**: `gemini-3.6-flash`
* **Generation & Outpainting Model**: `imagen-4-ultra`

```
+---------------------------+       +------------------------------------+       +------------------------------------+
| Local ADK Agent Codebase  |  -->  | Cloud Storage Staging Bucket       |  -->  | GCP Agent Engine                   |
| (SelectQuoteMediaAgent)   |       | gs://olbm-selectquote-mediaagent...|       | (Vertex AI Reasoning Engine)       |
+---------------------------+       +------------------------------------+       +------------------------------------+
                                                                                                  |
                                                                                                  v
                                                                                +------------------------------------+
                                                                                | Live Agent Resource Endpoint       |
                                                                                | projects/olbm-demo/locations/...   |
                                                                                +------------------------------------+
```

---

## 🛠️ Step-by-Step Deployment Instructions

### Step 1: Enable Google Cloud APIs
Ensure Vertex AI and Cloud Storage APIs are enabled on your project:
```bash
gcloud services enable aiplatform.googleapis.com storage.googleapis.com --project=olbm-demo
```

### Step 2: Authenticate Application Default Credentials (ADC)
Authorize your local shell to deploy to Vertex AI:
```bash
gcloud config set project olbm-demo
gcloud auth application-default login
```

### Step 3: Verify or Create the GCS Staging Bucket
The staging bucket stores the serialized Python package and agent artifacts during deployment:
```bash
gcloud storage buckets create gs://olbm-selectquote-mediaagent-stagingbucket --location=us-central1 --project=olbm-demo
```

### Step 4: Execute Deployment
Run the automated deployment script:
```bash
./venv/bin/python scripts/deploy_gcp.py
```

#### What Happens Under the Hood:
1. **Packaging**: Vertex AI inspects `SelectQuoteMediaAgent`, serializes its 5 tools, and bundles requirements (`google-genai`, `pillow`, `pydantic`).
2. **Staging**: Uploads the bundle to `gs://olbm-selectquote-mediaagent-stagingbucket/`.
3. **Provisioning**: Deploys a managed, serverless Reasoning Engine instance on GCP.
4. **Live Endpoint**: Returns the resource name (e.g. `projects/olbm-demo/locations/us-central1/reasoningEngines/1234567890`).

---

## 🧪 Invoking the Cloud-Deployed Agent

After deployment, any service or script can invoke the cloud agent via the Python SDK:

```python
import vertexai
from vertexai.preview import reasoning_engines

vertexai.init(project="olbm-demo", location="us-central1")

# Load your deployed reasoning engine by resource name
remote_agent = reasoning_engines.ReasoningEngine(
    "projects/olbm-demo/locations/us-central1/reasoningEngines/<RESOURCE_ID>"
)

# Run prompt synthesis
expanded = remote_agent.query(
    action="expand_prompt",
    payload={
        "demographic": "Asian couple in their 50s with adult children",
        "activity": "Raking autumn leaves together in suburban front yard",
        "channels": ["MMS", "Paid Social", "Email"],
        "hex_colors": ["#EF7000", "#00859A", "#FFC019"],
        "tags": {
            "seasonality": "Autumn 2026",
            "campaign": "TermLife_Q3",
            "demographic": "50s-60s Asian"
        }
    }
)

# Run 4-variant generation
media = remote_agent.query(
    action="generate",
    payload={
        "expanded_prompt": expanded,
        "aspect_ratio": "1:1",
        "num_samples": 4,
        "tags": {"campaign": "TermLife_Q3"}
    }
)
print(f"Generated {len(media)} live campaign variants from GCP Agent Engine!")
```

---

## 📊 Monitoring in Google Cloud Console

1. Navigate to **Google Cloud Console** -> **Vertex AI** -> **Reasoning Engines** (or Agent Builder).
2. Select Project `olbm-demo` and Region `us-central1`.
3. View real-time query logs, latencies, error rates, and live model calls.
