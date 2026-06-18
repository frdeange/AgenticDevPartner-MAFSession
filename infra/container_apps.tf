resource "azurerm_container_app_environment" "aca" {
  name                       = local.names.aca_env
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.law.id
  tags                       = var.tags

  identity {
    type = "SystemAssigned"
  }

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}

# ---------------------------------------------------------------------------
# MCP servers (internal-facing; reached by the backend over the env network)
# ---------------------------------------------------------------------------
resource "azurerm_container_app" "mcp_flights" {
  name                         = local.names.aca_flights
  container_app_environment_id = azurerm_container_app_environment.aca.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags
  depends_on                   = [azurerm_role_assignment.env_acr_pull]

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = "system-environment"
  }

  ingress {
    external_enabled = true
    target_port      = var.mcp_flights_port
    transport        = "auto"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 10
    container {
      name    = local.names.aca_flights
      image   = local.images.flights
      command = local.commands.flights
      cpu     = 0.5
      memory  = "1Gi"
      env {
        name  = "PORT"
        value = tostring(var.mcp_flights_port)
      }
    }
  }
}

resource "azurerm_container_app" "mcp_weather" {
  name                         = local.names.aca_weather
  container_app_environment_id = azurerm_container_app_environment.aca.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags
  depends_on                   = [azurerm_role_assignment.env_acr_pull]

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = "system-environment"
  }

  ingress {
    external_enabled = true
    target_port      = var.mcp_weather_port
    transport        = "auto"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 10
    container {
      name    = local.names.aca_weather
      image   = local.images.weather
      command = local.commands.weather
      cpu     = 0.5
      memory  = "1Gi"
      env {
        name  = "PORT"
        value = tostring(var.mcp_weather_port)
      }
    }
  }
}

resource "azurerm_container_app" "mcp_activities" {
  name                         = local.names.aca_activities
  container_app_environment_id = azurerm_container_app_environment.aca.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags
  depends_on                   = [azurerm_role_assignment.env_acr_pull]

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = "system-environment"
  }

  ingress {
    external_enabled = true
    target_port      = var.mcp_activities_port
    transport        = "auto"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 10
    container {
      name    = local.names.aca_activities
      image   = local.images.activities
      command = local.commands.activities
      cpu     = 0.5
      memory  = "1Gi"
      env {
        name  = "PORT"
        value = tostring(var.mcp_activities_port)
      }
    }
  }
}

# ---------------------------------------------------------------------------
# Backend API (calls Foundry with its managed identity + the MCP servers)
# ---------------------------------------------------------------------------
resource "azurerm_container_app" "backend" {
  name                         = local.names.aca_backend
  container_app_environment_id = azurerm_container_app_environment.aca.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags
  depends_on                   = [azurerm_role_assignment.env_acr_pull]

  identity {
    type = "SystemAssigned"
  }

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = "system-environment"
  }

  secret {
    name  = "appinsights-connection-string"
    value = azurerm_application_insights.appinsight.connection_string
  }

  ingress {
    external_enabled = true
    target_port      = var.backend_port
    transport        = "auto"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 10
    container {
      name    = local.names.aca_backend
      image   = local.images.backend
      command = local.commands.backend
      cpu     = 0.5
      memory  = "1Gi"

      env {
        name  = "FLIGHTS_MCP_URL"
        value = local.mcp_flights_url
      }
      env {
        name  = "WEATHER_MCP_URL"
        value = local.mcp_weather_url
      }
      env {
        name  = "ACTIVITIES_MCP_URL"
        value = local.mcp_activities_url
      }
      env {
        name  = "FOUNDRY_PROJECT_ENDPOINT"
        value = local.foundry_project_endpoint
      }
      env {
        name  = "FOUNDRY_MODEL_DEPLOYMENT"
        value = azurerm_cognitive_deployment.model.name
      }
      env {
        name        = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        secret_name = "appinsights-connection-string"
      }
      env {
        name  = "ENABLE_INSTRUMENTATION"
        value = "true"
      }
      env {
        name  = "ENABLE_SENSITIVE_DATA"
        value = "true"
      }
    }
  }
}

# ---------------------------------------------------------------------------
# Frontend (points at the backend's public URL)
# ---------------------------------------------------------------------------
resource "azurerm_container_app" "frontend" {
  name                         = local.names.aca_frontend
  container_app_environment_id = azurerm_container_app_environment.aca.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags
  depends_on                   = [azurerm_role_assignment.env_acr_pull]

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = "system-environment"
  }

  ingress {
    external_enabled = true
    target_port      = var.frontend_port
    transport        = "auto"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 10
    container {
      name   = local.names.aca_frontend
      image  = local.images.frontend
      cpu    = 0.5
      memory = "1Gi"
      env {
        name  = "VITE_API_URL"
        value = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
      }
    }
  }
}
