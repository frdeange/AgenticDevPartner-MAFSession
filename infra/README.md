# 🏗️ Infra — Terraform for the AgenticDevP-MAF deployment

Terraform that provisions everything needed to run the **Travel Concierge**
end-to-end application ([frdeange/MAFExampleHolidaysApp](https://github.com/frdeange/MAFExampleHolidaysApp))
plus the Foundry / Language resources used by the demos in this repo.

## 📦 What it deploys

| Resource | Name (`{project}-{type}`) | Notes |
|---|---|---|
| Resource Group | `rg-{project}` | Name & region are configurable. |
| Container Registry | `{project}acr` | Standard, admin enabled. ACR names are alphanumeric-only. |
| Log Analytics Workspace | `{project}-loganalytics` | PerGB2018, 30-day retention. |
| Application Insights | `{project}-appinsight` | Workspace-based, linked to the LAW. |
| Container Apps Environment | `{project}-aca-env` | System-assigned identity (pulls from ACR). |
| Container App — backend | `{project}-aca-backend` | Port 9000, `uvicorn api:app`, calls Foundry + the MCP servers. |
| Container App — frontend | `{project}-aca-frontend` | Port 5173, points at the backend URL. |
| Container App — MCP flights | `{project}-aca-mcp-flights` | Port 8001, `python flights_server.py`. |
| Container App — MCP weather | `{project}-aca-mcp-weather` | Port 8002, `python weather_server.py`. |
| Container App — MCP activities | `{project}-aca-mcp-activities` | Port 8003, `python activities_server.py`. |
| Foundry (AIServices) | `{project}-foundry` | + model deployment + project, Entra-ID only auth. |
| AI Language (TextAnalytics) | `{project}-language` | For the PII middleware demo. |

RBAC is wired automatically (least privilege):
- the **environment identity** gets `AcrPull` on the ACR,
- the **backend identity** gets `Foundry User` on Foundry (the data-plane role for building/running agents and calling inference via Entra ID — assigned by GUID since the role was recently renamed from `Azure AI User`),
- optionally (`grant_current_user_ai_access`, default `true`) **you** get `Foundry User` on Foundry + `Cognitive Services User` on Language so the local demos work with `az login`.

```mermaid
flowchart TD
    ACR[("📦 {project}acr")]
    ENV["🌐 aca-env<br/>(managed identity)"]
    ENV -- AcrPull --> ACR
    FE["🖥️ frontend :5173"] --> BE["⚙️ backend :9000"]
    BE --> F["✈️ mcp-flights :8001"]
    BE --> W["🌤️ mcp-weather :8002"]
    BE --> A["🎟️ mcp-activities :8003"]
    BE -- "managed identity" --> FND["🧠 Foundry + gpt model"]
    BE --> AI["📊 App Insights"]
```

## 🐔🥚 The image bootstrap problem

Container Apps need an image to start, but on the first apply **the ACR is empty**.
So the deployment is **two-phase**:

1. **Phase 1 — `terraform apply`**: the apps boot from a **public placeholder
   image** (`mcr.microsoft.com/k8se/quickstart:latest`) with no custom command,
   so every revision is healthy even though your code isn't built yet.
2. **Phase 2 — build & roll out**: build the real images, push them to the ACR,
   and re-apply Terraform with the image variables set. Terraform then swaps in
   the real image **and** the correct container command for each app.

> The backend and the three MCP apps share Dockerfiles whose default command is
> not what we want in Azure (the backend image defaults to the DevUI; the shared
> MCP image defaults to the flights server). Terraform overrides the command per
> app — `uvicorn api:app … :9000` for the backend and `python <server>.py` for
> each MCP — but **only once a real image is set**, because the placeholder has
> no `python`/`uvicorn`.

Two ways to run phase 2:

1. **Script (recommended)** — build from the app repo and re-apply:
   ```bash
   ./scripts/build-and-deploy.sh /path/to/MAFExampleHolidaysApp
   ```
2. **Manual** — `az acr build` the three images (`app-backend`, `app-frontend`,
   `app-mcp`), then set `backend_image` / `frontend_image` / `mcp_image` in
   `terraform.tfvars` and `terraform apply` again.

## 🚀 Usage

### Prerequisites
- [Terraform](https://developer.hashicorp.com/terraform/downloads) ≥ 1.6
- [Azure CLI](https://learn.microsoft.com/cli/azure/) (`az login`)
- An Azure subscription with quota for the chosen model

### 1. Deploy the infrastructure

```bash
cd Infra
cp terraform.tfvars.example terraform.tfvars   # tweak project_name / location

az login
az account set --subscription <SUBSCRIPTION_ID>

terraform init
terraform plan      # review
terraform apply
```

> Choose your own **resource group name** and **region** by setting
> `resource_group_name` and `location` (and `language_location` for the
> Language account) in `terraform.tfvars`.

### 2. Build & deploy the application images

```bash
git clone https://github.com/frdeange/MAFExampleHolidaysApp.git ../MAFExampleHolidaysApp
./scripts/build-and-deploy.sh ../MAFExampleHolidaysApp
```

> The script builds three images (`app-backend` from `backend/`, `app-frontend`
> from `frontend/`, and a single shared `app-mcp` from `mcps/`) and re-applies
> Terraform with the image variables set.

### 3. Get the endpoints

```bash
terraform output frontend_url
terraform output backend_url
terraform output -raw application_insights_connection_string
```

## ⚙️ Key variables

| Variable | Default | Description |
|---|---|---|
| `project_name` | `agenticdevp` | Prefix for every resource. Lowercase letters/digits, ≤ 19 chars (feeds globally-unique ACR & Foundry names). |
| `resource_group_name` | `rg-{project_name}` | Resource group to create. |
| `location` | `spaincentral` | Region for the main resources. |
| `language_location` | `swedencentral` | Region for the AI Language account. |
| `model_name` / `model_version` | `gpt-5.2` / `2025-12-11` | Model deployed in Foundry. |
| `model_sku_name` / `model_capacity` | `GlobalStandard` / `50` | Deployment SKU & TPM capacity. |
| `backend_image` / `frontend_image` / `mcp_image` | `""` | ACR `repo:tag`; empty ⇒ placeholder. The 3 MCP apps share `mcp_image`. |
| `grant_current_user_ai_access` | `true` | Grant the deployer Foundry/Language data-plane roles. |

## 🧹 Tear down

```bash
terraform destroy
```

> ℹ️ Globally-unique names (ACR, Foundry subdomain) are reused across deploys.
> If a name is taken, change `project_name`. Cognitive accounts are
> soft-deleted; this config purges them on destroy.
