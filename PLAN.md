# SelectQuote Term Life Media-Generating Agent: Master Plan & Roadmap

**Status**: Active / Iteration 5  
**Framework**: Google Agent Development Kit (`google-adk`) + `google-genai` SDK  
**Target Engine**: GCP Agent Engine (Vertex AI Reasoning Engine)  
**Live GUI**: `http://localhost:8000/`  
**Timestamp Standard**: Minute Precision (`YYYY-MM-DD HH:MM EDT`)  
**Last Updated**: 2026-08-06 23:45 EDT  

---

## 🎯 1. Project Objective & Architecture

Build, test, and host an enterprise-grade AI media agent on **GCP's Agent Engine** that enables SelectQuote marketing teams to generate, review, adapt, tag, and export brand-compliant visual marketing assets for **Term Life Insurance** campaigns across MMS, Paid Social, Email, and Master Print.

```
+-----------------------------------------------------------------------------------+
|                                 USER INTERFACE                                    |
|   Official SelectQuote Corporate Logo + Top Action Button + Animated Progress Bar |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                        GEMINI 3.6 FLASH REASONING ENGINE                          |
|   Expands 5-Part Prompt Framework + Brand Rules + Custom Palette + Metadata Tags  |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                        GOOGLE AI IMAGE GENERATION ENGINE                          |
|   Live Stream (gemini-3.1-flash-image) -> Branded Error Fallback Shield on Fault  |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                        GEMINI 3.6 FLASH VISION QA EVALUATOR                       |
|   Inspects Hands, Eyes, Realism, Catchlights -> Generates QC Badges & Fix Buttons |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                         MULTI-CHANNEL EXPORT ENGINE                               |
|   Selective ZIP Export (MMS, Social, Email, Print) + Direct 1-Click Single PNGs   |
+------------------------------------------+----------------------------------------+
```

---

## 📋 2. Current Progress & Feature Checklist

### Core ADK Tools (agent/tools/)
- [x] **`expand_prompt_tool`**: Gemini 3.6 Flash synthesis of 5-part prompt JSON.
- [x] **`generate_media_tool`**: Live multimodal image generation (supports 1, 2, 3, or 4 variants) with automatic failover to the **SelectQuote Branded Error Fallback Asset**.
- [x] **`vision_qc_tool`**: Gemini 3.6 Flash multimodal vision inspection for hands, gaze, catchlights, and skin realism.
- [x] **`remediate_and_outpaint_tool`**: Inpainting defect fixes and outpainting aspect ratios (1:1, 4:5, 16:9, 9:16).
- [x] **`export_campaign_package_tool`**: Compresses assets, enforces **< 200 KB Email limit**, tags PNG/EXIF metadata, respects channel selection toggles, and embeds `campaign_metadata.json` manifest.

### Web GUI (static/index.html)
- [x] **Official Corporate Logo Integration**: Embedded SelectQuote logo in navigation header, footer, and watermark.
- [x] **Minute-Precision Changelog Tracking**: All entries timestamped down to the minute.
- [x] **Top Action Button Placement**: `Generate Campaign Variants` button positioned at the top of the form.
- [x] **Animated Shimmer Progress Bar**: Moving gradient wave with real-time percentage interpolation (every 120ms) and live dual-ring spinner.
- [x] **SelectQuote Error Fallback Canvas**: Saved at `static/error_fallback.png` with official logo, hazard warning stripes, and diagnostic status.
- [x] **1-Click Direct Single Image Download**: Dedicated download button on every preview card.
- [x] **Channel Selection Toggles**: Checkboxes for MMS, Paid Social, Email, and Master Print.
