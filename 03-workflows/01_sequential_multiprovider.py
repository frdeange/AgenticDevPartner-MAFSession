import os
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from agent_framework.orchestrations import SequentialBuilder
from agent_framework_devui import serve
from agent_framework_gemini import GeminiChatClient
from azure.monitor.opentelemetry import configure_azure_monitor
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# Enable observability once: configures Azure Monitor and turns on the GLOBAL
# agent_framework instrumentation, so both the Foundry and Google agents are traced.
configure_azure_monitor(
    connection_string=os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING"),
    resource=create_resource(),
    enable_live_metrics=True,
    sampling_ratio=1.0,
)
enable_instrumentation(enable_sensitive_data=True)

# Create Foundry Client
foundry_client = FoundryChatClient(
    project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
    model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
    credential=DefaultAzureCredential(),
)

# Create Google Client
gemini_client = GeminiChatClient()

# Agent 1 (Google): writes a first draft
writer_agent = Agent(
    client=gemini_client,
    name="WriterAgent",
    instructions="You are a writer. Write a short draft answering the user's request. Keep it brief.",
)

# Agent 2 (Foundry): reviews and polishes the previous draft
reviewer_agent = Agent(
    client=foundry_client,
    name="ReviewerAgent",
    instructions="You are an editor. Improve and polish the previous assistant message. Keep your answer brief.",
)

# Sequential workflow: WriterAgent (Google) -> ReviewerAgent (Foundry)
workflow = SequentialBuilder(participants=[writer_agent, reviewer_agent], output_from="all").build()
workflow.name = "Sequential Multiprovider"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
