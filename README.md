# hays-newcastle-azure-infra-poc

Azure Infrastructure DevOps POC for the Hays Newcastle contract role — demonstrating Terraform-provisioned Azure environments, Azure Backup/Recovery Services, Windows Server automation via Ansible, ITIL-aligned incident runbooks, and Prometheus/Grafana monitoring.

## What This Demonstrates

| Capability | Implementation |
|---|---|
| Azure networking | Terraform module: VNet, Subnets, NSG, UDR, VNet Peering |
| Azure Kubernetes Service | Terraform module: AKS cluster with AAD integration and RBAC |
| Azure Backup & Recovery | Terraform module: Recovery Services Vault with VM backup policies |
| Windows Server automation | Ansible role: baseline hardening, patch management, GPO push |
| ITIL-aligned runbooks | Markdown runbooks for P1/P2 incident, change management, problem records |
| Monitoring | Prometheus alert rules + Grafana dashboard for Azure resource health |
| Python utilities | Health check script, backup status verifier, ITIL ticket formatter |

## Repository Structure

```
hays-newcastle-azure-infra-poc/
├── terraform/
│   └── modules/
│       ├── azure-networking/    # VNet, Subnets, NSG, UDR, Peering
│       ├── azure-aks/           # AKS with Azure AD, RBAC, monitoring
│       └── azure-backup/        # Recovery Services Vault + VM backup policies
├── ansible/
│   └── roles/
│       └── windows-baseline/    # Windows Server hardening, patch, AD tasks
├── monitoring/
│   ├── azure-alert-rules.yaml   # Prometheus alerting for Azure resources
│   └── grafana-dashboard.json   # Azure infrastructure health dashboard
├── runbooks/
│   ├── p1-incident-response.md  # ITIL P1 major incident procedure
│   ├── change-management.md     # ITIL change request process
│   └── azure-backup-restore.md  # Azure Backup restore procedure
├── scripts/
│   ├── azure_health_check.py    # Azure resource health validation
│   ├── backup_status.py         # Azure Backup job status checker
│   └── itil_ticket_formatter.py # ITIL-compliant ticket formatter
└── tests/
    ├── test_azure_health_check.py
    ├── test_backup_status.py
    └── test_itil_ticket_formatter.py
```

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

All 12 tests pass.

## Key Design Principles

- **ITIL-aligned**: All operational procedures follow ITIL v3 framework — incident, change, and problem management workflows are documented and automatable
- **Azure-first Terraform**: Modules follow AzureRM provider best practices with consistent tagging, naming conventions, and state management
- **Windows + Linux hybrid**: Ansible roles handle both Windows Server (via WinRM) and Linux nodes in a unified playbook structure
- **Backup-by-default**: Every provisioned VM automatically inherits a backup policy — no manual opt-in required
