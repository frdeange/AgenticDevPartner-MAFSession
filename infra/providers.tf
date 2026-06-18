provider "azurerm" {
  features {
    cognitive_account {
      purge_soft_delete_on_destroy = true
    }
  }
}

# Identity of the principal running Terraform (used for optional AI data-plane role grants).
data "azurerm_client_config" "current" {}
