output "storage_account_id" {
  description = "Identifiant du compte de stockage."
  value       = azurerm_storage_account.demo.id
}

output "storage_account_name" {
  description = "Nom du compte de stockage."
  value       = azurerm_storage_account.demo.name
}
