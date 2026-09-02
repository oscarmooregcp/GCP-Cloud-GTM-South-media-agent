import os
import sys

# Ensure repository root is on Python module search path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import vertexai
from vertexai.preview import reasoning_engines
from agent.agent import CloudMediaStudioAgent
from agent.config import config

def deploy_to_agent_engine(engine_id: str = "2582750064866754560", force_create: bool = False):
    """Packages and deploys or updates the Google Cloud Media Studio Agent on GCP Agent Engine (Reasoning Engine)."""
    print(f"🚀 Initializing Vertex AI SDK for Project: {config.project_id}, Region: {config.location}...")
    vertexai.init(project=config.project_id, location=config.location, staging_bucket=config.gcs_bucket)

    requirements = [
        "google-genai>=0.1.1",
        "google-cloud-aiplatform>=1.75.0",
        "pillow>=10.2.0",
        "pydantic>=2.6.0",
        "python-dotenv>=1.0.0"
    ]
    extra_packages = ["agent"]
    display_name = "Gemini Enterprise Media Studio Agent"
    description = "ADK Media Generator powered by Gemini 3.6 Flash & Google GenAI for Gemini Enterprise Multi-Channel Campaigns"

    if not force_create and engine_id:
        try:
            print(f"🔄 Attempting in-place update of existing Reasoning Engine: {engine_id}...")
            engine = reasoning_engines.ReasoningEngine(engine_id)
            updated_engine = engine.update(
                reasoning_engine=CloudMediaStudioAgent(),
                requirements=requirements,
                extra_packages=extra_packages,
                display_name=display_name,
                description=description
            )
            print(f"\n✅ Successfully updated existing Reasoning Engine!")
            print(f"🔗 Resource Name: {updated_engine.resource_name}")
            return updated_engine
        except Exception as e:
            print(f"⚠️ Could not update in-place ({e}). Falling back to creating a new Reasoning Engine...")

    print("📦 Creating new CloudMediaStudioAgent in GCP Agent Engine...")
    remote_agent = reasoning_engines.ReasoningEngine.create(
        CloudMediaStudioAgent(),
        requirements=requirements,
        extra_packages=extra_packages,
        display_name=display_name,
        description=description,
    )

    print(f"\n✅ Successfully deployed to GCP Agent Engine!")
    print(f"🔗 Resource Name: {remote_agent.resource_name}")
    return remote_agent

if __name__ == "__main__":
    force_new = "--create" in sys.argv
    target_id = os.getenv("REASONING_ENGINE_ID", "2582750064866754560")
    deploy_to_agent_engine(engine_id=target_id, force_create=force_new)

