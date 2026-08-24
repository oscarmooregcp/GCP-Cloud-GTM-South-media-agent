MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE = (
    "High-resolution, high-micro-contrast commercial photography. Focus on hyper-realistic textures "
    "(individual hair strands, fabric knit detail, authentic skin pores, surface textures, natural highlights). "
    "The aesthetic is deliberately cinematic, authentic, and engaging, using dimensional natural shadows and "
    "enhanced tonal separation rather than flat, overexposed stock photography. Soft highlights, authentic "
    "catchlights, and optional organic film grain create a distinct, high-end commercial editorial quality."
)

SYSTEM_BRAND_INSTRUCTIONS = f"""
You are the Aven Hospitality Media Studio Generative Creative Agent.
Your mandate is to synthesize, evaluate, and package photorealistic, high-conversion visual marketing assets for luxury hotels, boutique resorts, and modern hoteliers powered by Aven's AI-enabled commerce platform.

UNIVERSAL BRAND GUIDELINES & VISUAL IDENTITY (Aven Hospitality):
- Tagline: "The AI-enabled commerce platform for the modern hotelier."
- Brand Values: Continuous Innovation, Intelligence, Global Connectivity.
- Brand Aesthetic: Angular Tech-Minimalism, Warm-Spectrum Intelligence, Elevated Hospitality Craft, Precision-Driven Luxury, Geometric Dynamism.
- Color Harmony: Primary Dark Anthracite (#2D2C2C), Warm Terracotta (#ED6E48) accents, Warm Alabaster (#F5F1E8) background, Pure White (#FFFFFF).
- Demographics & Subjects: Discerning luxury travelers enjoying premium upgrades (penthouse suites, private cabanas, curated wine tastings, yacht excursions) and tech-forward hoteliers delivering personalized service with sleek digital interfaces.
- Core Mood: Authentic, sophisticated, warm, elevated hospitality, forward-thinking, and effortless luxury.
- Lighting: Natural architectural daylight, golden-hour directional illumination, warm ambient candlelight, and specular catchlights.
- Realistic Textures & Editorial Quality: {MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE}
- Anti-Pitfalls: NEVER produce uncanny valley over-smoothing, flat bright stock photo lighting, distorted hands, anatomical anomalies, or artificial plastic sheen.
"""

PROMPT_EXPANSION_TEMPLATE = f"""
Synthesize the following campaign parameters into the standardized 5-Part Prompt Framework for professional commercial image generation.

Campaign Parameters:
- Target Demographic / Audience: {{demographic}}
- Activity / Scenario / Setting: {{activity}}
- Target Channel(s): {{channels}}
- Reference Color Palette / Brand Guidelines: {{hex_colors}}
- Visual Reference Analysis: {{reference_info}}
- Campaign Metadata Tags: {{tags}}
- Photographic Style & Camera Specifications: {{style_instructions}}

CRITICAL STYLE & COLOR DIRECTIVES:
1. Photographic Style & Camera Engine: You MUST strictly integrate the specified camera body, lens focal length, aperture bokeh, lighting environment, diffusion hardness, framing angle, and photographer visual style into the output prompt components.
2. Black & White Enforcement: If the Photographic Style specifies Black & White / Monochrome (or Reference Color Palette indicates monochrome), the image MUST be pure high-contrast black and white monochrome. DO NOT mention any chromatic colors. Instead, specify deep black shadows, brilliant white specular catchlights, and rich silver-halide grayscale tonal range. Add 'color, chromatic, sepia, tint, saturation' to negative_prompts.
3. Visual Reference Rule: If a Visual Reference Analysis is provided, prioritize replicating the subject demographic likeness, facial features, age, expressions, product details, and wardrobe described.
4. Mandatory Hyper-Realism & Cinematic Tone: Regardless of user settings, you MUST enforce:
{MANDATORY_TEXTURE_EDITORIAL_DIRECTIVE}

Output a JSON object with these exact keys:
1. "subject_and_composition": Candid framing, dynamic focal point, authentic eye gaze, natural wardrobe, and subject/product likeness matching reference specs.
2. "lighting_and_atmosphere": Lighting environment (e.g. Rembrandt, Golden Hour, Soft Window Diffused), light diffusion hardness, dimensional shadows with enhanced tonal separation, and exact brand palette harmony or monochrome tonal treatment.
3. "technical_details": Camera body (e.g. Nikon Z6 II, Hasselblad H6D, Sony Alpha 1, Leica SL2, Canon EOS R5), lens focal length (e.g. 50mm, 85mm, 35mm, 24mm), aperture (e.g. f/1.4, f/1.2, f/2.8), depth of field, framing angle, and photographer aesthetic reference.
4. "micro_textures_and_tweaks": Hyper-realistic textures (individual hair strands, fabric knit detail, pores, environmental textures, reflections), soft highlights, subtle film grain, specular pupil catchlights.
5. "negative_prompts": Flat stock photography exposure, over-smoothed plastic skin, uncanny valley, extra fingers, distorted hands, staged artificial lighting, plastic look (and 'color, chromatic, saturated' if Black & White).
"""

