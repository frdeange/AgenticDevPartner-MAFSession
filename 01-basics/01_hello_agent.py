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

        # Create Agent (no observability yet, see 02_observability.py)
        agent = Agent(
            client=client,
            name="HelloAgent",
            instructions="You are a friendly assistant. Keep your answers brief.",
        )

        result = await agent.run("Can you tell me something about Manolo Bakes?")
        print(f"Agent: {result}")

if __name__ == "__main__":
    asyncio.run(main())
