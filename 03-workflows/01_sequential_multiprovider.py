import os
import asyncio
from typing import cast
from agent_framework import Agent, AgentResponse, Message
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder
from agent_framework_gemini import GeminiChatClient
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

async def main() -> None:
    async with DefaultAzureCredential() as credential:
        # Create Foundry Client (como en demo1)
        foundry_client = FoundryChatClient(
            project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
            model=os.getenv("FOUNDRY_DEPLOYMENT_NAME"),
            credential=credential,
        )

        # Enable observability una sola vez: configura Azure Monitor y activa la
        # instrumentacion GLOBAL de agent_framework, por lo que tanto el agente de
        # Foundry como el de Google quedan instrumentados por el mismo pipeline.
        await foundry_client.configure_azure_monitor(enable_live_metrics=True, enable_sensitive_data=True, sampling_ratio=1.0)

        # Create Google Client (como en demo2)
        gemini_client = GeminiChatClient()

        # Agente 1 (Google): redacta un primer borrador
        writer_agent = Agent(
            client=gemini_client,
            name="WriterAgent",
            instructions="You are a writer. Write a short draft answering the user's request. Keep it brief.",
        )

        # Agente 2 (Foundry): revisa y mejora el borrador del agente anterior
        reviewer_agent = Agent(
            client=foundry_client,
            name="ReviewerAgent",
            instructions="You are an editor. Improve and polish the previous assistant message. Keep your answer brief.",
        )

        # Workflow secuencial: WriterAgent (Foundry) -> ReviewerAgent (Google)
        # La conversacion compartida fluye por cada participante.
        workflow = SequentialBuilder(participants=[writer_agent, reviewer_agent], output_from="all").build()

        # Run and collect outputs
        prompt = "Can you tell me something about Manolo Bakes?"
        result = await workflow.run(prompt)

        conversation = [Message(role="user", contents=[prompt])]
        for output in result.get_outputs():
            response = cast(AgentResponse, output)
            conversation.extend(response.messages)

        print("===== Final Conversation =====")
        for i, msg in enumerate(conversation, start=1):
            name = msg.author_name or ("assistant" if msg.role == "assistant" else "user")
            print(f"{'-' * 60}\n{i:02d} [{name}]\n{msg.text}")

if __name__ == "__main__":
    asyncio.run(main())
