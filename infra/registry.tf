resource "azurerm_container_registry" "acr" {
  name                          = local.acr_name
  resource_group_name           = azurerm_resource_group.rg.name
  location                      = azurerm_resource_group.rg.location
  sku                           = "Standard"
  admin_enabled                 = true
  public_network_access_enabled = true
  tags                          = var.tags
}

# The Container Apps Environment's managed identity pulls images from ACR
# (the apps use registry { identity = "system-environment" }).
resource "azurerm_role_assignment" "env_acr_pull" {
  scope                            = azurerm_container_registry.acr.id
  role_definition_name             = "AcrPull"
  principal_id                     = azurerm_container_app_environment.aca.identity[0].principal_id
  skip_service_principal_aad_check = true
}
