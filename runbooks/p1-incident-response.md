# ITIL P1 Major Incident Response Runbook

**Classification:** Priority 1 — Business Critical
**SLA:** Acknowledgement within 15 minutes, resolution target 4 hours
**Applies to:** Azure infrastructure, AKS clusters, Windows Server estate

---

## Step 1: Detection & Acknowledgement (0–15 min)

1. Alert received via Prometheus/Grafana → PagerDuty → on-call engineer
2. Log into Azure Portal or use CLI: `az login`
3. Acknowledge the PagerDuty alert to stop escalation
4. Open incident ticket in ITSM with:
   - **Priority:** P1
   - **Category:** Infrastructure / Azure / Windows Server
   - **Description:** Paste exact alert message
   - **Impact:** (number of users/services affected)
5. Notify incident bridge channel: `#p1-incidents`

## Step 2: Initial Triage (15–45 min)

### Azure Resource Health Check
```bash
# Check overall resource health
az resource list --resource-group <RG_NAME> --query "[].{Name:name, Type:type, State:properties.provisioningState}"

# Check AKS cluster status
az aks show --name <CLUSTER_NAME> --resource-group <RG_NAME> --query "provisioningState"

# Check node pool health
az aks nodepool list --cluster-name <CLUSTER_NAME> --resource-group <RG_NAME>
```

### Windows Server Level 3 Checks
```powershell
# Check service status
Get-Service | Where-Object {$_.Status -eq "Stopped"} | Select-Object Name, DisplayName

# Check event log for errors (last 1 hour)
Get-EventLog -LogName System -EntryType Error -Newest 50 -After (Get-Date).AddHours(-1)

# Check disk space
Get-PSDrive -PSProvider FileSystem | Select-Object Name, Used, Free

# Check active RDP sessions
query session /server:<SERVER_NAME>
```

### Network Connectivity
```bash
# Test VNet connectivity
az network vnet list --resource-group <RG_NAME>

# Check NSG effective rules
az network nic list-effective-nsg --ids <NIC_ID>
```

## Step 3: Containment & Workaround (45 min – 2 hrs)

### AKS Workload Recovery
```bash
# Restart failing pods
kubectl rollout restart deployment/<DEPLOYMENT_NAME> -n <NAMESPACE>

# Check pod logs
kubectl logs -l app=<APP_LABEL> --since=1h -n <NAMESPACE>

# Scale down/up if needed
kubectl scale deployment/<DEPLOYMENT_NAME> --replicas=0 -n <NAMESPACE>
kubectl scale deployment/<DEPLOYMENT_NAME> --replicas=3 -n <NAMESPACE>
```

### Azure VM Recovery
```bash
# Restart VM
az vm restart --name <VM_NAME> --resource-group <RG_NAME>

# Trigger Azure Backup restore (if data corruption)
az backup restore restore-disks \
  --resource-group <RG_NAME> \
  --vault-name <VAULT_NAME> \
  --container-name <CONTAINER_NAME> \
  --item-name <ITEM_NAME> \
  --rp-name <RECOVERY_POINT>
```

## Step 4: Resolution & Verification (2–4 hrs)

1. Confirm service is restored — test from monitoring dashboard
2. Run health check script: `python scripts/azure_health_check.py`
3. Update incident ticket with root cause
4. Close PagerDuty alert
5. Schedule post-incident review within 48 hours

## Step 5: Post-Incident (within 48 hrs)

- Complete Problem Record in ITSM
- Update Known Error Database (KEDB) if applicable
- Document resolution steps in this runbook
- Review alert thresholds to prevent recurrence
- Schedule preventive change if needed
