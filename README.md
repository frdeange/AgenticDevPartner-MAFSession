<div align="center">

# 🤖 Microsoft Agent Framework — Demos

### *Build provider-agnostic AI agents in Python. One file, one idea.*

Progressive, talk-ready demos for the **[Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/)** — from your first agent to a full multi-agent, MCP-powered application.

<br/>

[![Microsoft Agent Framework](https://img.shields.io/badge/Microsoft-Agent%20Framework-0078D4?style=for-the-badge&logo=microsoft&logoColor=white)](https://learn.microsoft.com/agent-framework/)
[![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](#-license)

<br/>

[![Open in GitHub Codespaces](https://img.shields.io/badge/Open%20in-GitHub%20Codespaces-181717?style=for-the-badge&logo=github&logoColor=white)](https://codespaces.new/frdeange/AgenticDevPartner-MAFSession)
[![Open in Dev Container](https://img.shields.io/badge/Open%20in-Dev%20Container-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/frdeange/AgenticDevPartner-MAFSession)

<br/>

![Agent Framework DevUI](docs/images/0105_devui_screenshoot.png)

<sub>The built-in **DevUI**: chat with your agents and watch the OpenTelemetry traces live. *(Level 1 — `05_devui.py`)*</sub>

</div>

---

## ✨ What's inside

A hands-on tour of the Agent Framework, organised by level. Each demo is intentionally **minimal — one file, one concept** — so you can read it in a minute and remix it in five.

> 🧠 **The big idea:** *the same agent, a different brain.* Swap **Azure Foundry → Google Gemini → AWS Bedrock** by changing a single line — the client. Everything else (tools, memory, skills, workflows) stays the same.

```mermaid
flowchart LR
    subgraph You["🧑‍💻 Your agent code"]
        A["Agent(client=...)"]
    end
    A --> F["☁️ Azure Foundry<br/>FoundryChatClient"]
    A --> G["🔷 Google Gemini<br/>GeminiChatClient"]
    A --> B["🟠 AWS Bedrock<br/>BedrockChatClient"]
    F --> T["🛠️ Tools · 🧩 Skills · 🧠 Memory · 🔀 Workflows · 📊 Observability"]
    G --> T
    B --> T
```

---

## 📚 Table of contents

- [🚀 Quick start](#-quick-start)
- [⚙️ Configuration](#️-configuration)
- [🧭 The demos, level by level](#-the-demos-level-by-level)
  - [① Basics](#-level-1--basics-01-basics)
  - [② Tools, memory & skills](#-level-2--tools-memory--skills-02-tools-memory-skills)
  - [③ Workflows](#-level-3--workflows-03-workflows)
  - [④ End to end](#-level-4--end-to-end-04-end-to-end)
- [🖥️ DevUI](#️-devui--your-control-room)
- [☁️ Deploy to Azure (Terraform)](#️-deploy-to-azure-terraform)
- [🧰 Tech stack](#-tech-stack)
- [🩹 Troubleshooting](#-troubleshooting)
- [📄 License](#-license)

---

## 🚀 Quick start

### 🐳 Option A — Dev Container / Codespaces *(recommended)*

The repo ships a ready-to-go **[Dev Container](https://containers.dev/)** with Python 3.13, the Azure CLI, Node.js and the Docker CLI pre-installed. Zero local setup.

<table>
<tr>
<td width="50%">

**☁️ In the cloud (Codespaces)**

[![Open in GitHub Codespaces](https://img.shields.io/badge/Open%20in-GitHub%20Codespaces-181717?style=flat-square&logo=github&logoColor=white)](https://codespaces.new/frdeange/AgenticDevPartner-MAFSession)

1. Click the badge above ☝️
2. Wait for the container to build
3. You're ready to run demos 🎉

</td>
<td width="50%">

**💻 On your machine (VS Code)**

[![Open in Dev Container](https://img.shields.io/badge/Open%20in-Dev%20Container-2496ED?style=flat-square&logo=docker&logoColor=white)](https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/frdeange/AgenticDevPartner-MAFSession)

1. Install [Docker](https://www.docker.com/) + the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
2. Click the badge, or `F1` → *Dev Containers: Clone Repository in Container Volume*
3. The container builds automatically 🎉

</td>
</tr>
</table>

Once inside the container, install the Python dependencies and configure your secrets:

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in your values (see ⚙️ Configuration)
az login               # for the Azure Foundry agents
```

### 🛠️ Option B — Local Python

> Requires **Python 3.13+** and (optionally) the **Azure CLI** for the Foundry demos.

```bash
git clone https://github.com/frdeange/AgenticDevPartner-MAFSession.git
cd AgenticDevPartner-MAFSession

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then fill in your values
az login               # for the Azure Foundry agents
```

### ▶️ Run a demo

```bash
python 01-basics/01_hello_agent.py        # your first agent
python 01-basics/05_devui.py              # open the DevUI at http://localhost:8080
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and fill in only the providers you want to try. **Nothing is mandatory** — pick the demos you care about and set just those keys.

| Variable | Used by | What it is |
|---|---|---|
| `FOUNDRY_PROJECT_ENDPOINT` · `FOUNDRY_DEPLOYMENT_NAME` | ☁️ Foundry agents | Your Azure AI Foundry project endpoint + model deployment. Auth via `az login`. |
| `APPLICATION_INSIGHTS_CONNECTION_STRING` | 📊 Observability | App Insights connection string for live traces & metrics. |
| `GEMINI_API_KEY` · `GEMINI_MODEL` | 🔷 Gemini | Google Gemini API key + model name. |
| `BEDROCK_*` (`REGION`, `CHAT_MODEL`, `ACCESS_KEY`, `SECRET_KEY`) | 🟠 Bedrock | AWS Bedrock credentials + model. |
| `WORK_IQ_URL` · `WORK_IQ_KEY` | 🛠️ MCP tools | Hosted MCP endpoint + API key. |
| `LANGUAGE_ENDPOINT` | 🧱 PII middleware | Azure AI Language resource (Entra ID auth). |
| `FLIGHTS_MCP_URL` · `WEATHER_MCP_URL` · `ACTIVITIES_MCP_URL` | ✈️ Travel workflows | MCP servers (local docker-compose defaults, or the deployed cloud URLs). |

---

## 🧭 The demos, level by level

### 🟢 Level 1 — Basics (`01-basics/`)

> *Your first agent, observability, swapping providers, and the DevUI.*

| Demo | What it shows |
|---|---|
| [🤖 `01_hello_agent.py`](01-basics/01_hello_agent.py) | Your **first agent** (Foundry) — the minimal viable agent. |
| [📊 `02_observability.py`](01-basics/02_observability.py) | The same agent with **observability** on (Azure Monitor / App Insights). |
| [🔷 `03_provider_gemini.py`](01-basics/03_provider_gemini.py) | Same agent, different brain: **Google Gemini**. |
| [🟠 `04_provider_bedrock.py`](01-basics/04_provider_bedrock.py) | Same agent, different brain: **AWS Bedrock**. |
| [🖥️ `05_devui.py`](01-basics/05_devui.py) | The built-in **DevUI** — visual chat + live telemetry at `:8080`. |

### 🔵 Level 2 — Tools, memory & skills (`02-tools-memory-skills/`)

> *Give your agent hands, a memory, reusable skills, and guardrails.*

| Demo | What it shows |
|---|---|
| [🙈 `01_no_memory.py`](02-tools-memory-skills/01_no_memory.py) | Interactive chat with **no session** — the agent forgets each turn. |
| [🧠 `01_memory.py`](02-tools-memory-skills/01_memory.py) | Interactive chat with `AgentSession` — the agent **remembers**. |
| [🛠️ `03_tools_mcp.py`](02-tools-memory-skills/03_tools_mcp.py) | Agent calling a **hosted MCP tool** (DevUI). |
| [🧩 `04_skills.py`](02-tools-memory-skills/04_skills.py) | **Agent Skills** via `SkillsProvider` (local `humanizer` skill). |
| [🧱 `05_middleware.py`](02-tools-memory-skills/05_middleware.py) | **Middleware** that masks **PII** (Azure AI Language) before the model sees it. |

### 🟣 Level 3 — Workflows (`03-workflows/`)

> *Orchestrate many agents: sequential, handoff, and concurrent.*

| Demo | What it shows |
|---|---|
| [🔗 `01_sequential_branding.py`](03-workflows/01_sequential_branding.py) | **Sequential** workflow: a 4-agent branding chain across 3 providers, with structured JSON output and a tool that writes the landing page. |
| [🎧 `02_handoff_support.py`](03-workflows/02_handoff_support.py) | **Handoff** workflow: a triage agent routes customers to billing, orders or tech. |
| [✈️ `03_concurrent_travel.py`](03-workflows/03_concurrent_travel.py) | **Concurrent** workflow: 3 travel experts run in parallel, then a synthesizer (with the humanizer skill) merges them. |

```mermaid
flowchart LR
    U([🧑 User]) --> C{{🧭 Concierge}}
    C --> F[✈️ Flights]
    C --> W[🌤️ Weather]
    C --> A[🎟️ Activities]
    F --> S{{📝 Synthesizer}}
    W --> S
    A --> S
    S --> O([📄 One polished answer])
```

<div align="center">

![Concurrent travel workflow](docs/images/0303_ConcurrentTravel_screenshoot.png)

<sub>The concurrent travel workflow running in the DevUI: three experts in parallel, merged by the synthesizer.</sub>

</div>

### 🔴 Level 4 — End to end (`04-end-to-end/`)

> *The full multi-agent application: agents + MCP servers + a React frontend.*

The closing demo is a complete **Travel Concierge** app, kept in its own repository:

**➡️ [frdeange/MAFExampleHolidaysApp](https://github.com/frdeange/MAFExampleHolidaysApp)**

[![View the app repo](https://img.shields.io/badge/GitHub-MAFExampleHolidaysApp-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/frdeange/MAFExampleHolidaysApp)

<div align="center">

<!-- Add a screenshot of the Travel Concierge app at docs/images/0401_travel_screenshoot.png -->
![Travel Concierge app](docs/images/0401_travel_screenshoot.png)

<sub>A Tinder-style swipe frontend (Vite + React): swipe on travel vibes, and the multi-agent concierge builds your whole trip.</sub>

</div>

It runs in two acts:

- **🎬 Act 1 — Behind the scenes:** five agents run one after another in the DevUI, each calling its own MCP server (flights, weather, activities) live.
- **📱 Act 2 — The audience app:** swipe to pick a vibe → the concierge proposes a destination → swipe to confirm → the specialists build the trip.

```
🧭 trip_concierge ─▶ ✈️ flights_agent ─▶ 🌤️ weather_agent ─▶ 🎟️ activities_agent ─▶ 📝 trip_planner
```

`03-workflows/03_concurrent_travel.py` in this repo is a minimal version of that chain — the bridge into the full app. See [04-end-to-end/README.md](04-end-to-end/README.md) for run instructions.

> ☁️ **Want it running in Azure?** The [Infra/](Infra/) folder ships Terraform that
> provisions the whole cloud stack (ACR, Container Apps, Foundry, Language,
> monitoring) in one command. See [☁️ Deploy to Azure](#️-deploy-to-azure-terraform).

---

## 🖥️ DevUI — your control room

Several demos call `serve(...)` to launch the **DevUI**: a built-in web app to chat with your agents and inspect **OpenTelemetry traces, tool calls and token counts** in real time. Use it throughout the talk to debug and visualise agents live.

```bash
python 01-basics/05_devui.py   # ➜ http://localhost:8080
```

![Agent Framework DevUI](docs/images/0105_devui_screenshoot.png)

---

## ☁️ Deploy to Azure (Terraform)

The [Infra/](Infra/) folder contains a structured **Terraform** project that
provisions everything needed to run the end-to-end **Travel Concierge** app in
Azure — you pick the **resource group name** and **region**, it does the rest.

[![Terraform](https://img.shields.io/badge/Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white)](Infra/)
[![Azure Container Apps](https://img.shields.io/badge/Azure-Container%20Apps-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)](Infra/)

**What it deploys:** Container Registry · Container Apps Environment + 5 apps
(backend, frontend, 3 MCP servers) · Azure AI Foundry (+ model deployment &
project) · Azure AI Language · Log Analytics + Application Insights — with all
the managed-identity RBAC wired automatically.

```bash
cd Infra
cp terraform.tfvars.example terraform.tfvars   # set project_name / location

az login
terraform init
terraform apply                                # phase 1: infra (placeholder images)

./scripts/build-and-deploy.sh ../MAFExampleHolidaysApp   # phase 2: build & roll out
```

> 🐔🥚 It's a **two-phase** deploy: the apps first boot from a public placeholder
> image (the ACR is empty on first apply), then phase 2 builds the real images
> and re-applies. Full details in [Infra/README.md](Infra/README.md).

---

## 🧰 Tech stack

| | |
|---|---|
| **Framework** | [`agent-framework`](https://pypi.org/project/agent-framework/) `1.8.1` |
| **Providers** | Azure AI Foundry · Google Gemini (`agent-framework-gemini`) · AWS Bedrock |
| **Observability** | OpenTelemetry + [`azure-monitor-opentelemetry`](https://pypi.org/project/azure-monitor-opentelemetry/) |
| **Tools** | Model Context Protocol (MCP) — hosted & streamable HTTP |
| **PII** | [`azure-ai-textanalytics`](https://pypi.org/project/azure-ai-textanalytics/) (Azure AI Language) |
| **Infra as Code** | Terraform (`azurerm`) → Azure Container Apps · Foundry · see [Infra/](Infra/) |
| **Runtime** | Python 3.13 · Dev Container · Docker · Node.js |

---

## 🩹 Troubleshooting

<details>
<summary><b>Noisy warnings when running a demo</b></summary>

`ExperimentalWarning [SKILLS]/[HARNESS]` are harmless framework warnings. Filter them out:

```bash
python <demo>.py 2>&1 | grep -v "ExperimentalWarning\|_skills\|_harness\|warnings.warn"
```
</details>

<details>
<summary><b>Foundry agents fail to authenticate</b></summary>

The Foundry demos use `DefaultAzureCredential`. Run `az login` first, and make sure your account has access to the Foundry project in `FOUNDRY_PROJECT_ENDPOINT`.
</details>

<details>
<summary><b>The Gemini agent returns an empty response in a workflow</b></summary>

Gemini needs the **last** message in the conversation to be from the user. In sequential workflows, place the Gemini agent **first** so it only receives the user prompt.
</details>

<details>
<summary><b>Travel/MCP workflows can't reach the servers</b></summary>

`FLIGHTS_MCP_URL` / `WEATHER_MCP_URL` / `ACTIVITIES_MCP_URL` default to the local `docker compose` ports. Either start those servers, or point the variables at the deployed cloud URLs.
</details>

---

## 📄 License

Released under the **MIT License**. The bundled `humanizer` skill retains its own MIT license in [`02-tools-memory-skills/skills/humanizer/`](02-tools-memory-skills/skills/humanizer/).

<div align="center">
<br/>

**Built with ❤️ on the [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/)**

<sub>⭐ Star the repo if these demos helped you build something cool.</sub>

</div>
