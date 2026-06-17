import os
from pathlib import Path
from string import Template

from agent_framework import Agent, tool
from agent_framework.amazon import BedrockChatClient
from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from agent_framework.orchestrations import SequentialBuilder
from agent_framework_devui import serve
from agent_framework_gemini import GeminiChatClient
from azure.monitor.opentelemetry import configure_azure_monitor
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

# Enable observability once: configures Azure Monitor and turns on the GLOBAL
# agent_framework instrumentation, so every agent in the chain is traced.
configure_azure_monitor(
    connection_string=os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING"),
    resource=create_resource(),
    enable_live_metrics=True,
    sampling_ratio=1.0,
)
enable_instrumentation(enable_sensitive_data=True)

# Output folder for generated artifacts, kept out of the repo source tree.
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# The rich landing page lives in its own template file (uses $-placeholders).
PAGE_TEMPLATE = Template(
    (BASE_DIR / "templates" / "landing_template.html").read_text(encoding="utf-8")
)


# Structured output schema produced by the ArtDirection agent (step 3).
# Forcing a typed object means the next agent receives clean, predictable data.
class BrandSpec(BaseModel):
    """Consolidated brand specification used to build the landing page."""

    name: str = Field(description="Brand name")
    tagline: str = Field(description="Short brand tagline")
    value_proposition: str = Field(description="One-sentence value proposition")
    archetype: str = Field(description="Brand archetype, e.g. Explorer or Sage")
    primary_hex: str = Field(description="Primary colour as a hex code, e.g. #1A2B3C")
    secondary_hex: str = Field(description="Secondary colour as a hex code")
    accent_hex: str = Field(description="Accent colour as a hex code")
    key_messages: list[str] = Field(description="3 key brand messages")
    mood: str = Field(description="One-line description of the overall mood")


@tool(approval_mode="never_require")
def save_landing_page(
    name: str,
    tagline: str,
    value_proposition: str,
    archetype: str,
    primary_hex: str,
    secondary_hex: str,
    accent_hex: str,
    key_messages: list[str],
    mood: str,
) -> str:
    """Render the brand landing page into a self-contained HTML file and save it locally.

    Use the real values from the brand spec. Returns the path of the saved file.
    """
    cards = "\n        ".join(
        f'<div class="card"><span class="num">{i:02d}</span><p>{message}</p></div>'
        for i, message in enumerate(key_messages, start=1)
    )
    html = PAGE_TEMPLATE.safe_substitute(
        name=name,
        tagline=tagline,
        value_proposition=value_proposition,
        archetype=archetype,
        primary_hex=primary_hex,
        secondary_hex=secondary_hex,
        accent_hex=accent_hex,
        mood=mood,
        cards=cards,
    )
    output_path = OUTPUT_DIR / "landing.html"
    output_path.write_text(html, encoding="utf-8")
    # Return a workspace-relative path so it is easy to open in the editor.
    return f"Landing page saved to 03-workflows/output/landing.html"


# One client per provider. The branding chain uses all three.
gemini_client = GeminiChatClient()
bedrock_client = BedrockChatClient()
foundry_client = FoundryChatClient(
    project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
    model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
    credential=DefaultAzureCredential(),
)

# Step 1 (Google): brand strategy. Gemini goes first in the chain.
# Without this, nobody knows what to build.
strategist_agent = Agent(
    client=gemini_client,
    name="BrandStrategist",
    instructions=(
        "You are a brand strategist. From the user's raw idea, define the brand "
        "positioning, brand archetype, target audience and value proposition. "
        "Be concise and use clear labelled sections."
    ),
)

# Step 2 (AWS): naming and voice. Needs the strategy to stay on-brand.
naming_agent = Agent(
    client=bedrock_client,
    name="NamingAndVoice",
    instructions=(
        "You are a naming and verbal identity expert. Based on the positioning and "
        "archetype from the previous message, create the brand name, a tagline, the "
        "tone of voice and 3 key messages. Be concise and use labelled sections."
    ),
)

# Step 3 (Foundry): art direction. Returns a STRUCTURED brand spec (JSON),
# consolidating the name/tagline/messages plus the colour palette and mood.
art_agent = Agent(
    client=foundry_client,
    name="ArtDirection",
    instructions=(
        "You are an art director. Using everything above, fill in the brand spec: "
        "reuse the real name, tagline, value proposition, archetype and 3 key "
        "messages, and add a colour palette (primary, secondary, accent as hex "
        "codes) plus a one-line mood."
    ),
    default_options={"response_format": BrandSpec},
)

# Step 4 (Foundry): builder. Reads the structured spec and calls the tool that
# writes the real HTML file. Emits very few tokens, so it is fast.
builder_agent = Agent(
    client=foundry_client,
    name="Builder",
    instructions=(
        "You are a front-end builder. Read the brand spec from the previous message "
        "and call save_landing_page with the real values (name, tagline, value "
        "proposition, archetype, the three hex colours, the 3 key messages and the "
        "mood). After the tool returns, reply with the saved file path only."
    ),
    tools=[save_landing_page],
)

# Sequential workflow: each step depends on the output of the previous one.
# BrandStrategist (Google) -> NamingAndVoice (AWS) -> ArtDirection (Foundry, JSON) -> Builder (Foundry, tool)
workflow = SequentialBuilder(
    participants=[strategist_agent, naming_agent, art_agent, builder_agent],
    output_from="all",
).build()
workflow.name = "Sequential Branding Studio"

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[workflow], auto_open=True, auth_enabled=False, port=8080)
