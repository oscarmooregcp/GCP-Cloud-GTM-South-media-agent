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

def deploy_to_agent_engine():
    """Packages and deploys the Google Cloud Media Studio Agent to GCP Agent Engine (Reasoning Engine)."""
    print(f"🚀 Initializing Vertex AI SDK for Project: {config.project_id}, Region: {config.location}...")
    vertexai.init(project=config.project_id, location=config.location, staging_bucket=config.gcs_bucket)

    print("📦 Deploying CloudMediaStudioAgent to GCP Agent Engine...")
    remote_agent = reasoning_engines.ReasoningEngine.create(
        CloudMediaStudioAgent(),
        requirements=[
            "google-genai>=0.1.1",
            "google-cloud-aiplatform>=1.75.0",
            "pillow>=10.2.0",
            "pydantic>=2.6.0",
            "python-dotenv>=1.0.0"
        ],
        extra_packages=["agent"],
        display_name="Gemini Enterprise Media Studio Agent",
        description="ADK Media Generator powered by Gemini 3.6 Flash & Google GenAI for Gemini Enterprise Multi-Channel Campaigns",
    )

    print(f"\n✅ Successfully deployed to GCP Agent Engine!")
    print(f"🔗 Resource Name: {remote_agent.resource_name}")

if __name__ == "__main__":
    deploy_to_agent_engine()
