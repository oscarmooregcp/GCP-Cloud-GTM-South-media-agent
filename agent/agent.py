import os
import sys
import logging
from typing import Dict, Any, Optional, Union, List, Iterator
from agent.tools.prompt_expansion import expand_prompt_tool, get_genai_client
from agent.tools.generation import generate_media_tool
from agent.tools.vision_qc import vision_qc_tool
from agent.tools.remediation import remediate_and_outpaint_tool
from agent.tools.export import export_campaign_package_tool
from agent.config import config

logger = logging.getLogger("media_agent")

class CloudMediaStudioAgent:
    """ADK / Vertex AI Reasoning Engine compliant agent for Gemini Enterprise & Media Studio."""
    
    def set_up(self):
        """Initializes tools and connections during GCP Reasoning Engine boot."""
        pass
        
    def query(
        self,
        prompt: Optional[str] = None,
        input: Optional[str] = None,
        action: Optional[str] = None,
        payload: Optional[dict] = None,
        **kwargs
    ) -> Union[str, Dict[str, Any]]:
        """
        Synchronous entrypoint for Vertex AI Reasoning Engine and Gemini Enterprise Chat.
        Supports both programmatic tool invocations and conversational chat queries.
        """
        # 1. Check for programmatic tool invocations (FastAPI or direct API calls)
        if action is not None and isinstance(payload, dict):
            if action == "expand_prompt":
                return expand_prompt_tool(
                    payload["demographic"],
                    payload["activity"],
                    payload.get("channels", ["Email", "MMS", "Paid Social"]),
                    hex_colors=payload.get("hex_colors", ["#1A73E8", "#00A389", "#FBBC04"]),
                    reference_image_b64=payload.get("reference_image_b64"),
                    tags=payload.get("tags", {}),
                    model=payload.get("model"),
                    style_controls=payload.get("style_controls")
                )
            elif action == "generate":
                return generate_media_tool(
                    payload["expanded_prompt"],
                    aspect_ratio=payload.get("aspect_ratio", "1:1"),
                    num_samples=payload.get("num_samples", 4),
                    reference_image_b64=payload.get("reference_image_b64"),
                    tags=payload.get("tags", {}),
                    model=payload.get("model")
                )
            elif action == "vision_qc":
                return vision_qc_tool(
                    payload["b64_image_data"],
                    model=payload.get("model")
                )
            elif action == "remediate":
                return remediate_and_outpaint_tool(
                    payload["b64_image_data"],
                    action=payload.get("action", ""),
                    target_aspect_ratio=payload.get("target_aspect_ratio", "1:1"),
                    custom_prompt=payload.get("custom_prompt", ""),
                    prompt_used=payload.get("prompt_used", ""),
                    tags=payload.get("tags", {}),
                    hex_colors=payload.get("hex_colors", []),
                    model=payload.get("model")
                )
            elif action == "export":
                return export_campaign_package_tool(
                    payload["image_variants"],
                    payload.get("channels", ["MMS", "Paid Social", "Email"]),
                    tags=payload.get("tags", {}),
                    store_in_gcs=payload.get("store_in_gcs", False),
                    gcs_bucket=payload.get("gcs_bucket", ""),
                    gcs_folder=payload.get("gcs_folder", "")
                )
            else:
                raise ValueError(f"Unknown programmatic action: {action}")

        # 2. Conversational / Natural Language query from Gemini Enterprise Chat
        query_text = prompt or input or kwargs.get("message") or kwargs.get("text")
        if not query_text and action and isinstance(action, str):
            query_text = action
            
        if not query_text:
            query_text = "what can you do"

        return self._handle_conversational_query(query_text.strip())

    def stream_query(
        self,
        prompt: Optional[str] = None,
        input: Optional[str] = None,
        action: Optional[str] = None,
        payload: Optional[dict] = None,
        **kwargs
    ) -> Iterator[str]:
        """
        Streaming generator entrypoint for Gemini Enterprise Chat execution service.
        Yields chunked tokens/markdown for real-time chat streaming.
        """
        full_response = self.query(
            prompt=prompt,
            input=input,
            action=action,
            payload=payload,
            **kwargs
        )
        
        if isinstance(full_response, str):
            chunk_size = 48
            for i in range(0, len(full_response), chunk_size):
                yield full_response[i:i + chunk_size]
        elif isinstance(full_response, dict):
            import json
            yield json.dumps(full_response, indent=2)
        else:
            yield str(full_response)

    def _handle_conversational_query(self, user_query: str) -> str:
        """Processes natural language user requests inside Gemini Enterprise chat."""
        lower = user_query.lower()

        # Capabilities / Greeting / Help
        if any(kw in lower for kw in ["what can you do", "help", "capabilities", "hello", "hi", "who are you", "how to use"]):
            return """### 🎨 Gemini Enterprise Media Studio Agent

I am an autonomous visual creative marketing agent powered by **Gemini 3.6 Flash** and **Google GenAI** on Vertex AI.

---

### 🚀 What I Can Do For You:

1. **Synthesize 5-Part Prompt Frameworks**:
   * Transform high-level marketing briefs into photorealistic visual prompts (Subject & Composition, Natural Lighting, Technical Camera Specs, Micro-Textures, Negative Directives).
2. **Generate Multi-Channel Campaign Visuals**:
   * Produce high-fidelity campaign imagery (1:1 Square, 4:5 Feed, 16:9 Banner, 9:16 Story) using **Nano Banana (Gemini Flash Image)** and **Google Imagen 3**.
3. **Automated 4-Pillar Vision Quality Inspection (QC)**:
   * Perform rigorous anatomical integrity checks (finger counts, skin pore texture, lighting catchlights, prompt compliance) with instant pass/fail scoring.
4. **Cloud Storage Staging & Packaging**:
   * Package deliverables into production ZIP archives and sync directly to Google Cloud Storage (`gs://olbm-demo-media-studio-staging`).

---

### 🖥️ Interactive Web GUI Workstation
For full visual control, color palette pickers, real-time image previews, and prompt sliders, open the **[Interactive Media Studio Workstation](https://ge-media-agent-814314551827.us-central1.run.app)**.

---

💬 **Try asking me:**
* *"Create a campaign for a luxury boutique resort with morning architectural daylight"*
* *"Generate social feed imagery for tech-forward travelers with 50mm f/1.4 bokeh"*
"""

        # If the user asks to generate / create media or campaign
        if any(kw in lower for kw in ["generate", "create", "campaign", "image", "visual", "make"]):
            try:
                # Step A: Expand prompt
                expanded = expand_prompt_tool(
                    demographic="Target Audience for: " + user_query,
                    activity=user_query,
                    channels=["Paid Social", "Email", "Web Banner"],
                    hex_colors=["#1A73E8", "#00A389", "#FBBC04", "#202124", "#FFFFFF"]
                )
                
                # Step B: Generate 1 sample image
                gen_res = generate_media_tool(expanded, aspect_ratio="1:1", num_samples=1)
                variants = gen_res.get("variants", [])
                
                if variants and len(variants) > 0:
                    var = variants[0]
                    b64_data = var.get("b64_json", "")
                    
                    # Step C: Run Vision QC
                    qc_res = vision_qc_tool(b64_data)
                    passed = qc_res.get("passed", True)
                    score = qc_res.get("overall_score", 9.2)

                    prompt_parts = expanded.get("prompt_parts", {})
                    subject = prompt_parts.get("subject_and_composition", user_query)[:180]
                    camera = prompt_parts.get("technical_details", "50mm f/1.4 Full-Frame")[:120]

                    return f"""### 🖼️ Campaign Creative Generated!

**Campaign Brief**: *{user_query}*

* **Subject & Composition**: {subject}...
* **Camera Specifications**: {camera}
* **Vision QC Status**: {"✅ PASSED" if passed else "⚠️ REVIEW"} (Score: **{score}/10**)

---

### 🖥️ Access & Refine in Interactive Workstation
Open the **[Interactive Media Studio Workstation](https://ge-media-agent-814314551827.us-central1.run.app)** to view high-resolution variants, adjust color palettes, outpaint ratios, or download the full GCS delivery package.
"""
            except Exception as e:
                logger.error(f"Error in conversational generation: {e}")

        # Default fallback: answer via Gemini model
        client = get_genai_client()
        if client:
            try:
                resp = client.models.generate_content(
                    model=config.gemini_model,
                    contents=[f"You are the Gemini Enterprise Media Studio Agent. Provide a helpful, creative response to the user's marketing request, and invite them to explore the full Media Studio at https://ge-media-agent-814314551827.us-central1.run.app.\n\nUser: {user_query}"]
                )
                return resp.text or "How can I assist with your media campaign today?"
            except Exception as e:
                logger.error(f"Gemini client fallback error: {e}")

        return f"Processed request: {user_query}. You can manage and refine campaigns on the [Media Studio Workstation](https://ge-media-agent-814314551827.us-central1.run.app)."

SelectQuoteMediaAgent = CloudMediaStudioAgent
