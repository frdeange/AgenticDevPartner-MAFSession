import os
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework_devui import serve
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# Create Agent
agent = Agent(
    client=FoundryChatClient(
        project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
        credential=DefaultAzureCredential(),
    ),
    name="HelloAgent",
    instructions="You are a friendly assistant. Keep your answers brief.",
)

# Launch DevUI: built-in web chat at http://localhost:8080
serve(
    entities=[agent], 
    auto_open=True,
    auth_enabled=False,  # Disable authentication for local development
    port=8080
    )
