terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

variable "resource_group_name" { type = string }
variable "location" { type = string; default = "uksouth" }
variable "vault_name" { type = string }

variable "backup_policy" {
  type = object({
    frequency     = string
    time          = string
    retention_days = number
    weekly_count  = number
    monthly_count = number
  })
  default = {
    frequency     = "Daily"
    time          = "02:00"
    retention_days = 30
    weekly_count  = 4
    monthly_count = 3
  }
}

variable "tags" { type = map(string); default = {} }

resource "azurerm_recovery_services_vault" "this" {
  name                = var.vault_name
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "Standard"
  soft_delete_enabled = true
  tags                = var.tags
}

resource "azurerm_backup_policy_vm" "daily" {
  name                = "${var.vault_name}-daily-policy"
  resource_group_name = var.resource_group_name
  recovery_vault_name = azurerm_recovery_services_vault.this.name

  backup {
    frequency = var.backup_policy.frequency
    time      = var.backup_policy.time
  }

  retention_daily {
    count = var.backup_policy.retention_days
  }

  retention_weekly {
    count    = var.backup_policy.weekly_count
    weekdays = ["Sunday"]
  }

  retention_monthly {
    count    = var.backup_policy.monthly_count
    weekdays = ["Sunday"]
    weeks    = ["First"]
  }
}

output "vault_id" { value = azurerm_recovery_services_vault.this.id }
output "vault_name" { value = azurerm_recovery_services_vault.this.name }
output "backup_policy_id" { value = azurerm_backup_policy_vm.daily.id }
