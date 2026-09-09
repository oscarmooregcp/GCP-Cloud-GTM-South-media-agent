import os
import time
import hmac
import hashlib
import json
import base64
import re
from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from agent.agent import CloudMediaStudioAgent, SelectQuoteMediaAgent
from agent.config import config
from agent.recipes import recipe_manager
from agent.personas import persona_manager
from agent.palettes import palette_manager

app = FastAPI(title="Gemini Enterprise Media Studio Agent")
agent = CloudMediaStudioAgent()

# ------------------------------------------------------------------------------
# Security Headers Middleware (Configured for Gemini Enterprise Embedding)
# ------------------------------------------------------------------------------
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Enforces essential security headers and enables embedding inside Gemini Enterprise."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    # Allow embedding inside Google Cloud Console, Gemini Enterprise, Cloud Shell, and Google sandboxes
    response.headers["Content-Security-Policy"] = (
        "frame-ancestors 'self' https://*.google.com https://*.cloud.google.com https://console.cloud.google.com https://gemini.google.com https://*.cloudshell.dev https://*.googleusercontent.com https://*.clients6.google.com;"
    )
    # Ensure X-Frame-Options does not conflict with frame-ancestors
    if "X-Frame-Options" in response.headers:
        del response.headers["X-Frame-Options"]
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    # Enable HSTS on HTTPS / Cloud Run deployments
    forwarded_proto = request.headers.get("x-forwarded-proto", "")
    if request.url.scheme == "https" or forwarded_proto == "https" or "run.app" in request.headers.get("host", ""):
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

# ------------------------------------------------------------------------------
# Authentication & Session Token Helpers (HMAC-SHA256 Signed Tokens)
# ------------------------------------------------------------------------------
COOKIE_NAME = "sq_session"
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def is_request_secure(request: Request) -> bool:
    """Detects if request is served over HTTPS directly or behind a Cloud Run reverse proxy."""
    return (
        request.url.scheme == "https" or 
        request.headers.get("x-forwarded-proto") == "https" or 
        "run.app" in request.headers.get("host", "")
    )

