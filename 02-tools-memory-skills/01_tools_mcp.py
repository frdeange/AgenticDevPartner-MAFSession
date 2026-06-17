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

        # Enable observability (toma la connection string del propio proyecto Foundry)
        await client.configure_azure_monitor(enable_live_metrics=True, enable_sensitive_data=True, sampling_ratio=1.0)

        # Hosted MCP tool gestionado por Foundry, con la API key como header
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
            name="FoundryChatAgentWithTools2",
            instructions="You are a friendly assistant. Keep your answers brief. Use your tools to respond questions in update time",
            tools=web_iq,
        )

        result = await agent.run(
            "Dame dos noticias de hoy sobre politica en españa",
        )
        print(f"Agent: {result}")

if __name__ == "__main__":
    asyncio.run(main())