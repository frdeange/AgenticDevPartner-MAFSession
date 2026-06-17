import os
from agent_framework import Agent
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

# Hosted MCP tool managed by Foundry, with the API key as a header
web_iq = client.get_mcp_tool(
    name="WebIQ",
    description="Useful for answering questions about companies, people, and products. Use it to search the web for recent information.",
    url=os.getenv("WORK_IQ_URL"),
    headers={"x-apikey": os.getenv("WORK_IQ_KEY")},
    approval_mode="never_require",
)

# Create Agent
agent = Agent(
    client=client,
    name="ToolsAgent",
    instructions="You are a friendly assistant. Keep your answers brief. Use your tools to respond with up-to-date information.",
    tools=web_iq,
)

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[agent], auto_open=True, auth_enabled=False, port=8080)
