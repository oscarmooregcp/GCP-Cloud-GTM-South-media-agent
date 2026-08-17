# Changelog: SelectQuote Term Life Media-Generating Agent

All notable changes, architectural milestones, bug fixes, and feature additions are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [Unreleased]

### Planned
- Interactive bounding box selection for localized inpainting in the Web GUI.
- Direct BigQuery logging for generation seeds, QC scores, and user remediation telemetry.
- Multi-product profile extension (Final Expense, Auto & Home Insurance).

## [v0.8.0] - 2026-08-17 14:35 EDT

### Added
- **Active Section Presets & Configuration Summary Bar**:
  - Placed an interactive, real-time preset chips summary bar directly above the generation progress bar in the Studio workspace.
  - Dynamically detects and displays active preset selections across all 5 sections (*1. Audience Demographics*, *2. Photographic Style*, *3. Aspect Ratio*, *4. Brand Guidelines*, *5. Campaign Metadata*).
  - Automatically flags parameters as amber **"Custom"** whenever they deviate from active presets or studio defaults.
  - Interactive 1-click navigation: clicking any section chip auto-expands and scrolls directly to that control section with a gentle visual highlight ring.
- **Brand Guidelines & Color Palette Presets Engine (Section 4)**:
  - Added named brand guideline and palette preset saving, updating, setting default, and deleting.
  - Server-side JSON persistence in [`agent/palettes.py`](agent/palettes.py) and [`data/palettes.json`](data/palettes.json).
  - Pre-loaded 5 curated SelectQuote brand presets (*SelectQuote Core Brand (Primary)*, *SelectQuote Autumn Life (Seasonal)*, *SelectQuote Spring & Summer Refresh*, *SelectQuote Senior & Medicare Calm*, *SelectQuote Minimalist Editorial*).
  - Dedicated full-width Section 4 toolbar with static dropdown selector, `Save New`, `Update`, `Set Default`, `Reset to Default`, `Upload Guide`, and `Delete` action controls.
  - **Upload Brand Guidelines Parser**: Built-in document upload modal supporting PDF, Markdown, Text, and JSON brand guides with real-time HEX extraction, tone compliance rules parsing, live swatch preview, and 1-click apply-and-save.
  - Added backend REST endpoints: `GET /api/palettes`, `POST /api/palettes`, `POST /api/palettes/set-default`, `DELETE /api/palettes/{palette_id}`, and `POST /api/palettes/parse-guidelines` in [`api/app.py`](api/app.py).
- **Audience & Demographic Persona Preset Engine (Section 1)**:
  - Added named persona saving, updating, and deleting with custom user names, descriptions, demographics, and complex scene prompts.
  - Server-side JSON persistence in [`agent/personas.py`](agent/personas.py) and [`data/personas.json`](data/personas.json).
  - Pre-loaded curated SelectQuote starter personas (*Strategic Stabilizer*, *Protective Provider*, *Savvy Skeptic*, *Cautious Consolidator*).
  - Dedicated Persona Toolbar in Section 1 with full-width static dropdown selector, `Save New`, `Update`, `Set Default`, `Reset to Default`, and `Delete` action controls.
  - Dynamic `Set as Default` and `Reset to Default` capability for demographic configurations.
  - Modal dialog for custom persona creation with live parameter preview and status toast notifications.
  - Added backend REST endpoints: `GET /api/personas`, `POST /api/personas`, `POST /api/personas/set-default`, and `DELETE /api/personas/{persona_id}` in [`api/app.py`](api/app.py).
- **Photographic Style Recipe Management Engine (Section 2)**:
  - Added named recipe saving and updating with custom user naming and optional descriptions.
  - Server-side JSON persistence (`agent/recipes.py` & [`data/recipes.json`](data/recipes.json)) ensuring shared, persistent presets across studio sessions.
  - Pre-loaded 5 curated SelectQuote starter recipes (*SelectQuote Standard Warm Candid*, *Cinematic Golden Hour Portrait*, *Bright & Airy Commercial*, *Authentic Documentary Monochrome*, *Dramatic Rembrandt Editorial*).
  - Clean, professional SVG toolbar in Section 2 with dropdown selector, `Save New`, `Update`, `Set Default`, `Reset to Default`, and `Delete` action controls.
  - Dynamic `Set as Default` capability allowing marketing teams to designate any recipe as the active studio standard.
  - 1-click `Reset to Default` button to restore all Section 2 camera, lighting, and color parameters to the active default recipe.
  - Automatic default recipe application on studio startup.
  - Modal dialog for custom recipe creation with live parameter preview and floating status toast notifications.
  - Added backend REST endpoints: `GET /api/recipes`, `POST /api/recipes`, `POST /api/recipes/set-default`, and `DELETE /api/recipes/{recipe_id}` in [`api/app.py`](api/app.py).

