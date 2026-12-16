variable "resource_group_name" {
  type        = string
  description = "Nom du groupe de ressources existant qui héberge le compte de stockage."
  default     = "rg-peai-demo-dev"
}

variable "location" {
  type        = string
  description = "Région Azure de déploiement."
  default     = "francecentral"
}

variable "storage_account_name" {
  type        = string
  description = "Nom du compte de stockage, forme compacte CAF : st<workload><env><région><instance>."
  default     = "stpeaidemodevfrc001"

  validation {
    condition     = can(regex("^st[a-z0-9]{1,22}$", var.storage_account_name))
    error_message = "Le nom doit commencer par st, rester en minuscules/chiffres et faire 24 caractères maximum."
  }
}

variable "owner" {
  type        = string
  description = "Propriétaire de la ressource (tag owner)."
  default     = "equipe-plateforme"

  validation {
    condition     = length(trimspace(var.owner)) > 0
    error_message = "owner ne doit pas être vide."
  }
}

variable "environment" {
  type        = string
  description = "Environnement (tag environment)."
  default     = "dev"

  validation {
    condition     = length(trimspace(var.environment)) > 0
    error_message = "environment ne doit pas être vide."
  }
}

variable "cost_center" {
  type        = string
  description = "Centre de coût pour l'allocation des coûts (tag cost-center). Aucune valeur par défaut : à fournir."

  validation {
    condition     = length(trimspace(var.cost_center)) > 0
    error_message = "cost_center ne doit pas être vide."
  }
}

variable "application" {
  type        = string
  description = "Application concernée (tag application)."
  default     = "peai-demo"

  validation {
    condition     = length(trimspace(var.application)) > 0
    error_message = "application ne doit pas être vide."
  }
}
