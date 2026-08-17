from agent.tools.prompt_expansion import expand_prompt_tool
from agent.tools.generation import generate_media_tool
from agent.tools.vision_qc import vision_qc_tool
from agent.tools.remediation import remediate_and_outpaint_tool
from agent.tools.export import export_campaign_package_tool

class CloudMediaStudioAgent:
    """ADK / Vertex AI Reasoning Engine compliant agent for Enterprise Generative Media Studio."""
    
    def set_up(self):
        """Initializes tools and connections during GCP Reasoning Engine boot."""
        pass
        
    def query(self, action: str, payload: dict) -> dict:
        """Entrypoint for GCP Reasoning Engine orchestration."""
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
            raise ValueError(f"Unknown agent action: {action}")

SelectQuoteMediaAgent = CloudMediaStudioAgent
