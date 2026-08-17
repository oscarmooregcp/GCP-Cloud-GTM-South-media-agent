import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

@dataclass
class AgentConfig:
    project_id: str = os.getenv("GCP_PROJECT_ID", "olbm-demo")
    location: str = os.getenv("GCP_REGION", "us-central1")
    gcs_bucket: str = os.getenv("GCS_STAGING_BUCKET", "gs://gcp-cloud-media-studio-staging")
    gemini_model: str = os.getenv("GEMINI_REASONING_MODEL", "gemini-3.6-flash")
    imagen_model: str = os.getenv("IMAGEN_GENERATION_MODEL", "gemini-3.1-flash-image")
    vision_model: str = os.getenv("GEMINI_VISION_MODEL", "gemini-3.6-flash")
    api_key: str = os.getenv("GEMINI_API_KEY", os.getenv("GOOGLE_API_KEY", ""))
    
    # Model Catalog Definitions
    available_reasoning_models: list = field(default_factory=lambda: [
        {"id": "gemini-3.6-flash", "name": "Gemini 3.6 Flash (Default)", "badge": "Next-Gen Flash", "description": "Ultra-fast reasoning engine synthesized for 5-part prompt optimization"},
        {"id": "gemini-3.5-flash", "name": "Gemini 3.5 Flash", "badge": "Balanced", "description": "High-efficiency multimodal reasoning model"},
        {"id": "gemini-3.1-pro-preview", "name": "Gemini 3.1 Pro Preview", "badge": "Deep Reasoning", "description": "Complex reasoning with advanced instruction adherence"},
        {"id": "gemini-3.1-flash-lite", "name": "Gemini 3.1 Flash Lite", "badge": "Low Latency", "description": "Fast multimodal generation and synthesis"},
        {"id": "gemini-flash-latest", "name": "Gemini Flash Latest", "badge": "Latest Flash", "description": "Auto-updating latest Flash reasoning model"},
        {"id": "gemini-pro-latest", "name": "Gemini Pro Latest", "badge": "Latest Pro", "description": "Auto-updating latest Pro reasoning model"}
    ])

    available_image_models: list = field(default_factory=lambda: [
        {"id": "gemini-3.1-flash-image", "name": "Nano Banana 2 (Gemini 3.1 Flash Image - Default)", "badge": "Nano Banana 2", "description": "Google Nano Banana 2 multimodal live image generation stream"},
        {"id": "gemini-3-pro-image", "name": "Nano Banana Pro (Gemini 3 Pro Image)", "badge": "Nano Banana Pro", "description": "Google Nano Banana Pro high-fidelity professional photographic generation"},
        {"id": "gemini-3.1-flash-lite-image", "name": "Nano Banana 2 Lite (Gemini 3.1 Flash Lite)", "badge": "Nano Banana Lite", "description": "Ultra low-latency live multimodal image stream"},
        {"id": "gemini-2.5-flash-image", "name": "Nano Banana (Gemini 2.5 Flash Image)", "badge": "Nano Banana", "description": "Google Nano Banana multimodal image generation"},
        {"id": "imagen-3.0-generate-002", "name": "Google Imagen 3 (generate-002)", "badge": "Imagen 3 Ultra", "description": "Google's dedicated photorealistic diffusion image generator"},
        {"id": "imagen-3.0-fast-generate-001", "name": "Google Imagen 3 Fast", "badge": "Speed Optimized", "description": "Rapid generation for fast campaign variant drafting"}
    ])

    available_vision_models: list = field(default_factory=lambda: [
        {"id": "gemini-3.6-flash", "name": "Gemini 3.6 Flash (Default)", "badge": "4-Pillar QA", "description": "High-precision multimodal vision inspector for anatomy, skin & catchlights"},
        {"id": "gemini-3.5-flash", "name": "Gemini 3.5 Flash", "badge": "Fast QA", "description": "Rapid vision defect checking and subscore scoring"},
        {"id": "gemini-3.1-pro-preview", "name": "Gemini 3.1 Pro Preview", "badge": "Deep Audit", "description": "Exhaustive defect detection and photographic rubric evaluation"},
        {"id": "gemini-flash-latest", "name": "Gemini Flash Latest", "badge": "Latest Vision", "description": "Auto-updating latest Flash multimodal vision model"}
    ])

    # Google Auth & Web Security
    auth_secret_key: str = os.getenv("AUTH_SECRET_KEY", "gcp-cloud-media-studio-secret-key-2026")
    google_client_id: str = os.getenv("GOOGLE_CLIENT_ID", "")
    allowed_domains: list = field(default_factory=lambda: ["altostrat.com", "oscarmoore.altostrat.com", "google.com"])

config = AgentConfig()

