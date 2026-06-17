import os
import asyncio
from agent_framework import Agent
from agent_framework.amazon import BedrockChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from azure.monitor.opentelemetry import configure_azure_monitor
from dotenv import load_dotenv

load_dotenv()

configure_azure_monitor(
    connection_string=os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING"),
    resource=create_resource(),
    enable_live_metrics=True,
    sampling_ratio=1.0,
)
enable_instrumentation(enable_sensitive_data=True)

async def main() -> None:
    # Create Client
    client = BedrockChatClient()

    # Create Agent
    agent = Agent(
        client=client,
        name="BedrockAgent",
        instructions="You are a friendly assistant. Keep your answers brief.",
    )

    result = await agent.run("Can you tell me something about Manolo Bakes?")
    print(f"Agent: {result}")

if __name__ == "__main__":
    asyncio.run(main())
