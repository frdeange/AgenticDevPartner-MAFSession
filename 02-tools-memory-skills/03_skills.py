import os
import asyncio
from pathlib import Path
from agent_framework import Agent, SkillsProvider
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

        # Enable observability (uses the connection string from the Foundry project itself)
        await client.configure_azure_monitor(enable_live_metrics=True, enable_sensitive_data=True, sampling_ratio=1.0)

        # Discover the local "humanizer" skill (skills/humanizer folder with its SKILL.md)
        skills_provider = SkillsProvider.from_paths(
            skill_paths=Path(__file__).parent / "skills",
        )

        # Create Agent with the skill connected as a context provider.
        # The system prompt tells the agent to apply its available skills to its own
        # answers, so it uses the humanizer skill to make every response sound natural.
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

        # Real-world use case: a normal question. The agent should answer naturally,
        # using the humanizer skill to polish its own response.
        result = await agent.run(
            "Can you tell me something interesting about Manolo Bakes?"
        )
        print(f"Agent: {result}")

if __name__ == "__main__":
    asyncio.run(main())
