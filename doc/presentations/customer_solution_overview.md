# SelectQuote Media Studio: Solution Overview for Enterprise Stakeholders

**SelectQuote Media Studio** is an autonomous AI visual creative agent designed specifically for insurance marketing teams. Hosted on **Google Cloud Platform (Vertex AI Reasoning Engine)** and built on the **Google Agent Development Kit (ADK)**, it transforms natural language campaign goals into brand-compliant, high-converting visual marketing assets.

---

## 🌟 Executive Summary

In direct-to-consumer insurance marketing, creative assets are the single largest driver of conversion performance. However, scaling visual marketing campaigns has historically suffered from:
1. **Prolonged Production Cycles**: Agencies and photo libraries require weeks of planning, licensing, and editing.
2. **Generic AI Artifacts**: Off-the-shelf generative models create uncanny faces, artificial plastic smoothing, and deformed hands that damage brand trust.
3. **Channel Formatting Headaches**: Ad platforms and email systems impose strict aspect ratios and file weight restrictions (e.g. Email hero images clipped when exceeding 200 KB).

**SelectQuote Media Studio** eliminates these friction points by uniting brand governance, generative AI synthesis, objective mathematical quality verification, and automated channel packaging into a unified internal tool.

---

## 🔑 Core Capabilities & Value Propositions

### 1. Brand Playbook Presets & Demographic Targeting
* **Built-in Personas**: Strategic Stabilizers (Age 45–55), Protective Providers (Age 35–45), and Savvy Skeptics (Age 35–50).
* **5-Part Prompt Synthesis**: Translates demographic and setting inputs into photographic camera specifications (50mm lens, f/1.4 aperture, warm golden-hour illumination).

### 2. Multi-Aspect Generation with Offline Fallback
* Generates native visual deliverables for **1:1 Square (MMS & Social)**, **4:5 Vertical (Paid Social)**, **16:9 Banner (Email & Web)**, and **9:16 Story (Mobile)**.
* Offline brand safeguard embeds a pre-rendered high-contrast error asset with the official SelectQuote logo (`static/error_fallback.png`) in the event of API disconnection.

### 3. Transparent 4-Pillar Mathematical Vision QC
Every asset is inspected against an objective 100-point rubric:
* 🖐️ **Hand Anatomy (30 pts)**: Ensures natural 5-finger count and realistic gestures.
* 👁️ **Specular Catchlights (25 pts)**: Confirms corneal light reflections for authentic gaze.
* 🔬 **Micro-Skin Texture (25 pts)**: Verifies natural pores, wrinkles, and authentic texture.
* ☀️ **Golden-Hour Warmth (20 pts)**: Measures color warmth and genuine candid emotion.

### 4. Interactive Remediation & Inpainting Suite
* **1-Click Quick Touchups**: Instant remediations for hands, eye catchlights, and warmth.
* **Custom Change Prompts**: Inline input allowing analysts to specify custom modifications (e.g. *"Change sweater to navy blue"*, *"Zoom in slightly on couple's smile"*).
* **Click-to-Pop Fullsize Lightbox**: Single-click image expansion for high-res inspection and effortless return to card view.

### 5. Multi-Channel Export Engine & Deliverability Guarantee
* Automated `.zip` campaign archive creation.
* **Strict Email Hero Cap**: Applies iterative adaptive compression to guarantee email deliverables are strictly **< 200 KB** to prevent email client clipping.
* **Embedded Manifest**: Injects `campaign_metadata.json` documenting prompt seeds, model versions, timestamps, and QC scores.

---

## 📊 Business Outcomes & ROI

| Metric | Traditional Workflow | SelectQuote Media Studio | Impact |
| :--- | :---: | :---: | :--- |
| **Creative Cycle Time** | 2–3 Weeks | **< 60 Seconds** | **95% Faster** |
| **Brand Compliance** | Manual Review | **Automated 4-Pillar QC** | **100% Consistent** |
| **Email Deliverability** | Frequent Clipping (>500KB) | **Guaranteed < 200KB Cap** | **Zero Delivery Loss** |
| **Asset Production Cost** | $1,500+ / campaign | **Cent-per-generation Cloud Cost** | **>70% Cost Reduction** |

---

## 🛠️ Technology Stack

* **AI & Orchestration**: Google Agent Development Kit (ADK), Gemini 3.6 Flash, Gemini Flash Image / Imagen.
* **Cloud Infrastructure**: GCP Vertex AI Reasoning Engine (`olbm-demo` in `us-central1`).
* **Backend API**: Python 3.11+, FastAPI, Uvicorn, Pillow (PIL), Google GenAI SDK.
* **Frontend GUI**: Tailwind CSS, Montserrat & Poppins Typography, Asynchronous JavaScript REST client.
