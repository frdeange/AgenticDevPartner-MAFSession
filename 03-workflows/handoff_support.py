import os
from typing import Annotated

from agent_framework import Agent, tool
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


# Simulated specialist tools (stand-ins for real back-office systems).
@tool(approval_mode="never_require")
def check_order_status(order_number: Annotated[str, "Order number to check"]) -> str:
    """Check the status of an order."""
    return f"Order {order_number} shipped and arrives in 2 business days."


@tool(approval_mode="never_require")
def process_refund(order_number: Annotated[str, "Order number to refund"]) -> str:
    """Process a refund for an order."""
    return f"Refund processed for order {order_number}."


@tool(approval_mode="never_require")
def reset_password(email: Annotated[str, "Account email"]) -> str:
    """Send a password reset link."""
    return f"Password reset link sent to {email}."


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

# Specialists. Each handles one domain and returns control to the user afterwards.
billing_agent = Agent(
    client=client,
    name="billing_agent",
    instructions="You handle billing and refunds.",
    tools=[process_refund],
    require_per_service_call_history_persistence=True,
)

orders_agent = Agent(
    client=client,
    name="orders_agent",
    instructions="You handle order and shipping inquiries.",
    tools=[check_order_status],
    require_per_service_call_history_persistence=True,
)

tech_agent = Agent(
    client=client,
    name="tech_agent",
    instructions="You handle technical support and account access issues.",
    tools=[reset_password],
    require_per_service_call_history_persistence=True,
)

# Handoff workflow: the triage agent receives every message first and hands off
# to a specialist. Control returns to the user after each specialist response.
workflow = (
    HandoffBuilder(
        name="customer_support_handoff",
        participants=[triage_agent, billing_agent, orders_agent, tech_agent],
    )
    .with_start_agent(triage_agent)
    .build()
)
workflow.name = "Handoff Customer Support"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
