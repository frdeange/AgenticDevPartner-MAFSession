import os

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import HandoffBuilder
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

# Triage agent: the frontline dispatcher that routes to the right specialist.
triage_agent = Agent(
    client=client,
    name="triage_agent",
    instructions=(
        "You are frontline support triage. Route the customer to the right "
        "specialist based on their problem: billing, orders or technical support."
    ),
    require_per_service_call_history_persistence=True,
)

# Specialists. Each answers its domain in plain text, then hands back to triage.
billing_agent = Agent(
    client=client,
    name="billing_agent",
    instructions="You handle billing and refunds. Answer the customer directly.",
    require_per_service_call_history_persistence=True,
)

orders_agent = Agent(
    client=client,
    name="orders_agent",
    instructions="You handle order and shipping inquiries. Answer the customer directly.",
    require_per_service_call_history_persistence=True,
)

tech_agent = Agent(
    client=client,
    name="tech_agent",
    instructions="You handle technical support and account access. Answer the customer directly.",
    require_per_service_call_history_persistence=True,
)

# Handoff workflow: triage receives every message first and routes to a specialist.
# Specialists can hand back to triage, so a single conversation can move between
# domains. Autonomous mode keeps the flow going without blocking on user input;
# turn_limits cap each agent to one autonomous turn so they don't loop on themselves.
workflow = (
    HandoffBuilder(
        name="customer_support_handoff",
        participants=[triage_agent, billing_agent, orders_agent, tech_agent],
    )
    .with_start_agent(triage_agent)
    .add_handoff(triage_agent, [billing_agent, orders_agent, tech_agent])
    .add_handoff(billing_agent, [triage_agent])
    .add_handoff(orders_agent, [triage_agent])
    .add_handoff(tech_agent, [triage_agent])
    .with_autonomous_mode(
        turn_limits={
            triage_agent.name: 1,
            billing_agent.name: 1,
            orders_agent.name: 1,
            tech_agent.name: 1,
        }
    )
    .build()
)
workflow.name = "Handoff Customer Support"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
