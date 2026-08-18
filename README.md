# Marriott Media Studio | Enterprise Creative Agent

<p align="center">
  <img src="static/marriott_logo.svg" alt="Marriott International Logo" width="280">
</p>

[![Brand](https://img.shields.io/badge/Brand-Marriott%20International%20%26%20Bonvoy-B41F3A.svg)](https://www.marriott.com/)
[![Google GenAI](https://img.shields.io/badge/Google%20GenAI-Gemini%203.6%20%26%20Flash%20Image-FF9662.svg)](https://cloud.google.com/vertex-ai)
[![Framework](https://img.shields.io/badge/Framework-Google%20ADK%20%2F%20FastAPI-861F41.svg)](https://fastapi.tiangolo.com)
[![Deployment](https://img.shields.io/badge/Runtime-GCP%20Cloud%20Run%20%26%20Vertex%20AI-C29B38.svg)](https://cloud.google.com/run)

An enterprise-grade **Marketing Media Analyst Workstation** and autonomous AI Agent built for **Marriott International & Marriott Bonvoy** with the **Google Agent Development Kit (ADK)**, **Gemini 3.6 Flash**, and **Google Cloud Run**.

The studio empowers creative, marketing, and brand teams across Marriott's 30+ hotel brands (The Ritz-Carlton, St. Regis, JW Marriott, Marriott Hotels, W Hotels, Courtyard, Autograph Collection, and Marriott Vacation Club) to synthesize, quality check, remediate, and package multi-channel brand-compliant visual marketing assets across MMS, Paid Social, Email (<200KB auto-compressed), and Master Print (300 DPI).

---

## 📸 Key Features & Capabilities

```
+----------------------------------------------------------------------------------------------------+
|                                MARRIOTT MEDIA STUDIO (v0.8.0)                                      |
+----------------------------------------------------------------------------------------------------+
| 1. Audience Targeting  -->  2. Camera Engine  -->  3. Brand Guidelines  -->  4. Channel Export     |
+----------------------------------------------------------------------------------------------------+
| LEFT: Parameter Workbench                         | RIGHT: Media Gallery & Vision QC               |
| - Top Primary Trigger (Ctrl+Enter)                | - Active Preset Quick-Jump Summary Bar         |
| - Universal Demographic & Persona Presets         | - Real-Time Shimmer Progress Stream            |
| - Optical Recipe Engine (DSLR/Lenses/Lighting)   | - Clean Unobstructed Photo Canvas              |
| - 1 to 4 Variant Output Quantity Selector         | - Click-to-Pop Full-Size Lightbox Modal        |
| - Aspect Ratios: 1:1, 4:5, 16:9, 9:16, 3:2        | - 4-Pillar Mathematical Vision QC Rubric       |
| - Brand Palette Manager + Document Parser         | - Multimodal Remediation & Inpainting          |
| - Embedded PNG Metadata Tagging                   | - Selective Multi-Channel ZIP Export Suite     |
| - Direct Google Cloud Storage (GCS) Sync          | - Live GCS Upload Confirmation Banner          |
+----------------------------------------------------------------------------------------------------+
```

### 1. Automated 5-Part Prompt Synthesis
* Powered by `gemini-3.6-flash`.
* Translates high-level creative briefs into a rigorous 5-part prompt structure:
  1. **Subject & Composition** (Demographic archetype, authentic expression, natural body language).
  2. **Lighting & Atmosphere** (Directional daylight, studio strobes, Rembrandt catchlights).
  3. **Photographic Style & Camera Specs** (Full-frame sensors, 35mm/50mm/85mm/135mm lenses, f/1.4–f/11 apertures).
  4. **Color Palette & Brand Harmony** (Strict adherence to primary and secondary hex color palettes).
  5. **Negative Prompting & Quality Safeguards** (Eliminates artificial smoothing, uncanny eyes, and anatomical deformities).

### 2. Optical Recipe & Photographic Style Engine
* Configure exact camera bodies (Nikon Z6 II, Sony A7R V, Canon EOS R5, Hasselblad H6D-100c, Leica M11, Fujifilm GFX 100 II).
* Dial in focal length, aperture slider (f/1.2 to f/16), lighting style & hardness, and film grain simulations.
* Save, clone, edit, or delete custom photography recipes.

### 3. Brand Guidelines & Intelligent Document Parser
* Upload brand PDF, DOCX, Markdown, or plain text brand playbooks.
* Agent parses color hex codes, dominant lighting philosophies, and negative guardrails automatically.
* Save custom brand palettes with active default selection.

### 4. Transparent 4-Pillar Mathematical Vision QC Rubric
Every variant is mathematically evaluated across 4 objective categories totaling 100 points:
* 🖐️ **Hand Anatomy & 5-Finger Precision** (`30 pts`): Counts fingers, verifies natural joint flexion, and ensures no merged digits.
* 👁️ **Specular Pupil Catchlights** (`25 pts`): Validates specular glints and realistic gaze direction.
* 🔬 **Micro-Skin Realism & Pores** (`25 pts`): Measures natural pore distribution, wrinkles, and prevents waxy smoothing.
* ☀️ **Lighting & Brand Harmony** (`20 pts`): Measures color temperature ratio, brand alignment, and candid expressions.

$$\text{Overall Score} = \text{Anatomy (30)} + \text{Catchlights (25)} + \text{Skin (25)} + \text{Lighting (20)} = \mathbf{100\%}$$

### 5. Multi-Channel Export Engine & Cloud Storage Sync
* Selectively packages chosen formats (MMS, Paid Social, Email, Master Print).
* **Strict Email Hero Cap**: Automatically compresses email deliverables to **< 200 KB** using dynamic iterative quality stepping.
* **Master Print**: Embeds 300 DPI resolution headers.
* **Direct GCS Sync**: Uploads deliverables and ZIP packages directly to Google Cloud Storage buckets.

---

## 📁 Repository Directory Structure

```text
GCP_Cloud_GTM_South_media_agent/
├── agent/
│   ├── __init__.py
│   ├── config.py                   # Environment parameters, project ID & model bindings
│   ├── prompts.py                  # Universal Brand Playbook & 5-Part Prompt Framework
│   ├── agent.py                    # GCP Reasoning Engine / ADK Agent class (CloudMediaStudioAgent)
│   ├── personas.py                 # Demographic starter presets & Custom Persona Manager
│   ├── recipes.py                  # Photography optical recipe engine
│   ├── palettes.py                 # Brand guidelines parser & Palette Manager
│   └── tools/                      # Specialized ADK Tools
│       ├── __init__.py
│       ├── prompt_expansion.py     # Gemini 3.6 Flash prompt expansion tool
│       ├── generation.py           # Google GenAI image generation & fallback tool
│       ├── vision_qc.py            # Mathematical 4-pillar Vision QC tool
│       ├── remediation.py          # Multimodal inpainting & custom change prompt tool
│       └── export.py               # Multi-channel ZIP & 200KB email compressor tool
├── api/
│   ├── __init__.py
│   └── app.py                      # FastAPI REST application, Auth, & Preset endpoints
├── data/                           # Local JSON persistence for presets
│   ├── personas.json
│   ├── recipes.json
│   └── palettes.json
├── static/
│   ├── index.html                  # Studio Web GUI (Tailwind CSS, Vanilla JS)
│   ├── login.html                  # Google Workspace Auth Login Page
│   └── error_fallback.png          # Branded diagnostic offline error asset
├── scripts/
│   ├── cli.py                      # Interactive terminal testing CLI
│   ├── deploy_cloud_run.sh         # 1-click Cloud Run deployment shell script
│   └── deploy_gcp.py               # Vertex AI Reasoning Engine deployer
├── Dockerfile                      # Production container image
├── requirements.txt                # Pinned Python package dependencies
└── README.md                       # Master Documentation
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites & Installation
Ensure you have Python 3.10+ installed.

```bash
# Clone repository and enter directory
git clone https://github.com/oscarmooregcp/GCP-Cloud-GTM-South-media-agent.git
cd GCP-Cloud-GTM-South-media-agent

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file or export credentials:

```bash
# Google Cloud Configuration
export GCP_PROJECT_ID="your-gcp-project-id"
export GCP_REGION="us-central1"
export GCS_STAGING_BUCKET="gs://your-media-staging-bucket"
export GEMINI_API_KEY="your-gemini-api-key"
```

### 3. Launch Media Studio Web App
Start the FastAPI server:

```bash
uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload
```

Open **`http://localhost:8000/`** in your browser to access the **Google Cloud Media Studio**.

---

## ☁️ Deploying to Google Cloud Run

To build and deploy to Google Cloud Run:

```bash
# Set your project ID
export GCP_PROJECT_ID="your-gcp-project-id"
export SERVICE_NAME="cloud-media-studio"

# Execute deploy script
./scripts/deploy_cloud_run.sh
```

---

## 📄 License & Compliance
Apache 2.0 / Google Cloud GTM Solutions. Designed for universal enterprise multi-channel campaign acceleration.
