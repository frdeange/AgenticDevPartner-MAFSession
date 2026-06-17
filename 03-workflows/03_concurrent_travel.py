import os
from pathlib import Path
from typing import Any

from agent_framework import Agent, SkillsProvider
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import ConcurrentBuilder
from agent_framework_devui import serve
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# One shared client. All agents run on Foundry.
client = FoundryChatClient(
    project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
    model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
    credential=DefaultAzureCredential(),
)

# Three independent specialists. Given a destination, each answers its own angle.
flights_agent = Agent(
    client=client,
    name="FlightsExpert",
    instructions="You are a flights expert. Suggest how to get to the destination. Keep it brief.",
)

weather_agent = Agent(
    client=client,
    name="WeatherExpert",
    instructions="You are a weather expert. Describe the climate and what to pack. Keep it brief.",
)

activities_agent = Agent(
    client=client,
    name="ActivitiesExpert",
    instructions="You are a local activities expert. Suggest things to do. Keep it brief.",
)

# Synthesizer agent: merges the three expert answers into one coherent reply.
# It reuses the local "humanizer" skill so the final text sounds natural.
skills_provider = SkillsProvider.from_paths(
    skill_paths=Path(__file__).parent.parent / "02-tools-memory-skills" / "skills",
)
synthesizer_agent = Agent(
    client=client,
    name="TravelConcierge",
    instructions=(
        "You are a travel concierge. Combine the expert notes below into one "
        "cohesive, friendly travel plan. Apply the humanizer skill so the result "
        "sounds natural and human, not like stitched-together AI fragments."
    ),
    context_providers=[skills_provider],
)


# Custom aggregator: fan-in. Collect each expert's final message and let the
# synthesizer agent turn them into a single, polished answer.
async def synthesize(results: list[Any]) -> str:
    sections: list[str] = []
    for r in results:
        messages = getattr(r.agent_response, "messages", [])
        text = messages[-1].text if messages else ""
        sections.append(f"{r.executor_id}:\n{text}")
    response = await synthesizer_agent.run("\n\n".join(sections))
    return response.text


# Concurrent workflow: the destination fans out to all three experts at once,
# then their answers fan in to the synthesizer for one coherent response.
workflow = (
    ConcurrentBuilder(participants=[flights_agent, weather_agent, activities_agent])
    .with_aggregator(synthesize)
    .build()
)
workflow.name = "Concurrent Travel Planner"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
