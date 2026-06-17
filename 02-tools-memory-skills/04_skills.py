import os
from pathlib import Path
from agent_framework import Agent, SkillsProvider
from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from agent_framework_devui import serve
from azure.monitor.opentelemetry import configure_azure_monitor
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# Enable observability (serve() runs its own loop, so configure it synchronously)
configure_azure_monitor(
    connection_string=os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING"),
    resource=create_resource(),
    enable_live_metrics=True,
    sampling_ratio=1.0,
)
enable_instrumentation(enable_sensitive_data=True)

# Create Client
client = FoundryChatClient(
    project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
    model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
    credential=DefaultAzureCredential(),
)

# Discover the local "humanizer" skill (skills/humanizer folder with its SKILL.md)
skills_provider = SkillsProvider.from_paths(
    skill_paths=Path(__file__).parent / "skills",
)

# Create Agent with the skill connected as a context provider.
agent = Agent(
    client=client,
    name="HumanizerAgent",
    instructions=(
        "You are a helpful assistant. You have access to skills that extend your "
        "capabilities. Before giving your final answer, apply any relevant skill "
        "to improve it. In particular, make sure your responses sound natural and "
        "human, without telltale signs of AI-generated writing."
    ),
    context_providers=[skills_provider],
)

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[agent], auto_open=True, auth_enabled=False, port=8080)
