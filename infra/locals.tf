locals {
  resource_group_name = var.resource_group_name != "" ? var.resource_group_name : "rg-${var.project_name}"

  # Foundry User role (data plane: build/run agents + inference via Entra ID).
  # Referenced by GUID because the role was recently renamed (was "Azure AI
  # User") and the name may not resolve everywhere during the rollout.
  # https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry
  foundry_user_role_id = "/subscriptions/${data.azurerm_client_config.current.subscription_id}/providers/Microsoft.Authorization/roleDefinitions/53ca6127-db72-4b80-b1b0-d745d6d5456d"

  # ACR names must be globally unique, alphanumeric only, 5-50 chars.
  acr_name = substr("${var.project_name}acr", 0, 50)

  # Foundry custom subdomain must be globally unique.
  foundry_subdomain = "${var.project_name}-foundry"

  # Resolved names following the {project}-{type} scheme, respecting each
  # resource type's length/charset constraints.
  names = {
    log_analytics  = "${var.project_name}-loganalytics"
    app_insights   = "${var.project_name}-appinsight"
    aca_env        = "${var.project_name}-aca-env"
    foundry        = "${var.project_name}-foundry"
    foundry_proj   = "${var.project_name}-project"
    language       = "${var.project_name}-language"
    aca_backend    = "${var.project_name}-aca-backend"
    aca_frontend   = "${var.project_name}-aca-frontend"
    aca_flights    = "${var.project_name}-aca-mcp-flights"
    aca_weather    = "${var.project_name}-aca-mcp-weather"
    aca_activities = "${var.project_name}-aca-mcp-activities"
  }

  # Effective image for each app: real ACR image if provided, else placeholder.
  # The three MCP apps share one image, differing only by container command.
  mcp_image = var.mcp_image != "" ? "${azurerm_container_registry.acr.login_server}/${var.mcp_image}" : var.placeholder_image
  images = {
    backend    = var.backend_image != "" ? "${azurerm_container_registry.acr.login_server}/${var.backend_image}" : var.placeholder_image
    frontend   = var.frontend_image != "" ? "${azurerm_container_registry.acr.login_server}/${var.frontend_image}" : var.placeholder_image
    flights    = local.mcp_image
    weather    = local.mcp_image
    activities = local.mcp_image
  }

  # Container commands. The backend and MCP apps share a Dockerfile whose default
  # CMD is not what we want here (backend defaults to the DevUI; the shared MCP
  # image defaults to the flights server), so we override the command — but only
  # once a real image is in place, because the bootstrap placeholder image does
  # not ship python/uvicorn and would crash-loop with these commands.
  commands = {
    backend    = var.backend_image != "" ? ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", tostring(var.backend_port)] : []
    flights    = var.mcp_image != "" ? ["python", "flights_server.py"] : []
    weather    = var.mcp_image != "" ? ["python", "weather_server.py"] : []
    activities = var.mcp_image != "" ? ["python", "activities_server.py"] : []
  }

  # Internal FQDNs the backend uses to reach the MCP servers inside the env.
  mcp_flights_url    = "https://${local.names.aca_flights}.internal.${azurerm_container_app_environment.aca.default_domain}/mcp"
  mcp_weather_url    = "https://${local.names.aca_weather}.internal.${azurerm_container_app_environment.aca.default_domain}/mcp"
  mcp_activities_url = "https://${local.names.aca_activities}.internal.${azurerm_container_app_environment.aca.default_domain}/mcp"

  foundry_project_endpoint = "https://${local.foundry_subdomain}.services.ai.azure.com/api/projects/${local.names.foundry_proj}"
}
