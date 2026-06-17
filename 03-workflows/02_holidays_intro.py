from http import client
import os
import asyncio
from contextlib import AsyncExitStack
from agent_framework import Agent, MCPStreamableHTTPTool
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# Same MCP servers (and env var names) as the Holidays cloud app
async def main() -> None:
    async with DefaultAzureCredential() as credential, AsyncExitStack() as stack:
        # Create Client
        foundry_client = FoundryChatClient(
            project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
            model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
            credential=credential,
        )

        # The same MCP tools the cloud app uses. Pre-connect them once and keep them
        # alive for the whole pipeline (avoids a mid-run teardown error).
        flights_mcp = MCPStreamableHTTPTool(name="flights", url=os.getenv("FLIGHTS_MCP_URL"))
        weather_mcp = MCPStreamableHTTPTool(name="weather", url=os.getenv("WEATHER_MCP_URL"))
        activities_mcp = MCPStreamableHTTPTool(name="activities", url=os.getenv("ACTIVITIES_MCP_URL"))
        for tool in (flights_mcp, weather_mcp, activities_mcp):
            await stack.enter_async_context(tool)

        # Minimal version of the Holidays app chain:
        # concierge -> flights -> weather -> activities -> planner
        concierge = Agent(
            client=foundry_client, 
            name="Concierge",
            instructions="Pick one destination matching the user's vibe (departure Madrid). One line."
            )
        
        flights = Agent(
            client=foundry_client, 
            name="Flights", 
            tools=flights_mcp,
            instructions="Call your flight tool for the chosen destination. Summarize briefly."
        )
        weather = Agent(
            client=foundry_client, 
            name="Weather", 
            tools=weather_mcp,
            instructions="Call your weather tool for the destination. One line."
        )
        activities = Agent(
            client=foundry_client, 
            name="Activities", 
            tools=activities_mcp,
            instructions="Call your activities tool for the destination. One line."
        )
        planner = Agent(
            client=foundry_client, 
            name="Planner",
            instructions="Combine everything above into a short final trip plan."
        )

        # Sequential workflow: each agent builds on the shared conversation
        workflow = SequentialBuilder(
            participants=[concierge, flights, weather, activities, planner],
            output_from="all",
        ).build()

        result = await workflow.run("I want a relaxing beach holiday in July.")
        # The last output is the planner's final trip plan
        print(f"Trip plan:\n{result.get_outputs()[-1]}")

if __name__ == "__main__":
    asyncio.run(main())
