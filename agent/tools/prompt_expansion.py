import json
import base64
import logging
from google import genai
from google.genai import types
from agent.config import config
from agent.prompts import PROMPT_EXPANSION_TEMPLATE, SYSTEM_BRAND_INSTRUCTIONS, MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE

logger = logging.getLogger("prompt_expansion")

def get_genai_client():
    """Initializes Google GenAI client via API Key or Vertex AI ADC."""
    if config.api_key:
        return genai.Client(api_key=config.api_key)
    try:
        return genai.Client(vertexai=True, project=config.project_id, location=config.location)
    except Exception as e:
        logger.info(f"Vertex AI ADC not found ({e}).")
        return None

def get_image_mime_type(b64_string: str, raw_bytes: bytes) -> str:
    """Detects image MIME type from data URI or magic bytes."""
    if b64_string and "data:" in b64_string and ";base64," in b64_string:
        header = b64_string.split(";base64,")[0]
        if "image/png" in header:
            return "image/png"
        elif "image/webp" in header:
            return "image/webp"
        elif "image/gif" in header:
            return "image/gif"
        elif "image/jpeg" in header or "image/jpg" in header:
            return "image/jpeg"
    if raw_bytes:
        if raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image/png"
        elif raw_bytes.startswith(b"\xff\xd8"):
            return "image/jpeg"
        elif raw_bytes.startswith(b"RIFF") and b"WEBP" in raw_bytes[:12]:
            return "image/webp"
        elif raw_bytes.startswith(b"GIF87a") or raw_bytes.startswith(b"GIF89a"):
            return "image/gif"
    return "image/jpeg"

def analyze_reference_image(client, image_b64: str, model_name: str = None) -> str:
    """Analyzes user-provided reference image to extract scene, lighting, subject, and wardrobe cues."""
    if not client or not image_b64:
        return "No reference image provided. Adhere to SelectQuote Brand Playbook style."
    try:
        clean_b64 = image_b64.split(",")[-1]
        raw_bytes = base64.b64decode(clean_b64)
        mime_type = get_image_mime_type(image_b64, raw_bytes)
        image_part = types.Part.from_bytes(
            data=raw_bytes,
            mime_type=mime_type
        )
        target_model = model_name or config.gemini_model
        response = client.models.generate_content(
            model=target_model,
            contents=[
                image_part,
                (
                    "You are a master commercial photo director for SelectQuote. "
                    "Carefully analyze this reference image and describe all key visual elements to replicate: "
                    "1. Subject likeness: demographic age, ethnicity, facial features, authentic emotional expressions, hair, and wardrobe/clothing. "
                    "2. Setting & Environment: indoor/outdoor location details, background scene, depth, props. "
                    "3. Lighting & Palette: light source direction, softness/hardness, color temperature, skin tones, and dominant color harmony. "
                    "4. Camera Shot Framing: angle, lens focal length feel, depth of field bokeh. "
                    "Output a concise, rich 3-sentence photographic directive for generation replication."
                )
            ]
        )
        analysis_text = response.text.strip()
        logger.info(f"Reference image analyzed ({mime_type}, {len(raw_bytes)} bytes): {analysis_text[:100]}...")
        return analysis_text
    except Exception as e:
        logger.warning(f"Reference image analysis failed ({e}).")
        return "Warm natural lighting, candid lifestyle composition with rich textures matching reference photo."

def safe_extract_json(text: str) -> dict:
    """Safely extracts and parses JSON even if wrapped in markdown codeblocks."""
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return json.loads(cleaned)