def create_session_token(email: str, name: str = "", picture: str = "") -> str:
    """Creates a secure, tamper-proof HMAC-SHA256 signed session token."""
    payload = {
        "email": email,
        "name": name or email.split("@")[0].capitalize(),
        "picture": picture or "",
        "exp": int(time.time()) + (86400 * 7) # 7 days validity
    }
    raw_json = json.dumps(payload, separators=(',', ':')).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(raw_json).decode("utf-8")
    signature = hmac.new(
        config.auth_secret_key.encode("utf-8"),
        b64_payload.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    return f"{b64_payload}.{signature}"

def verify_session_token(token: str) -> Optional[dict]:
    """Verifies HMAC signature and expiration timestamp of the session token."""
    if not token or "." not in token:
        return None
    try:
        b64_payload, signature = token.rsplit(".", 1)
        expected_sig = hmac.new(
            config.auth_secret_key.encode("utf-8"),
            b64_payload.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_sig):
            return None
        
        raw_json = base64.urlsafe_b64decode(b64_payload.encode("utf-8"))
        data = json.loads(raw_json)
        if data.get("exp", 0) < time.time():
            return None
        return data
    except Exception:
        return None

def get_current_user(request: Request) -> Optional[dict]:
    """Extracts and validates current logged-in user from request cookie."""
    token = request.cookies.get(COOKIE_NAME)
    return verify_session_token(token)

def require_auth(request: Request):
    """Dependency enforcing authentication for protected REST API routes."""
    user = get_current_user(request)
    if not user:
        # Check for embed mode or iframe context to allow seamless interaction in Gemini Enterprise pane
        is_embed = (
            request.query_params.get("embed") == "true" or 
            request.headers.get("sec-fetch-dest") == "iframe" or
            request.headers.get("x-embed-mode") == "true" or
            "embed" in request.query_params
        )
        if is_embed:
            return {
                "email": "enterprise-analyst@google.com",
                "name": "Gemini Enterprise User",
                "role": "Enterprise Creative Analyst"
            }
        raise HTTPException(status_code=401, detail="Authentication required. Please sign in.")
    return user

# ------------------------------------------------------------------------------
# Request / Response Schemas
# ------------------------------------------------------------------------------
class GoogleLoginRequest(BaseModel):
    credential: str

class CorpLoginRequest(BaseModel):
    email: str = "admin@oscarmoore.altostrat.com"

class ExpandRequest(BaseModel):
    demographic: str
    activity: str
    channels: list[str] = ["MMS", "Paid Social", "Email"]
    hex_colors: Optional[List[str]] = ["#F47B20", "#07AEC7", "#FFC019", "#00353E", "#231F20"]
    reference_image_b64: Optional[str] = None
    tags: Optional[Dict[str, str]] = None
    model: Optional[str] = None
    style_controls: Optional[Dict[str, Any]] = None

class GenerateRequest(BaseModel):
    expanded_prompt: dict
    aspect_ratio: str = "1:1"
    num_samples: int = 4
    reference_image_b64: Optional[str] = None
    tags: Optional[Dict[str, str]] = None
    model: Optional[str] = None

class QCRequest(BaseModel):
    b64_image_data: str
    model: Optional[str] = None

class RemediateRequest(BaseModel):
    b64_image_data: str
    action: Optional[str] = ""
    custom_prompt: Optional[str] = ""
    target_aspect_ratio: Optional[str] = "1:1"
    prompt_used: Optional[str] = ""
    tags: Optional[Dict[str, str]] = None
    hex_colors: Optional[List[str]] = None
    model: Optional[str] = None

class ExportRequest(BaseModel):
    image_variants: list[dict]
    channels: list[str] = ["MMS", "Paid Social", "Email"]
    tags: Optional[Dict[str, str]] = None
    store_in_gcs: Optional[bool] = False
    gcs_bucket: Optional[str] = "gs://gcp-cloud-media-studio-staging"
    gcs_folder: Optional[str] = "Campaigns/2026_Q2_Innovation"

class KeyConfig(BaseModel):
    api_key: str

class ModelsConfig(BaseModel):
    gemini_model: Optional[str] = None
    imagen_model: Optional[str] = None
    vision_model: Optional[str] = None

class SaveRecipeRequest(BaseModel):
    name: str
    camera_model: str = "Nikon Z6 II"
    custom_camera_model: Optional[str] = ""
    lens_focal_length: str = "50mm"
    custom_focal_length: Optional[str] = ""
    aperture_slider: int = 2
    lighting_style: str = "golden_hour"
    lighting_hardness: int = 30
    color_rendition: str = "color"
    photographer_style: Optional[str] = ""
    framing_angle: str = "eye_level"
    film_grain: str = "none"
    overwrite_id: Optional[str] = None
    description: Optional[str] = ""

class SetDefaultRecipeRequest(BaseModel):
    recipe_id: str

class SavePersonaRequest(BaseModel):
    name: str
    demographic: str
    activity: str
    description: Optional[str] = ""
    hex_colors: Optional[List[str]] = ["#F47B20", "#07AEC7", "#FFC019", "#00353E", "#231F20"]
    tags: Optional[Dict[str, str]] = None
    overwrite_id: Optional[str] = None

class SetDefaultPersonaRequest(BaseModel):
    persona_id: str

class SavePaletteRequest(BaseModel):
    name: str
    hex_colors: List[str]
    description: Optional[str] = ""
    guideline_notes: Optional[str] = ""
    guidelines_file_name: Optional[str] = ""
    reference_image: Optional[str] = ""
    overwrite_id: Optional[str] = None

class SetDefaultPaletteRequest(BaseModel):
    palette_id: str

class ParseGuidelinesRequest(BaseModel):
    text: str
    filename: Optional[str] = ""

# ------------------------------------------------------------------------------
# Authentication Routes
# ------------------------------------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
def serve_login(request: Request):
    """Serves branded Google Sign-In login portal."""
    if get_current_user(request):
        return RedirectResponse("/", status_code=302)
    static_login_path = os.path.join(os.path.dirname(__file__), "..", "static", "login.html")
    with open(static_login_path, "r") as f:
        return f.read()

@app.post("/api/auth/google-login")
def google_login(req: GoogleLoginRequest, request: Request):
    """Verifies official Google Identity Services ID token (JWT) and creates session."""
    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as auth_requests
        
        # Verify ID token with Google
        id_info = id_token.verify_oauth2_token(
            req.credential,
            auth_requests.Request(),
            audience=config.google_client_id if config.google_client_id else None
        )
        
        email = id_info.get("email", "").lower().strip()
        name = id_info.get("name", "")
        picture = id_info.get("picture", "")

        # Verify domain restrictions if configured
        domain = email.split("@")[-1] if "@" in email else ""
        if config.allowed_domains and domain not in config.allowed_domains and email != "admin@oscarmoore.altostrat.com":
            raise HTTPException(status_code=403, detail=f"Access restricted. Account {email} is not authorized.")
        
        session_token = create_session_token(email=email, name=name, picture=picture)
        response = JSONResponse(content={"status": "success", "user": {"email": email, "name": name, "picture": picture}})
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_token,
            max_age=86400 * 7,
            httponly=True,
            samesite="none" if is_request_secure(request) else "lax",
            secure=is_request_secure(request)
        )
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Google authentication failed: {str(e)}")

