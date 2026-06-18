variable "project_name" {
  type        = string
  description = "Short project name used as the prefix for every resource ({project}-{type}). Lowercase letters and digits only; keep it short because it feeds globally-unique names (ACR, Foundry subdomain)."
  default     = "agenticdevp"

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,18}$", var.project_name))
    error_message = "project_name must be 2-19 chars, start with a letter and contain only lowercase letters and digits."
  }
}

variable "resource_group_name" {
  type        = string
  description = "Name of the resource group to create. Defaults to rg-{project_name} when left empty."
  default     = ""
}

variable "location" {
  type        = string
  description = "Azure region for the main resources (RG, ACR, Container Apps, Foundry, monitoring)."
  default     = "spaincentral"
}

variable "language_location" {
  type        = string
  description = "Azure region for the Azure AI Language (TextAnalytics) account. Kept separate because Language is not available in every region."
  default     = "swedencentral"
}

variable "tags" {
  type        = map(string)
  description = "Tags applied to every resource."
  default = {
    project   = "AgenticDevP-MAF"
    managedBy = "terraform"
  }
}

# ---------------------------------------------------------------------------
# Container images
# ---------------------------------------------------------------------------
# On the very first apply the ACR is empty, so the Container Apps boot from a
# public placeholder image. After you build & push the real images (see
# scripts/build-and-deploy.sh) the apps are updated out-of-band; Terraform
# ignores later image changes so it will not revert them.
variable "placeholder_image" {
  type        = string
  description = "Public image used to bootstrap the Container Apps before the real images exist in ACR."
  default     = "mcr.microsoft.com/k8se/quickstart:latest"
}

variable "backend_image" {
  type        = string
  description = "Backend image (repo:tag) inside the ACR. Empty -> use placeholder."
  default     = ""
}

variable "frontend_image" {
  type        = string
  description = "Frontend image (repo:tag) inside the ACR. Empty -> use placeholder."
  default     = ""
}

# The three MCP servers share a single image (built from ./mcps); each app
# selects which server to run via its container command.
variable "mcp_image" {
  type        = string
  description = "Shared MCP image (repo:tag) inside the ACR, used by all three MCP apps. Empty -> use placeholder."
  default     = ""
}

# ---------------------------------------------------------------------------
# Foundry / model
# ---------------------------------------------------------------------------
variable "model_name" {
  type        = string
  description = "Azure OpenAI / Foundry model to deploy."
  default     = "gpt-5.2"
}

variable "model_version" {
  type        = string
  description = "Model version for the deployment."
  default     = "2025-12-11"
}

variable "model_capacity" {
  type        = number
  description = "Tokens-per-minute capacity (in thousands) for the model deployment."
  default     = 50
}

variable "model_sku_name" {
  type        = string
  description = "SKU for the model deployment (e.g. GlobalStandard, Standard, DataZoneStandard)."
  default     = "GlobalStandard"
}

# ---------------------------------------------------------------------------
# Container ports (target ingress ports, must match each app's Dockerfile)
# ---------------------------------------------------------------------------
variable "backend_port" {
  type        = number
  default     = 9000
  description = "Backend container target port."
}

variable "frontend_port" {
  type        = number
  default     = 5173
  description = "Frontend container target port."
}

variable "mcp_flights_port" {
  type        = number
  default     = 8001
  description = "Flights MCP container target port."
}

variable "mcp_weather_port" {
  type        = number
  default     = 8002
  description = "Weather MCP container target port."
}

variable "mcp_activities_port" {
  type        = number
  default     = 8003
  description = "Activities MCP container target port."
}

# ---------------------------------------------------------------------------
# Access / RBAC
# ---------------------------------------------------------------------------
variable "grant_current_user_ai_access" {
  type        = bool
  description = "Grant the principal running Terraform data-plane access to Foundry and Language (needed to run the local demos with `az login`)."
  default     = true
}
