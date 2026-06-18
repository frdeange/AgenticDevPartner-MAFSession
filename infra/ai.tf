# ---------------------------------------------------------------------------
# Azure AI Foundry (AIServices account + project + model deployment)
# ---------------------------------------------------------------------------
resource "azurerm_cognitive_account" "foundry" {
  name                          = local.names.foundry
  location                      = azurerm_resource_group.rg.location
  resource_group_name           = azurerm_resource_group.rg.name
  kind                          = "AIServices"
  sku_name                      = "S0"
  custom_subdomain_name         = local.foundry_subdomain
  local_auth_enabled            = false
  public_network_access_enabled = true
  project_management_enabled    = true
  tags                          = var.tags

  identity {
    type = "SystemAssigned"
  }

  network_acls {
    default_action = "Allow"
  }
}

resource "azurerm_cognitive_deployment" "model" {
  name                 = var.model_name
  cognitive_account_id = azurerm_cognitive_account.foundry.id
  rai_policy_name      = "Microsoft.DefaultV2"

  model {
    format  = "OpenAI"
    name    = var.model_name
    version = var.model_version
  }

  sku {
    name     = var.model_sku_name
    capacity = var.model_capacity
  }
}

resource "azurerm_cognitive_account_project" "project" {
  name                 = local.names.foundry_proj
  cognitive_account_id = azurerm_cognitive_account.foundry.id
  location             = azurerm_resource_group.rg.location
  display_name         = local.names.foundry_proj
  description          = "Default project for ${var.project_name}"
  tags                 = var.tags

  identity {
    type = "SystemAssigned"
  }
}

# ---------------------------------------------------------------------------
# Azure AI Language (TextAnalytics) - used by the PII middleware demo
# ---------------------------------------------------------------------------
resource "azurerm_cognitive_account" "language" {
  name                          = local.names.language
  location                      = var.language_location
  resource_group_name           = azurerm_resource_group.rg.name
  kind                          = "TextAnalytics"
  sku_name                      = "S"
  custom_subdomain_name         = local.names.language
  local_auth_enabled            = false
  public_network_access_enabled = true
  tags                          = var.tags

  identity {
    type = "SystemAssigned"
  }

  network_acls {
    default_action = "Allow"
  }
}

# ---------------------------------------------------------------------------
# RBAC: backend container app -> Foundry (key auth is disabled, so the app
# authenticates with its managed identity via DefaultAzureCredential).
# Foundry User is the least-privilege data-plane role for building/running
# agents and calling model inference. Do NOT use "Azure AI Developer" or
# "Cognitive Services *" roles here: per Microsoft docs they don't apply to
# Foundry projects/hosted agents.
# ---------------------------------------------------------------------------
resource "azurerm_role_assignment" "backend_foundry_user" {
  scope                            = azurerm_cognitive_account.foundry.id
  role_definition_id               = local.foundry_user_role_id
  principal_id                     = azurerm_container_app.backend.identity[0].principal_id
  skip_service_principal_aad_check = true
}

# ---------------------------------------------------------------------------
# RBAC: the principal running Terraform -> Foundry + Language data plane,
# so the local demos (run with `az login`) work out of the box.
# ---------------------------------------------------------------------------
resource "azurerm_role_assignment" "me_foundry_user" {
  count              = var.grant_current_user_ai_access ? 1 : 0
  scope              = azurerm_cognitive_account.foundry.id
  role_definition_id = local.foundry_user_role_id
  principal_id       = data.azurerm_client_config.current.object_id
}

resource "azurerm_role_assignment" "me_language_user" {
  count                = var.grant_current_user_ai_access ? 1 : 0
  scope                = azurerm_cognitive_account.language.id
  role_definition_name = "Cognitive Services User"
  principal_id         = data.azurerm_client_config.current.object_id
}
