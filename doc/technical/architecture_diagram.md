# System Architecture & Component Diagram

This document provides the end-to-end architectural blueprint for the **SelectQuote Media Studio**, mapped to the **Google Agent Development Kit (ADK)** and **GCP Vertex AI Reasoning Engine**.

---

## 🏛️ High-Level Architectural Diagram

```mermaid
flowchart TD
    %% Styling and Theme
    classDef client fill:#E6F8FB,stroke:#07AEC7,stroke-width:2px,color:#00353E;
    classDef gateway fill:#FFF5EC,stroke:#F47B20,stroke-width:2px,color:#231F20;
    classDef core fill:#F0FBFC,stroke:#00859A,stroke-width:2px,color:#00353E;
    classDef tools fill:#FFFFFF,stroke:#CBD5E1,stroke-width:1.5px,color:#231F20;
    classDef gcp fill:#F8FAFC,stroke:#00353E,stroke-width:2px,color:#00353E;
    classDef storage fill:#FEF3C7,stroke:#FFC019,stroke-width:1.5px,color:#231F20;

    subgraph ClientLayer["🖥️ Presentation Layer (Analyst Workstation)"]
        UI["🎨 SelectQuote Media Studio Web GUI<br/><i>(HTML5 • Tailwind CSS • Montserrat/Poppins)</i>"]
        Controls["⚙️ 4-Stage Workbench & Live Shimmer Telemetry<br/>• Persona Presets & HEX Swatches<br/>• Click-to-Pop Fullsize Lightbox<br/>• Inline Custom Change Prompt Editor"]
        UI --- Controls
    end
    class UI,Controls client;

    subgraph GatewayLayer["🚪 API Gateway & Service Layer"]
        API["⚡ FastAPI Application Server (api/app.py)<br/>• /api/expand-prompt<br/>• /api/generate<br/>• /api/vision-qc<br/>• /api/remediate<br/>• /api/export"]
    end
    class API gateway;

    subgraph AgentLayer["🧠 Reasoning & Orchestration Layer (Google ADK)"]
        Agent["🤖 SelectQuoteMediaAgent (agent/agent.py)<br/><i>Vertex AI Reasoning Engine Compliant</i>"]
        Config["🔧 Agent Config & Brand Bindings (agent/config.py)<br/>• Project: olbm-demo (us-central1)<br/>• Gemini 3.6 Flash & Flash Image Bindings"]
        Agent --- Config
    end
    class Agent,Config core;

    subgraph ToolsLayer["🧰 5 Specialized ADK Tool Execution Suite"]
        T1["📝 Tool 1: prompt_expansion.py<br/>5-Part Brand Playbook Prompt Synthesizer"]
        T2["🖼️ Tool 2: generation.py<br/>Multi-Aspect Image Streamer (1:1, 4:5, 16:9, 9:16)"]
        T3["🔬 Tool 3: vision_qc.py<br/>4-Pillar Mathematical Realism Inspector (100 pts)"]
        T4["✏️ Tool 4: remediation.py<br/>Multimodal Inpainter & Custom Edit Engine"]
        T5["📦 Tool 5: export.py<br/>Multi-Channel Packager & &lt;200KB Email Compressor"]
    end
    class T1,T2,T3,T4,T5 tools;

    subgraph CloudLayer["☁️ Google Cloud Platform & AI Foundation Models"]
        GeminiFlash["⚡ Google Gemini 3.6 Flash<br/><i>Fast Prompt Expansion & Structured Reasoning</i>"]
        GeminiImage["🎨 Google Gemini Flash Image / Imagen 4<br/><i>High-Fidelity Photorealistic Image Synthesis</i>"]
        GeminiVision["👁️ Google Gemini Vision Multimodal Inspection<br/><i>Anatomical, Catchlight & Skin Realism QC</i>"]
        VertexRE["☁️ Vertex AI Reasoning Engine (GCP Agent Engine)<br/><i>Serverless Agent Runtime with IAM & VPC Controls</i>"]
    end
    class GeminiFlash,GeminiImage,GeminiVision,VertexRE gcp;

    subgraph OutputLayer["📦 Delivery & Export Channel Formats"]
        Zip["📁 ZIP Campaign Package<br/>• campaign_metadata.json<br/>• MMS (1:1 Square)<br/>• Paid Social (4:5 Vertical)<br/>• Email Hero (&lt;200KB Enforced)<br/>• Master Print (300 PPI)"]
    end
    class Zip storage;

    %% Data Flow Connections
    ClientLayer -->|"HTTP REST Requests / JSON"| GatewayLayer
    GatewayLayer -->|"Dispatch Queries"| AgentLayer
    AgentLayer -->|"Orchestrate Tools"| ToolsLayer

    T1 -->|"Prompt Context"| GeminiFlash
    T2 -->|"Generate Payload"| GeminiImage
    T3 -->|"Multimodal Bytes"| GeminiVision
    T4 -->|"Inpaint / Retouch Bytes"| GeminiImage
    T5 -->|"Assemble Package"| Zip

    ToolsLayer -->|"Aggregated Quality Deliverables"| GatewayLayer
    GatewayLayer -->|"Stream Live Feedback & Results"| ClientLayer
```

---

## 🧩 Architectural Component Matrix

| Layer | Component | Implementation File | Key Role & Technology |
| :--- | :--- | :--- | :--- |
| **Presentation** | Analyst Workstation | [`static/index.html`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/static/index.html) | Single-page workbench with 4-step workflow, click-to-pop lightbox, collapsible QC diagnostics, and custom change prompt bar. |
| **Gateway** | FastAPI Backend | [`api/app.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/api/app.py) | High-throughput asynchronous REST API routing queries to the ADK agent. |
| **Orchestration** | Media Agent | [`agent/agent.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/agent.py) | Vertex AI Reasoning Engine interface mapping queries across the 5 ADK tools. |
| **Tool 1** | Prompt Expansion | [`agent/tools/prompt_expansion.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/tools/prompt_expansion.py) | Translates campaign briefs into 50mm f/1.4 aperture specs, golden hour illumination, and negative prompt safeguards. |
| **Tool 2** | Media Generation | [`agent/tools/generation.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/tools/generation.py) | Generates multi-aspect ratio photography using `gemini-3.1-flash-image` with offline brand fallback. |
| **Tool 3** | Vision QC | [`agent/tools/vision_qc.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/tools/vision_qc.py) | Evaluates 4 pillars mathematically: Hand Anatomy (30), Catchlights (25), Skin Texture (25), Lighting (20). |
| **Tool 4** | Remediation | [`agent/tools/remediation.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/tools/remediation.py) | Targeted multimodal inpainting and arbitrary natural-language custom prompt revisions. |
| **Tool 5** | Multi-Channel Export | [`agent/tools/export.py`](file:///Users/oscarmoore/Documents/Agents/SelectQuote/media_agent/agent/tools/export.py) | Compresses email hero images under strict **200 KB** limit, formats print masters at 300 PPI, and exports `.zip` archives. |

---

## 🔒 Security & Enterprise Governance

* **IAM & Service Accounts**: Principle of least privilege with `vertex-express@olbm-demo.iam.gserviceaccount.com`.
* **VPC Service Controls**: Compliant with GCP enterprise perimeter protection.
* **Audit Trails**: Every generation includes an embedded `campaign_metadata.json` manifest recording model seeds, prompt parameters, timestamp down to the minute, and QC score breakdowns.