### Changed
- **Dropdown Readability & Layout Refinement**:
  - Re-architected Section 1 (Persona), Section 2 (Recipe), and Section 4 (Brand Palette) dropdowns onto their own dedicated full-width rows with generous height and padding (`py-2.5 px-3`) to prevent text clipping and ensure full legibility across all screen sizes.
  - Placed action button controls onto clean, dedicated secondary toolbar rows beneath each selector dropdown.

---

## [v0.7.0] - 2026-08-13 10:35 EDT

### Added
- **Photographic Style & Camera Engine (New Section 2)**:
  - 5-section collapsible studio workbench with camera systems (Nikon Z6 II, Sony A7R V, Canon EOS R5, Hasselblad, Leica, Fujifilm + custom).
  - Common focal length lenses (24mm, 35mm, 50mm, 85mm, 105mm, 135mm + custom).
  - Interactive Aperture & Depth-of-Field slider (`f/1.2` to `f/16`).
  - Lighting environment selector (Golden Hour, Soft Diffused, Rembrandt Chiaroscuro, Bright & Airy, Cozy Ambient, Studio Flash).
  - Lighting hardness / diffusion lever (`0%` to `100%`).
  - Color rendition options (Vibrant Brand Color, Black & White Fine Art HDR Monochrome, Kodak Portra 400, Teal/Amber Cinematic).
  - Popular photographer visual style signatures (Annie Leibovitz, Peter Lindbergh, Brandon Woelfel, Steve McCurry).
  - Researched visual controls: Shot Framing Angles & Film Grain textures.
- **Audience & Persona Custom Mode (Section 1)**:
  - Added `Clear` button and `✨ Blank Canvas (Custom)` mode to wipe presets and write bespoke demographic/activity prompts.
  - Added `📷 Match Ref Photo` preset option and auto-sync when uploading reference photos.
  - Added `↺ Reset Stabilizer` button.
- **Multimodal Visual Conditioning & Universal MIME Support**:
  - Encoded reference image as raw image `Part` passed directly in `contents` to Gemini image models for visual conditioning.
  - Added magic-byte and data URI MIME detection for PNG, JPEG, WebP, and GIF formats.
  - Added HTTP `Cache-Control: no-cache, no-store, must-revalidate` headers to prevent stale browser caching.

---

## [v0.6.1] - 2026-08-12 18:14 EDT

### Security
- **HTTP Security Headers Middleware**: Added `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `X-XSS-Protection: 1; mode=block`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Strict-Transport-Security` (HSTS) in [`api/app.py`](api/app.py).
- **Session Cookie Hardening**: Dynamically applies `secure=True`, `httponly=True`, and `samesite="lax"` to session cookies when served over HTTPS or Cloud Run reverse proxies.
- **SSO Domain & Email Validation**: Enforced regex format checking (`EMAIL_REGEX`) and domain whitelist verification in corporate SSO login handlers.
- **Path Traversal Protection (CWE-22 / CWE-23)**: Sanitized bucket names and campaign directory prefixes in [`agent/tools/export.py`](agent/tools/export.py) to prevent directory traversal and injection.

### Performance & Efficiency
- **Concurrent Multimodal Image Generation**: Integrated `concurrent.futures.ThreadPoolExecutor(max_workers=4)` in [`agent/tools/generation.py`](agent/tools/generation.py) to generate all campaign variants in parallel, cutting generation latency by ~65%.
- **Parallel Vision QC Inspections**: Refactored frontend QC inspections using `Promise.all(...)` in [`static/index.html`](static/index.html) to evaluate variants simultaneously.
- **DOM & Memory Optimization**: Refactored `openLightbox(idx)` to reference memory indexes rather than embedding multi-megabyte base64 strings in inline HTML `onclick` attributes.

### Fixed
- **Resilient Model JSON Parsing**: Added `safe_extract_json` helper in [`agent/tools/prompt_expansion.py`](agent/tools/prompt_expansion.py) and [`agent/tools/vision_qc.py`](agent/tools/vision_qc.py) to handle markdown code-fenced outputs without JSON parser errors.

---

## [v0.6.0] - 2026-08-12 17:42 EDT

