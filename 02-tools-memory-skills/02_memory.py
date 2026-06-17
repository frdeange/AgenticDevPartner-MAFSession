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

        # Create Agent
        agent = Agent(
            client=client,
            name="MemoryAgent",
            instructions="You are a friendly assistant. Keep your answers brief.",
        )

        # A session keeps the conversation history across turns
        session = agent.create_session()

        first = await agent.run("My favourite bakery is Manolo Bakes.", session=session)
        print(f"Agent: {first}")

        # The second turn relies on what was said in the first one (memory)
        second = await agent.run("What did I say my favourite bakery was?", session=session)
        print(f"Agent: {second}")

if __name__ == "__main__":
    asyncio.run(main())