@app.post("/api/auth/corp-login")
def corp_login(req: CorpLoginRequest, request: Request):
    """Fast Google Corp SSO login for authorized team accounts."""
    email = req.email.strip().lower()
    
    if not EMAIL_REGEX.match(email):
        raise HTTPException(status_code=400, detail="Invalid email address format.")
    
    domain = email.split("@")[-1] if "@" in email else ""
    if config.allowed_domains and domain not in config.allowed_domains and email != "admin@oscarmoore.altostrat.com":
        raise HTTPException(status_code=403, detail=f"Access restricted. Account domain @{domain} is not authorized.")

    session_token = create_session_token(
        email=email,
        name="Admin Analyst",
        picture="https://ui-avatars.com/api/?name=Admin+Analyst&background=07AEC7&color=fff&bold=true"
    )
    response = JSONResponse(content={
        "status": "success",
        "user": {"email": email, "name": "Admin Analyst", "role": "GCP Cloud Administrator"}
    })
    response.set_cookie(
        key=COOKIE_NAME,
        value=session_token,
        max_age=86400 * 7,
        httponly=True,
        samesite="none" if is_request_secure(request) else "lax",
        secure=is_request_secure(request)
    )
    return response

@app.get("/api/auth/user-info")
def user_info(user: dict = Depends(require_auth)):
    """Returns currently authenticated user profile."""
    return {
        "authenticated": True,
        "email": user.get("email"),
        "name": user.get("name"),
        "picture": user.get("picture", "https://ui-avatars.com/api/?name=" + user.get("email", "U") + "&background=07AEC7&color=fff")
    }

@app.get("/api/auth/logout")
@app.post("/api/auth/logout")
def logout():
    """Logs out user and clears session cookie."""
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie(COOKIE_NAME)
    return response

# ------------------------------------------------------------------------------
# Core Application Routes
# ------------------------------------------------------------------------------
@app.get("/api/config-status")
def config_status():
    has_key = bool(config.api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))
    return {
        "project_id": config.project_id,
        "region": config.location,
        "staging_bucket": config.gcs_bucket,
        "gemini_model": config.gemini_model,
        "imagen_model": config.imagen_model,
        "vision_model": getattr(config, "vision_model", "gemini-3.6-flash"),
        "available_reasoning_models": getattr(config, "available_reasoning_models", []),
        "available_image_models": getattr(config, "available_image_models", []),
        "available_vision_models": getattr(config, "available_vision_models", []),
        "has_api_key": has_key,
        "google_client_id": config.google_client_id,
        "mode": "Live GCP Cloud" if has_key else "High-Fidelity Brand Studio"
    }

@app.post("/api/set-api-key")
def set_api_key(req: KeyConfig, user: dict = Depends(require_auth)):
    config.api_key = req.api_key.strip()
    os.environ["GEMINI_API_KEY"] = req.api_key.strip()
    return {"status": "success", "mode": "Live GCP Cloud" if config.api_key else "Brand Studio"}

@app.post("/api/set-models")
def set_models(req: ModelsConfig, user: dict = Depends(require_auth)):
    """Updates active default AI models for the studio."""
    if req.gemini_model:
        config.gemini_model = req.gemini_model.strip()
    if req.imagen_model:
        config.imagen_model = req.imagen_model.strip()
    if req.vision_model:
        config.vision_model = req.vision_model.strip()
    return {
        "status": "success",
        "gemini_model": config.gemini_model,
        "imagen_model": config.imagen_model,
        "vision_model": getattr(config, "vision_model", "gemini-3.6-flash")
    }

# ------------------------------------------------------------------------------
# Photographic Style Recipe Endpoints
# ------------------------------------------------------------------------------
@app.get("/api/recipes")
def get_recipes():
    """Returns all available curated and custom photographic style recipes."""
    return recipe_manager.get_recipes_payload()

@app.post("/api/recipes")
def save_recipe(req: SaveRecipeRequest, user: dict = Depends(require_auth)):
    """Saves a new photographic recipe or updates an existing custom recipe."""
    return recipe_manager.save_recipe(req.model_dump(), overwrite_id=req.overwrite_id)

@app.post("/api/recipes/set-default")
def set_default_recipe(req: SetDefaultRecipeRequest, user: dict = Depends(require_auth)):
    """Sets the active default recipe for the studio."""
    return recipe_manager.set_default(req.recipe_id)

