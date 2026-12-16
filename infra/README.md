# infra

Compte de stockage Azure de démonstration (`azurerm ~> 4.0`).

- Accès public désactivé, TLS 1.2 minimum.
- Tags obligatoires : `owner`, `environment`, `cost-center`, `application`.
- Backend distant `azurerm` déclaré sans identifiant : fournir la configuration à l'init
  (`terraform init -backend-config=...`).
- `cost_center` n'a pas de valeur par défaut et doit être fourni.
