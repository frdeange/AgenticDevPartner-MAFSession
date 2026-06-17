import os
from agent_framework import Agent, MCPStreamableHTTPTool
from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from agent_framework.orchestrations import SequentialBuilder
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

# The same MCP servers the cloud app uses. serve() manages the MCP lifecycle.
flights_mcp = MCPStreamableHTTPTool(name="flights", url=os.getenv("FLIGHTS_MCP_URL"))
weather_mcp = MCPStreamableHTTPTool(name="weather", url=os.getenv("WEATHER_MCP_URL"))
activities_mcp = MCPStreamableHTTPTool(name="activities", url=os.getenv("ACTIVITIES_MCP_URL"))

# Minimal version of the Holidays app chain:
# concierge -> flights -> weather -> activities -> planner
concierge = Agent(client=client, name="Concierge",
                  instructions="Pick one destination matching the user's vibe (departure Madrid). One line.")
flights = Agent(client=client, name="Flights", tools=flights_mcp,
               instructions="Call your flight tool for the chosen destination. Summarize briefly.")
weather = Agent(client=client, name="Weather", tools=weather_mcp,
               instructions="Call your weather tool for the destination. One line.")
activities = Agent(client=client, name="Activities", tools=activities_mcp,
                  instructions="Call your activities tool for the destination. One line.")
planner = Agent(client=client, name="Planner",
               instructions="Combine everything above into a short final trip plan.")

# Sequential workflow: each agent builds on the shared conversation
workflow = SequentialBuilder(
    participants=[concierge, flights, weather, activities, planner],
    output_from="all",
).build()
workflow.name = "Holidays Intro"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