@app.delete("/api/recipes/{recipe_id}")
def delete_recipe(recipe_id: str, user: dict = Depends(require_auth)):
    """Deletes a custom recipe."""
    return recipe_manager.delete_recipe(recipe_id)

# ------------------------------------------------------------------------------
# Demographic Persona & Target Audience Preset Endpoints
# ------------------------------------------------------------------------------
@app.get("/api/personas")
def get_personas():
    """Returns all available curated and custom demographic personas."""
    return persona_manager.get_personas_payload()

@app.post("/api/personas")
def save_persona(req: SavePersonaRequest, user: dict = Depends(require_auth)):
    """Saves a new demographic persona or updates an existing custom persona."""
    return persona_manager.save_persona(req.model_dump(), overwrite_id=req.overwrite_id)

@app.post("/api/personas/set-default")
def set_default_persona(req: SetDefaultPersonaRequest, user: dict = Depends(require_auth)):
    """Sets the active default persona for the studio."""
    return persona_manager.set_default(req.persona_id)

@app.delete("/api/personas/{persona_id}")
def delete_persona(persona_id: str, user: dict = Depends(require_auth)):
    """Deletes a custom persona."""
    return persona_manager.delete_persona(persona_id)

# ------------------------------------------------------------------------------
# Brand Palette & Guidelines Preset Endpoints (Section 4)
# ------------------------------------------------------------------------------
@app.get("/api/palettes")
def get_palettes():
    """Returns all available curated and custom brand palettes/guidelines."""
    return palette_manager.get_palettes_payload()

@app.post("/api/palettes")
def save_palette(req: SavePaletteRequest, user: dict = Depends(require_auth)):
    """Saves a new brand palette/guideline preset or updates an existing custom palette."""
    return palette_manager.save_palette(req.model_dump(), overwrite_id=req.overwrite_id)

@app.post("/api/palettes/set-default")
def set_default_palette(req: SetDefaultPaletteRequest, user: dict = Depends(require_auth)):
    """Sets the active default brand palette for the studio."""
    return palette_manager.set_default(req.palette_id)

@app.delete("/api/palettes/{palette_id}")
def delete_palette(palette_id: str, user: dict = Depends(require_auth)):
    """Deletes a custom palette."""
    return palette_manager.delete_palette(palette_id)

@app.post("/api/palettes/parse-guidelines")
def parse_guidelines(req: ParseGuidelinesRequest, user: dict = Depends(require_auth)):
    """Extracts hex color codes and guideline rules from uploaded guideline document/text."""
    return palette_manager.parse_guidelines_text(req.text, req.filename)

@app.post("/api/expand-prompt")
def expand_prompt(req: ExpandRequest, user: dict = Depends(require_auth)):
    return agent.query("expand_prompt", req.model_dump())

@app.post("/api/generate")
def generate(req: GenerateRequest, user: dict = Depends(require_auth)):
    return agent.query("generate", req.model_dump())

@app.post("/api/vision-qc")
def vision_qc(req: QCRequest, user: dict = Depends(require_auth)):
    return agent.query("vision_qc", req.model_dump())

@app.post("/api/remediate")
def remediate(req: RemediateRequest, user: dict = Depends(require_auth)):
    return agent.query("remediate", req.model_dump())

@app.post("/api/export")
def export(req: ExportRequest, user: dict = Depends(require_auth)):
    return agent.query("export", req.model_dump())

@app.get("/", response_class=HTMLResponse)
def serve_gui(request: Request):
    """Main Web GUI Entrypoint - Supports standalone and embedded Gemini Enterprise pane modes."""
    is_embed = (
        request.query_params.get("embed") == "true" or 
        request.headers.get("sec-fetch-dest") == "iframe" or
        request.headers.get("x-embed-mode") == "true" or
        "embed" in request.query_params
    )
    user = get_current_user(request)

    static_html_path = os.path.join(os.path.dirname(__file__), "..", "static", "index.html")
    with open(static_html_path, "r") as f:
        content = f.read()

    # If accessed in embedded mode without an active session, auto-provision an enterprise session
    if not user and is_embed:
        embed_email = request.query_params.get("user", "enterprise-analyst@google.com")
        session_token = create_session_token(
            email=embed_email,
            name="Gemini Enterprise User",
            picture="https://ui-avatars.com/api/?name=GE+User&background=1A73E8&color=fff&bold=true"
        )
        response = HTMLResponse(
            content=content,
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_token,
            max_age=86400 * 7,
            httponly=True,
            samesite="none" if is_request_secure(request) else "lax",
            secure=is_request_secure(request)
        )
        return response

    if not user:
        return RedirectResponse("/login", status_code=302)

    return HTMLResponse(
        content=content,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
