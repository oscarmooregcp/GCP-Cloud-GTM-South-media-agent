import os
import uuid
import base64
import logging
import random
import concurrent.futures
from PIL import Image, ImageDraw, ImageFilter
from io import BytesIO
from google import genai
from google.genai import types
from agent.config import config
from agent.prompts import MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE
from agent.tools.prompt_expansion import get_genai_client, get_image_mime_type

logger = logging.getLogger("generation")

def hex_to_rgb(hex_str: str, default: tuple) -> tuple:
    """Converts a hex color code like #EF7000 to an RGB tuple."""
    try:
        hex_clean = hex_str.strip().lstrip("#")
        if len(hex_clean) == 6:
            return tuple(int(hex_clean[i:i+2], 16) for i in (0, 2, 4))
        elif len(hex_clean) == 3:
            return tuple(int(c*2, 16) for c in hex_clean)
    except Exception:
        pass
    return default

def render_branded_error_fallback(aspect_ratio: str, variant_idx: int, expanded_prompt: dict, api_error_msg: str = "") -> str:
    """
    Renders an unmistakable, branded SelectQuote error/fallback visual asset
    with the official corporate logo, diagonal hazard warning stripes, and clear diagnostic notice.
    """
    dims_map = {
        "1:1": (1080, 1080),
        "4:5": (1080, 1350),
        "16:9": (1200, 675),
        "9:16": (1080, 1920)
    }
    w, h = dims_map.get(aspect_ratio, (1080, 1080))
    hex_colors = expanded_prompt.get("hex_colors", ["#EF7000", "#00859A", "#FFC019", "#CF4001", "#00353E"])
    tags = expanded_prompt.get("tags", {})

    # 1. Dark brand teal background canvas
    base = Image.new("RGB", (w, h), (0, 53, 62))
    draw = ImageDraw.Draw(base)

    # 2. Diagonal warning stripes across top and bottom
    for i in range(-300, w + 300, 50):
        draw.line([(i, 0), (i + 150, 120)], fill=(207, 64, 1), width=10)
        draw.line([(i, h - 120), (i + 150, h)], fill=(207, 64, 1), width=10)

    # 3. Main center alert card
    card_inset_x = int(w * 0.08)
    card_top = int(h * 0.14)
    card_bottom = int(h * 0.86)
    draw.rounded_rectangle(
        [card_inset_x, card_top, w - card_inset_x, card_bottom],
        radius=28,
        fill=(15, 23, 42),
        outline=(239, 112, 0),
        width=4
    )

    # 4. Integrate official SelectQuote logo in a white card badge
    logo_path = os.path.join(os.path.dirname(__file__), "..", "..", "static", "SLQT_Logo.jpg")
    if os.path.exists(logo_path):
        try:
            logo = Image.open(logo_path)
            logo.thumbnail((int(w * 0.38), int(h * 0.12)))
            logo_w, logo_h = logo.size
            logo_badge_w = logo_w + 36
            logo_badge_h = logo_h + 20
            badge_x = (w - logo_badge_w) // 2
            badge_y = card_top + 40
            
            draw.rounded_rectangle(
                [badge_x, badge_y, badge_x + logo_badge_w, badge_y + logo_badge_h],
                radius=14,
                fill=(255, 255, 255)
            )
            base.paste(logo, (badge_x + 18, badge_y + 10))
        except Exception as err:
            logger.warning(f"Could not paste logo in error image: {err}")

    # 5. Warning symbol & Header text
    center_y = int(card_top + (card_bottom - card_top) * 0.44)
    draw.ellipse([w//2 - 36, center_y - 48, w//2 + 36, center_y + 24], fill=(239, 112, 0))
    draw.text((w//2 - 8, center_y - 36), "!", fill=(255, 255, 255))

    draw.text((w//2 - 240, center_y + 40), "SELECTQUOTE AI GENERATION NOTICE", fill=(255, 192, 25))
    draw.text((w//2 - 200, center_y + 70), "LIVE MODEL STREAM OFFLINE", fill=(255, 255, 255))

    # 6. Diagnostic detail box
    diag_box_top = center_y + 120
    diag_box_bottom = min(card_bottom - 30, diag_box_top + 130)
    draw.rounded_rectangle(
        [card_inset_x + 30, diag_box_top, w - card_inset_x - 30, diag_box_bottom],
        radius=14,
        fill=(30, 41, 59),
        outline=(51, 65, 85),
        width=2
    )

    tags_preview = " | ".join([f"{k}: {v}" for k, v in tags.items()]) if tags else "Term Life Insurance"
    draw.text((card_inset_x + 50, diag_box_top + 16), "DIAGNOSTIC STATUS:", fill=(239, 112, 0))
    draw.text((card_inset_x + 50, diag_box_top + 42), f"Variant {variant_idx+1} ({aspect_ratio}) • {tags_preview}", fill=(255, 255, 255))
    draw.text((card_inset_x + 50, diag_box_top + 68), "Check Gemini API Key, Model Quota, or Network Connection", fill=(148, 163, 184))

    # Save to buffer
    buffer = BytesIO()
    base.save(buffer, format="PNG", dpi=(72, 72))
    encoded_b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{encoded_b64}"

# Backward compatibility alias
render_photorealistic_scene = render_branded_error_fallback

def generate_media_tool(
    expanded_prompt: dict,
    aspect_ratio: str = "1:1",
    num_samples: int = 4,
    reference_image_b64: str = None,
    tags: dict = None,
    model: str = None
) -> list[dict]:
    """
    Invokes Google's Gemini Image Generation or Imagen 3 models
    (gemini-3.1-flash-image, imagen-3.0-generate-002, gemini-3-pro-image)
    to generate photorealistic marketing assets. If the live call fails, renders an obvious,
    branded SelectQuote error fallback asset with the corporate logo.
    """
    style_ctrls = expanded_prompt.get("style_controls", {}) or {}
    color_rendition = str(style_ctrls.get("color_rendition", "")).lower()
    is_bw = "black & white" in color_rendition or "monochrome" in color_rendition or color_rendition == "bw"

    # Build prominent lead style prefix
    style_prefix_parts = []
    if is_bw:
        style_prefix_parts.append("A fine-art black and white monochrome photograph (pure high-contrast grayscale with absolutely zero color)")
    elif "portra" in color_rendition:
        style_prefix_parts.append("A warm analog color photograph with Kodak Portra 400 film tones")
    elif "cinematic" in color_rendition:
        style_prefix_parts.append("A cinematic color photograph with teal and amber color grading")
    else:
        style_prefix_parts.append("A photorealistic, highly detailed, high-resolution lifestyle photograph")

    if style_ctrls.get("photographer_style"):
        style_prefix_parts.append(f"in the photographic visual style of {style_ctrls['photographer_style']}")
    if style_ctrls.get("camera_model"):
        style_prefix_parts.append(f"shot on {style_ctrls['camera_model']}")
    if style_ctrls.get("lens_focal_length"):
        style_prefix_parts.append(f"with {style_ctrls['lens_focal_length']} lens")
    if style_ctrls.get("aperture"):
        style_prefix_parts.append(f"at {style_ctrls['aperture']} aperture")
    if style_ctrls.get("lighting_style"):
        style_prefix_parts.append(f"under {style_ctrls['lighting_style']}")

    lead_style = ", ".join(style_prefix_parts) + ": "

    full_prompt = (
        f"{lead_style}"
        f"{expanded_prompt.get('subject_and_composition', '')}. "
        f"{expanded_prompt.get('lighting_and_atmosphere', '')}. "
        f"{expanded_prompt.get('technical_details', '')}. "
        f"{expanded_prompt.get('micro_textures_and_tweaks', '')}. "
        f"{MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE} "
        f"Aspect ratio {aspect_ratio}. Authentic photography, not an illustration, not a cartoon."
    )
    if is_bw:
        full_prompt += " Strictly pure black and white monochrome image. Absolutely zero chromatic color, no orange, no teal, no warm tint, only rich black, white, and silver-halide gray tones."

    attached_tags = tags or expanded_prompt.get('tags', {})
    result_images = []
    client = get_genai_client()

    MODEL_ALIASES = {
        "nano-banana-2": "gemini-3.1-flash-image",
        "nano-banana-pro": "gemini-3-pro-image",
        "nano-banana-2-lite": "gemini-3.1-flash-lite-image",
        "nano-banana-lite": "gemini-3.1-flash-lite-image",
        "nano-banana": "gemini-2.5-flash-image",
        "imagen-3": "imagen-3.0-generate-002",
        "imagen-3-fast": "imagen-3.0-fast-generate-001"
    }

    raw_model = (model or config.imagen_model or "gemini-3.1-flash-image").strip()
    primary_model = MODEL_ALIASES.get(raw_model.lower(), raw_model)
    fallback_models = ["gemini-3.1-flash-image", "gemini-3-pro-image", "gemini-3.1-flash-lite-image", "gemini-2.5-flash-image", "imagen-3.0-generate-002"]
    image_models = [primary_model] + [m for m in fallback_models if m != primary_model]

    ref_image_part = None
    if reference_image_b64:
        try:
            clean_b64 = reference_image_b64.split(",")[-1]
            ref_bytes = base64.b64decode(clean_b64)
            mime_type = get_image_mime_type(reference_image_b64, ref_bytes)
            ref_image_part = types.Part.from_bytes(data=ref_bytes, mime_type=mime_type)
            logger.info(f"Reference image decoded successfully ({mime_type}, {len(ref_bytes)} bytes) for multimodal generation.")
        except Exception as e:
            logger.warning(f"Could not prepare reference image part for generation: {e}")

    def generate_single_sample(idx: int) -> dict:
        image_id = str(uuid.uuid4())[:8]
        sample_prompt = f"{full_prompt} Candid variation angle #{idx+1}."
        
        if client:
            for model_name in image_models:
                try:
                    logger.info(f"Generating live image variant {idx+1} with {model_name}...")
                    
                    if model_name.startswith("imagen-"):
                        imagen_ar = aspect_ratio
                        if aspect_ratio == "4:5":
                            imagen_ar = "3:4"
                        
                        imagen_prompt = sample_prompt
                        if reference_image_b64:
                            imagen_prompt = f"Matching visual likeness, character attributes, and setting from reference image: {sample_prompt}"

                        img_response = client.models.generate_images(
                            model=model_name,
                            prompt=imagen_prompt,
                            config=types.GenerateImagesConfig(
                                number_of_images=1,
                                aspect_ratio=imagen_ar,
                                output_mime_type="image/png",
                                person_generation="ALLOW_ADULT"
                            )
                        )
                        if img_response and hasattr(img_response, "generated_images") and img_response.generated_images:
                            raw_bytes = img_response.generated_images[0].image.image_bytes
                            encoded_b64 = base64.b64encode(raw_bytes).decode("utf-8")
                            return {
                                "id": image_id,
                                "variant_num": idx + 1,
                                "aspect_ratio": aspect_ratio,
                                "b64_data": f"data:image/png;base64,{encoded_b64}",
                                "prompt_used": sample_prompt,
                                "tags": attached_tags,
                                "hex_colors": expanded_prompt.get("hex_colors", []),
                                "source": f"live_{model_name}"
                            }
                    else:
                        # Gemini multimodal image generation
                        if ref_image_part:
                            gen_prompt = (
                                f"PRIMARY DIRECTIVE: Use the provided input reference image as the primary character likeness, wardrobe, "
                                f"and visual aesthetic foundation. Replicate the subjects' appearance, facial features, and setting mood shown in the reference image while generating this photorealistic marketing variation: {sample_prompt}"
                            )
                            contents = [ref_image_part, gen_prompt]
                        else:
                            contents = sample_prompt

                        response = client.models.generate_content(
                            model=model_name,
                            contents=contents
                        )

                        if response and response.candidates:
                            for part in response.candidates[0].content.parts:
                                if hasattr(part, "inline_data") and part.inline_data and part.inline_data.data:
                                    mime = part.inline_data.mime_type or "image/png"
                                    raw_bytes = part.inline_data.data
                                    encoded_b64 = base64.b64encode(raw_bytes).decode("utf-8") if isinstance(raw_bytes, bytes) else str(raw_bytes)
                                    return {
                                        "id": image_id,
                                        "variant_num": idx + 1,
                                        "aspect_ratio": aspect_ratio,
                                        "b64_data": f"data:{mime};base64,{encoded_b64}",
                                        "prompt_used": sample_prompt,
                                        "tags": attached_tags,
                                        "hex_colors": expanded_prompt.get("hex_colors", []),
                                        "source": f"live_{model_name}"
                                    }
                except Exception as e:
                    logger.warning(f"Live call with {model_name} for variant {idx+1} failed: {e}")

        # Branded error fallback
        b64_data = render_branded_error_fallback(aspect_ratio, idx, expanded_prompt, "Live model stream offline" if client else "No API key configured")
        return {
            "id": image_id,
            "variant_num": idx + 1,
            "aspect_ratio": aspect_ratio,
            "b64_data": b64_data,
            "prompt_used": sample_prompt if client else full_prompt,
            "tags": attached_tags,
            "hex_colors": expanded_prompt.get("hex_colors", []),
            "source": "selectquote_error_fallback"
        }

    # Execute all variant generations concurrently for maximum performance
    max_workers = min(max(1, num_samples), 4)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(generate_single_sample, idx) for idx in range(num_samples)]
        for f in futures:
            result_images.append(f.result())

    result_images.sort(key=lambda x: x["variant_num"])
    return result_images
