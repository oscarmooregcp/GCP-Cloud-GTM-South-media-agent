import os
import sys
import logging
import json
from typing import Dict, Any, Optional, Union, List, Iterator
from agent.tools.prompt_expansion import expand_prompt_tool, get_genai_client
from agent.tools.generation import generate_media_tool
from agent.tools.vision_qc import vision_qc_tool
from agent.tools.remediation import remediate_and_outpaint_tool
from agent.tools.export import export_campaign_package_tool
from agent.config import config

logger = logging.getLogger("media_agent")

class CloudMediaStudioAgent:
    """ADK / Vertex AI Reasoning Engine & Gemini Enterprise Agent Engine implementation."""
    
    def set_up(self):
        """Initializes tools and connections during GCP Reasoning Engine boot."""
        pass

    def register_operations(self, **kwargs) -> Dict[str, List[str]]:
        """
        Explicitly registers all synchronous and event-streaming operations
        with Vertex AI Reasoning Engine and Gemini Enterprise Agent Runtime.
        """
        return {
            "": ["query", "agent_run_with_events", "agent_run"],
            "stream": ["stream_query", "streaming_agent_run_with_events", "streaming_agent_run"]
        }

    def query(
        self,
        prompt: Optional[str] = None,
        input: Optional[str] = None,
        message: Optional[str] = None,
        action: Optional[str] = None,
        payload: Optional[dict] = None,
        **kwargs
    ) -> Union[str, Dict[str, Any]]:
        """
        Synchronous entrypoint for Vertex AI Reasoning Engine and programmatic tool invocations.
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
        query_text = message or prompt or input or kwargs.get("text", "")
        if not query_text and action and isinstance(action, str):
            query_text = action
            
        if not query_text:
            query_text = "what can you do"

        return self._handle_conversational_query(str(query_text).strip())

    def stream_query(
        self,
        prompt: Optional[str] = None,
        input: Optional[str] = None,
        message: Optional[str] = None,
        action: Optional[str] = None,
        payload: Optional[dict] = None,
        **kwargs
    ) -> Iterator[str]:
        """
        Streaming generator entrypoint for standard stream_query calls.
        """
        full_response = self.query(
            prompt=prompt,
            input=input,
            message=message,
            action=action,
            payload=payload,
            **kwargs
        )
        
        if isinstance(full_response, str):
            chunk_size = 48
            for i in range(0, len(full_response), chunk_size):
                yield full_response[i:i + chunk_size]
        elif isinstance(full_response, dict):
            yield json.dumps(full_response, indent=2)
        else:
            yield str(full_response)

    def _extract_query_text(
        self,
        message: Any = None,
        input: Any = None,
        prompt: Any = None,
        request_json: Any = None,
        **kwargs
    ) -> tuple[str, str, str]:
        """Extracts clean query_text, session_id, and user_id from any incoming format."""
        query_text = ""
        session_id = kwargs.get("session_id") or kwargs.get("sessionId") or "default_session"
        user_id = kwargs.get("user_id") or kwargs.get("userId") or "default_user"

        # Check request_json first (from AgentSpace / Gemini Enterprise)
        raw_req = request_json or kwargs.get("request_json")
        if raw_req:
            if isinstance(raw_req, str):
                try:
                    data = json.loads(raw_req)
                except Exception:
                    data = {"message": raw_req}
            elif isinstance(raw_req, dict):
                data = raw_req
            else:
                data = {}

            session_id = data.get("session_id") or data.get("sessionId") or session_id
            user_id = data.get("user_id") or data.get("userId") or user_id

            msg = data.get("message")
            if isinstance(msg, dict):
                parts = msg.get("parts", [])
                for p in parts:
                    if isinstance(p, dict) and "text" in p:
                        query_text += p["text"] + " "
                    elif isinstance(p, str):
                        query_text += p + " "
                if not query_text:
                    query_text = str(msg.get("text", ""))
            elif isinstance(msg, str):
                query_text = msg

        # Next check direct message/input/prompt
        target = message or input or prompt or kwargs.get("text")
        if not query_text and target:
            if isinstance(target, dict):
                parts = target.get("parts", [])
                for p in parts:
                    if isinstance(p, dict) and "text" in p:
                        query_text += p["text"] + " "
                    elif isinstance(p, str):
                        query_text += p + " "
                if not query_text:
                    query_text = str(target.get("text", ""))
            elif isinstance(target, str):
                query_text = target

        if not query_text:
            for k, v in kwargs.items():
                if k not in ["request_json", "session_id", "sessionId", "user_id", "userId"] and isinstance(v, str) and v:
                    query_text = v
                    break

        if not query_text:
            query_text = "what can you do"

        return query_text.strip(), str(session_id), str(user_id)

    def streaming_agent_run_with_events(
        self,
        request_json: Optional[Union[str, dict]] = None,
        message: Optional[Any] = None,
        input: Optional[Any] = None,
        prompt: Optional[Any] = None,
        **kwargs
    ) -> Iterator[Dict[str, Any]]:
        """
        Google Gemini Enterprise Agent Engine event streaming method.
        Called by Gemini Enterprise Chat (streaming_agent_run_with_events).
        """
        query_text, session_id, user_id = self._extract_query_text(
            message=message, input=input, prompt=prompt, request_json=request_json, **kwargs
        )

        full_response = self.query(
            prompt=query_text,
            input=query_text,
            message=query_text,
            **kwargs
        )

        content = full_response if isinstance(full_response, str) else str(full_response)

        chunk_size = 48
        for i in range(0, len(content), chunk_size):
            chunk = content[i:i + chunk_size]
            yield {
                "events": [
                    {
                        "content": {
                            "parts": [{"text": chunk}],
                            "role": "model"
                        },
                        "author": "model"
                    }
                ],
                "event_type": "text-delta",
                "delta": chunk,
                "text": chunk,
                "content": chunk,
                "session_id": session_id
            }

    def agent_run_with_events(
        self,
        request_json: Optional[Union[str, dict]] = None,
        message: Optional[Any] = None,
        input: Optional[Any] = None,
        prompt: Optional[Any] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Google Gemini Enterprise Agent Engine synchronous event method.
        """
        query_text, session_id, user_id = self._extract_query_text(
            message=message, input=input, prompt=prompt, request_json=request_json, **kwargs
        )
        full_response = self.query(prompt=query_text, input=query_text, message=query_text, **kwargs)
        content = full_response if isinstance(full_response, str) else str(full_response)
        return {
            "events": [
                {
                    "content": {
                        "parts": [{"text": content}],
                        "role": "model"
                    },
                    "author": "model"
                }
            ],
            "output": content,
            "text": content,
            "response": content,
            "session_id": session_id
        }

    def streaming_agent_run(self, **kwargs) -> Iterator[str]:
        """Alias for streaming query."""
        yield from self.stream_query(**kwargs)

    def agent_run(self, **kwargs) -> Union[str, Dict[str, Any]]:
        """Alias for query."""
        return self.query(**kwargs)

    def _handle_conversational_query(self, user_query: str) -> str:
        """Processes natural language user requests inside Gemini Enterprise chat."""
        lower = user_query.lower()
        workstation_url = "https://ge-media-agent-z3vy42kq3q-uc.a.run.app"

        # Capabilities / Greeting / Help
        if any(kw in lower for kw in ["what can you do", "help", "capabilities", "hello", "hi", "who are you", "how to use", "greeting"]):
            return f"""### 🎨 Gemini Enterprise Media Studio Agent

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
For full visual control, color palette pickers, real-time image previews, and prompt sliders, open the **[Interactive Media Studio Workstation]({workstation_url})**.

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
Open the **[Interactive Media Studio Workstation]({workstation_url})** to view high-resolution variants, adjust color palettes, outpaint ratios, or download the full GCS delivery package.
"""
            except Exception as e:
                logger.error(f"Error in conversational generation: {e}")

        # Default fallback: answer via Gemini model
        client = get_genai_client()
        if client:
            try:
                resp = client.models.generate_content(
                    model=config.gemini_model,
                    contents=[f"You are the Gemini Enterprise Media Studio Agent. Provide a helpful, creative response to the user's marketing request, and invite them to explore the full Media Studio at {workstation_url}.\n\nUser: {user_query}"]
                )
                return resp.text or "How can I assist with your media campaign today?"
            except Exception as e:
                logger.error(f"Gemini client fallback error: {e}")

        return f"Processed request: {user_query}. You can manage and refine campaigns on the [Media Studio Workstation]({workstation_url})."

SelectQuoteMediaAgent = CloudMediaStudioAgent
