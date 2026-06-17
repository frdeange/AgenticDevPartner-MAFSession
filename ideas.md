Nivel 1 — Básicas (3)
1. Tu primer agente + streaming, con cliente intercambiable

01-get-started/01_hello_agent.py. Mínimo viable, salida completa vs token a token. Aquí ya plantas la semilla del mensaje multiproveedor: "fíjate en esta línea del cliente, es lo único que cambiará luego".
2. Function tools con @tool

01-get-started/02_add_tools.py. El salto de chatbot a agente que actúa.
3. Memoria: AgentSession + ContextProvider (fusión de las antiguas 3 y 4)

03_multi_turn.py + 04_memory.py. Historial entre turnos y contexto dinámico inyectado por petición.
Nivel 2 — Multiproveedor (2, NUEVO)
4. "El mismo agente, distinto cerebro"

02-agents/providers/. El mismo código de agente corriendo sobre Azure/Foundry → Claude (AnthropicClient) → AWS Bedrock (BedrockChatClient) → OpenAI/Ollama, cambiando solo el cliente. Y cierras enseñando Gemini por la vía de extensibilidad (IChatClient / Google.Generative.AI .AsIChatClient). Gancho: arquitectura provider-agnostic, sin reescrituras al cambiar de modelo — justo el dolor que tienen los partners.
5. Multiagente cross-provider: el mejor modelo para cada tarea

Orquestación (Handoff o Concurrent) donde cada agente usa el proveedor que mejor encaja: p.ej. Claude razonando/redactando, GPT/Gemini en paralelo para otra subtarea, todo coordinado por MAF. Gancho estratégico: no es "Azure o nada", es "orquesta lo mejor de cada casa". (Esta es, de hecho, una de tus dos demos de workflow, pero la vendes como multiproveedor para que no suene repetitiva.)
Nivel 3 — Skills y control (3)
6. Skills de Claude + Code Interpreter (la demo "de moda")

02-agents/providers/anthropic/anthropic_skills.py. Skills gestionadas de Claude con Code Interpreter generando y guardando un fichero (p.ej. un informe o un Excel). Visual, actual y diferencial. Como variante, ClaudeAgent con tools nativas (Read/Grep/Bash/WebFetch) y MCP (anthropic_claude_with_mcp.py) si quieres enseñar el "agente con manos".
7. Human-in-the-loop en aprobación de tools

02-agents/tools/function_tool_with_approval.py. Tool sensible (reembolso, borrado) que se pausa hasta aprobación. Mensaje de gobierno imprescindible para partners regulados.
8. Observabilidad con OpenTelemetry

02-agents/observability. Trazas, spans, tool calls y latencias en un dashboard. El "esto es producción, no un notebook". Si te sobra minuto, menciona el AgentLoopMiddleware.with_judge (un modelo juez que re-ejecuta hasta dar por buena la respuesta).
Nivel 4 — Workflows (2, reducido)
9. Orquestación clímax: Magentic con revisión humana del plan

03-workflows/orchestrations/magentic/magentic_human_plan_review.py. Un manager que planifica, un humano revisa/edita el plan, y los agentes ejecutan. El patrón estrella del producto en una sola demo.
10. Durabilidad: checkpoint + resume (Cosmos DB)

03-workflows/checkpoint/cosmos_workflow_checkpointing.py. Pausar, "matar" el proceso y reanudar desde el último checkpoint persistido. Tolerancia a fallos y procesos largos — efecto "time-travel".
Nivel 5 — Producción / E2E (1)
11. App real end-to-end con AG-UI (o despliegue a Foundry Hosted Agents)

05-end-to-end/ag_ui_workflow_handoff (backend workflow + frontend React, caso reembolsos con triage→especialista→aprobación), o como alternativa 04-hosting/foundry-hosted-agents ("del notebook a producción en ~2 líneas"). Cierre redondo que junta workflow + handoff + HITL.
Transversal — DevUI: úsalo durante toda la charla para depurar/visualizar los agentes y workflows en vivo, en vez de como demo aislada.