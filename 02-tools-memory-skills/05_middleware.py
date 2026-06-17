import os
from collections.abc import Awaitable, Callable
from agent_framework import Agent, AgentContext, Message
from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import create_resource, enable_instrumentation
from agent_framework_devui import serve
from azure.ai.textanalytics import TextAnalysisClient
from azure.ai.textanalytics.models import (
    TextPiiEntitiesRecognitionInput,
    MultiLanguageTextInput,
    MultiLanguageInput,
    PiiActionContent,
    EntityMaskPolicyType,
)
from azure.monitor.opentelemetry import configure_azure_monitor
from azure.identity import DefaultAzureCredential as SyncDefaultAzureCredential
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# Enable observability (serve() runs its own loop, so configure it synchronously)
configure_azure_monitor(
    connection_string=os.getenv("APPLICATION_INSIGHTS_CONNECTION_STRING"),
    resource=create_resource(),
    enable_live_metrics=True,
    sampling_ratio=1.0,
)
enable_instrumentation(enable_sensitive_data=True)

# Azure AI Language client used by the middleware to detect PII (Entra ID auth)
language_client = TextAnalysisClient(
    endpoint=os.getenv("LANGUAGE_ENDPOINT"),
    credential=SyncDefaultAzureCredential(),
)


def entity_mask(text: str) -> str:
    """Mask every detected PII entity with its type, e.g. '[PERSON-1]', '[EMAIL-2]'."""
    result = language_client.analyze_text(
        body=TextPiiEntitiesRecognitionInput(
            text_input=MultiLanguageTextInput(
                multi_language_inputs=[MultiLanguageInput(id="1", text=text, language="en")]
            ),
            action_content=PiiActionContent(redaction_policies=[EntityMaskPolicyType(is_default=True)]),
        )
    )
    return result.results.documents[0].redacted_text


async def pii_redaction_middleware(
    context: AgentContext,
    call_next: Callable[[], Awaitable[None]],
) -> None:
    """Agent middleware that masks PII in user messages before the model sees them."""
    for i, message in enumerate(context.messages):
        if message.role == "user" and message.text:
            masked = entity_mask(message.text)
            if masked != message.text:
                print(f"[PIIMiddleware] Original: {message.text}")
                print(f"[PIIMiddleware] Masked  : {masked}")
                context.messages[i] = Message(role=message.role, contents=[masked])
    await call_next()


# Create Agent with the PII redaction middleware attached
agent = Agent(
    client=FoundryChatClient(
        project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
        credential=DefaultAzureCredential(),
    ),
    name="PrivacyAgent",
    instructions="You are a helpful assistant. Keep your answers brief.",
    middleware=[pii_redaction_middleware],
)

# Launch DevUI: built-in web chat at http://localhost:8080
serve(entities=[agent], auto_open=True, auth_enabled=False, port=8080)