### Added
- **Dynamic AI Model Selector Suite (Nano Banana & Gemini 3.6 Flash)**:
  - Added horizontal top-banner model selector dropdowns directly integrated into the studio header:
    - **Reasoning & Vision QC Model**: `gemini-3.6-flash` (Default), `gemini-3.5-flash`, `gemini-3.1-pro-preview`, `gemini-3.1-flash-lite`, `gemini-flash-latest`, `gemini-pro-latest`. Synchronously pairs reasoning and 4-pillar quality control into a single unified selection.
    - **Image Generation Engine**: `gemini-3.1-flash-image` (Nano Banana 2 - Default), `gemini-3-pro-image` (Nano Banana Pro), `gemini-3.1-flash-lite-image` (Nano Banana 2 Lite), `gemini-2.5-flash-image` (Nano Banana), `imagen-3.0-generate-002` (Google Imagen 3), `imagen-3.0-fast-generate-001` (Google Imagen 3 Fast).
  - Added model alias resolution in [`agent/tools/generation.py`](agent/tools/generation.py) mapping `nano-banana-2`, `nano-banana-pro`, and `nano-banana` to respective Google GenAI multimodal image streams.
  - Added `POST /api/set-models` REST endpoint and model parameter overrides across prompt synthesis, generation, vision QC, and touchup remediation in [`api/app.py`](api/app.py) and [`agent/agent.py`](agent/agent.py).
  - Persisted user preferences across browser sessions using `localStorage`.

### Changed
- **Header & Navigation Bar Streamlining**:
  - Replaced the workflow ribbon with horizontal model selectors.
  - Positioned a compact, single-line authenticated user toggle directly underneath the model selectors with an expandable popover card displaying account details and SSO status.
  - Removed obsolete configuration buttons and redundant workbench accordion sections.

### Added
- **Google Sign-In & Enterprise SSO Authentication Portal**:
  - Created [`static/login.html`](static/login.html): Branded SelectQuote authentication portal featuring official Google Identity Services (GIS) One-Tap / popup Sign-In button and Google Cloud corporate SSO.
  - Added cryptographic HMAC-SHA256 session token management (`sq_session` HttpOnly cookie) with 7-day expiration.
  - Implemented `/login`, `/api/auth/google-login`, `/api/auth/corp-login`, `/api/auth/user-info`, and `/api/auth/logout` endpoints in [`api/app.py`](api/app.py).
  - Protected the main studio workbench (`/`) and all REST endpoints with automated redirect to `/login` for unauthenticated visitors.
  - Updated studio top navigation bar in [`static/index.html`](static/index.html) with active user avatar, email badge, and Sign Out button.

---

## [v0.5.1] - 2026-08-10 08:18 EDT

### Added
- **Google Cloud IAM & Authenticated Web Security Suite**:
  - Created [`scripts/launch_studio.sh`](scripts/launch_studio.sh): Automated launcher that verifies `gcloud auth`, establishes a secure proxy tunnel, and automatically opens the authenticated web application in the default browser.
  - Granted `roles/run.invoker` IAM permission to `user:admin@oscarmoore.altostrat.com` on Cloud Run service `selectquote-media-agent`.
  - Added [`doc/technical/gcp_auth_security_guide.md`](doc/technical/gcp_auth_security_guide.md) detailing IAM permissions for team members/groups, Identity-Aware Proxy (IAP), and identity token authorization.

---

## [v0.5.0] - 2026-08-09 20:35 EDT

### Added
- **Google Cloud Run Production Deployment Suite**:
  - Created [`Dockerfile`](Dockerfile) containerizing FastAPI, Google ADK Media Agent, and Web GUI listening on Cloud Run's dynamic `$PORT`.
  - Added [`.dockerignore`](.dockerignore) for clean, lightweight container builds.
  - Created 1-click deployment script [`scripts/deploy_cloud_run.sh`](scripts/deploy_cloud_run.sh) deploying to `olbm-demo` in `us-central1`.
  - Added [`doc/technical/cloud_run_deployment_guide.md`](doc/technical/cloud_run_deployment_guide.md) documenting environment variables, auto-scaling (0 to 10 instances), and custom domain mapping.
- **Google Corp MCP Configuration**:
  - Updated [`~/.gemini/config/mcp_config.json`](file:///Users/oscarmoore/.gemini/config/mcp_config.json) to wrap Node/npx tools with Google's official `gpkg` client to strictly adhere to Corp Airlock and `gcert` security policies.
