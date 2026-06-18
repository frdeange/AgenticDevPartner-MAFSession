output "resource_group_name" {
  description = "Name of the resource group."
  value       = azurerm_resource_group.rg.name
}

output "acr_login_server" {
  description = "ACR login server (push images here)."
  value       = azurerm_container_registry.acr.login_server
}

output "acr_name" {
  description = "ACR name (use with `az acr build`)."
  value       = azurerm_container_registry.acr.name
}

output "backend_url" {
  description = "Public URL of the backend API."
  value       = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
}

output "frontend_url" {
  description = "Public URL of the frontend."
  value       = "https://${azurerm_container_app.frontend.ingress[0].fqdn}"
}

output "mcp_urls" {
  description = "Internal MCP server URLs consumed by the backend."
  value = {
    flights    = local.mcp_flights_url
    weather    = local.mcp_weather_url
    activities = local.mcp_activities_url
  }
}

output "foundry_project_endpoint" {
  description = "Foundry project endpoint (FOUNDRY_PROJECT_ENDPOINT)."
  value       = local.foundry_project_endpoint
}

output "foundry_model_deployment" {
  description = "Deployed model name (FOUNDRY_DEPLOYMENT_NAME / FOUNDRY_MODEL_DEPLOYMENT)."
  value       = azurerm_cognitive_deployment.model.name
}

output "language_endpoint" {
  description = "Azure AI Language endpoint (LANGUAGE_ENDPOINT)."
  value       = azurerm_cognitive_account.language.endpoint
}

output "application_insights_connection_string" {
  description = "App Insights connection string (APPLICATION_INSIGHTS_CONNECTION_STRING)."
  value       = azurerm_application_insights.appinsight.connection_string
  sensitive   = true
}

output "container_app_names" {
  description = "Names of the deployed container apps (use with `az containerapp update`)."
  value = {
    backend        = azurerm_container_app.backend.name
    frontend       = azurerm_container_app.frontend.name
    mcp_flights    = azurerm_container_app.mcp_flights.name
    mcp_weather    = azurerm_container_app.mcp_weather.name
    mcp_activities = azurerm_container_app.mcp_activities.name
  }
}
