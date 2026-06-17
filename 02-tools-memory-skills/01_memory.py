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

        print("Chat with the agent (type 'exit' to quit).")
        print("Tell it something, then ask about it later: it remembers.\n")
        while True:
            user_input = input("You: ")
            if user_input.strip().lower() in {"exit", "quit"}:
                break
            # Passing the same session on every turn gives the agent memory
            result = await agent.run(user_input, session=session)
            print(f"Agent: {result}\n")

if __name__ == "__main__":
    asyncio.run(main())
