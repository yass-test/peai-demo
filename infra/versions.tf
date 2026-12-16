terraform {
  required_version = ">= 1.6.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  # Backend distant : les identifiants ne sont pas écrits ici.
  # Les passer à l'init : terraform init -backend-config=<fichier ou clés>
  backend "azurerm" {}
}

provider "azurerm" {
  features {}
}
