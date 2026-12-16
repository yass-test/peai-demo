locals {
  tags = merge(
    {
      owner         = var.owner
      environment   = var.environment
      "cost-center" = var.cost_center
      application   = var.application
    },
  )
}

resource "azurerm_storage_account" "demo" {
  name                          = var.storage_account_name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  account_tier                  = "Standard"
  account_replication_type      = "LRS"
  min_tls_version               = "TLS1_2"
  public_network_access_enabled = false

  tags = local.tags
}
