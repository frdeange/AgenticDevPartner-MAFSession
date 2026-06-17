import os
import asyncio
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

async def main() -> None:
    async with DefaultAzureCredential() as credential:
        # Create Client
        client = FoundryChatClient(
            project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
            model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
            credential=credential,
        )

        # Enable observability
        await client.configure_azure_monitor(enable_live_metrics=True, enable_sensitive_data=True, sampling_ratio=1.0)

        # Create Agent
        agent = Agent(
            client=client,
            name="FoundryChatAgentKiko",
            instructions="You are a friendly assistant. Keep your answers brief.",
        )

        result = await agent.run("Can you tell me something about World of Warcraft?")
        print(f"Agent: {result}")

if __name__ == "__main__":
    asyncio.run(main())