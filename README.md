# Microsoft Agent Framework — Demos

Progressive demos for a talk on the Microsoft Agent Framework (Python), organised by level.

Each demo is intentionally minimal: one file, one idea.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in your values
az login               # for the Foundry agents
```

## Level 1 — Basics (`01-basics/`)

| Demo | What it shows |
|------|---------------|
| [01_hello_agent.py](01-basics/01_hello_agent.py) | Your first agent (Foundry), no observability. |
| [02_observability.py](01-basics/02_observability.py) | The same agent with observability enabled (Azure Monitor / App Insights). |
| [03_provider_gemini.py](01-basics/03_provider_gemini.py) | Same agent, different brain: Google Gemini. |
| [04_provider_bedrock.py](01-basics/04_provider_bedrock.py) | Same agent, different brain: AWS Bedrock. |
| [05_devui.py](01-basics/05_devui.py) | Built-in DevUI: visual web chat to test agents and see telemetry live. |

## Level 2 — Tools, memory & skills (`02-tools-memory-skills/`)

| Demo | What it shows |
|------|---------------|
| [01_no_memory.py](02-tools-memory-skills/01_no_memory.py) | Interactive chat with no session — the agent forgets previous turns. |
| [01_memory.py](02-tools-memory-skills/01_memory.py) | Interactive chat with `AgentSession` — the agent remembers across turns. |
| [03_tools_mcp.py](02-tools-memory-skills/03_tools_mcp.py) | Agent calling a hosted MCP tool (DevUI). |
| [04_skills.py](02-tools-memory-skills/04_skills.py) | Agent Skills via `SkillsProvider` (local `humanizer` skill) (DevUI). |
| [05_middleware.py](02-tools-memory-skills/05_middleware.py) | Agent middleware that masks PII (Azure AI Language) before the model sees it (DevUI). |

## Level 3 — Workflows (`03-workflows/`)

| Demo | What it shows |
|------|---------------|
| [01_sequential_branding.py](03-workflows/01_sequential_branding.py) | Sequential workflow: a 4-agent branding chain across 3 providers, with structured output (JSON) and a tool that writes the landing page (DevUI). |
| [02_handoff_support.py](03-workflows/02_handoff_support.py) | Handoff workflow: a triage agent routes customers to billing, orders or tech specialists (DevUI). |
| [03_concurrent_travel.py](03-workflows/03_concurrent_travel.py) | Concurrent workflow: 3 travel experts run in parallel, then a synthesizer agent (with the humanizer skill) merges them into one answer (DevUI). |

## Level 4 — End to end (`04-end-to-end/`)

The full travel-concierge application (multi-agent + MCP + React frontend):
[frdeange/MAFExampleHolidaysApp](https://github.com/frdeange/MAFExampleHolidaysApp).
See [04-end-to-end/README.md](04-end-to-end/README.md).