def expand_prompt_tool(
    demographic: str,
    activity: str,
    channels: list[str],
    hex_colors: list[str] = None,
    reference_image_b64: str = None,
    tags: dict = None,
    model: str = None,
    style_controls: dict = None
) -> dict:
    """Expands user form input into a structured 5-part Imagen prompt JSON with color codes, reference cues, and photographic style engine controls."""
    color_rendition = (style_controls or {}).get("color_rendition", "")
    is_bw = "black & white" in color_rendition.lower() or "monochrome" in color_rendition.lower() or color_rendition.lower() == "bw"

    if is_bw:
        hex_str = "None (Pure Black and White Fine Art Monochrome. Zero chromatic color or saturation.)"
        effective_hex_colors = []
    else:
        effective_hex_colors = hex_colors or ["#EF7000", "#00859A", "#FFC019"]
        hex_str = ", ".join(effective_hex_colors[:5])

    tags_str = ", ".join([f"{k}: {v}" for k, v in (tags or {}).items()]) if isinstance(tags, dict) else str(tags or "")
    target_model = model or config.gemini_model

    # Build comprehensive photographic style specifications
    style_parts = []
    if style_controls and isinstance(style_controls, dict):
        if style_controls.get("camera_model"):
            style_parts.append(f"Camera Body: {style_controls['camera_model']}")
        if style_controls.get("lens_focal_length"):
            style_parts.append(f"Lens Focal Length: {style_controls['lens_focal_length']}")
        if style_controls.get("aperture"):
            style_parts.append(f"Aperture / Depth of Field: {style_controls['aperture']}")
        if style_controls.get("lighting_style"):
            style_parts.append(f"Lighting Environment: {style_controls['lighting_style']}")
        if style_controls.get("lighting_hardness"):
            style_parts.append(f"Light Diffusion & Hardness: {style_controls['lighting_hardness']}")
        if style_controls.get("color_rendition"):
            style_parts.append(f"Color Rendition & Tone: {style_controls['color_rendition']}")
        if style_controls.get("photographer_style"):
            style_parts.append(f"Photographer Aesthetic Reference: {style_controls['photographer_style']}")
        if style_controls.get("framing_angle"):
            style_parts.append(f"Framing Angle: {style_controls['framing_angle']}")
        if style_controls.get("film_grain"):
            style_parts.append(f"Texture & Film Grain: {style_controls['film_grain']}")

    style_instructions = "; ".join(style_parts) if style_parts else "Nikon Z6 II full-frame camera, 50mm f/1.4 prime lens, shallow depth of field, warm golden-hour sunlight."
    
    client = get_genai_client()
    reference_info = analyze_reference_image(client, reference_image_b64, target_model) if reference_image_b64 else "SelectQuote Brand Playbook style with warm golden hour sunlight."

    if client:
        try:
            prompt = PROMPT_EXPANSION_TEMPLATE.format(
                demographic=demographic,
                activity=activity,
                channels=", ".join(channels),
                hex_colors=hex_str,
                reference_info=reference_info,
                tags=tags_str,
                style_instructions=style_instructions
            )
            response = client.models.generate_content(
                model=target_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_BRAND_INSTRUCTIONS,
                    response_mime_type="application/json",
                    temperature=0.4,
                )
            )
            data = safe_extract_json(response.text)
            data["hex_colors"] = effective_hex_colors[:5]
            data["tags"] = tags or {}
            data["style_controls"] = style_controls or {}
            data["model_used"] = target_model
            if is_bw and "negative_prompts" in data:
                data["negative_prompts"] += ", color, chromatic, saturated, sepia, warm tint"
            return data
        except Exception as e:
            logger.warning(f"Live Gemini API expansion call with {target_model} failed ({e}). Using local prompt engine.")

    # High-accuracy dynamic local prompt expansion adhering to Brand Playbook & Style Controls
    if is_bw:
        color_desc = "Pure fine-art black and white monochrome with deep shadows, bright specular highlights, and rich grayscale midtones. Zero color."
    else:
        color_desc = f"Dominant palette integrating reference HEX colors: {hex_str} (SelectQuote brand warmth, deep teals, and golden ambers)."

    tech_specs = f"Photographed on {style_controls.get('camera_model', 'Nikon Z6 II') if style_controls else 'Nikon Z6 II'}, {style_controls.get('lens_focal_length', '50mm') if style_controls else '50mm'} lens, {style_controls.get('aperture', 'f/1.4') if style_controls else 'f/1.4'} aperture with shallow depth of field and soft background bokeh."
    
    return {
        "subject_and_composition": f"A spontaneous, intimate candid portrait of {demographic}, {activity}. Dynamic smiling faces in sharp central focus, looking at each other, not looking at camera.",
        "lighting_and_atmosphere": f"{style_controls.get('lighting_style', 'Warm golden-hour sunlight') if style_controls else 'Warm golden-hour sunlight'} filtering through trees. Visceral, raw, and intimate mood. {color_desc}",
        "technical_details": tech_specs,
        "micro_textures_and_tweaks": f"{MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE} Distinct specular catchlights and light reflections in pupils.",
        "negative_prompts": "uncanny valley, over-smoothed skin, extra fingers, distorted hands, 6 fingers, floating limbs, dead eyes, staged studio lighting, fake smiles, plastic look, flat stock lighting" + (", color, chromatic, saturated, sepia" if is_bw else ""),
        "hex_colors": effective_hex_colors[:5],
        "tags": tags or {},
        "style_controls": style_controls or {}
    }
