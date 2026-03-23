"""Tests for azure_health_check.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from azure_health_check import (
    ResourceCheck, Status, run_health_check, check_aks_cluster,
    check_vnet_connectivity, check_backup_vault,
)


def test_resource_check_creation():
    r = ResourceCheck("AKS", "test-aks", Status.HEALTHY, "Running normally")
    assert r.resource_type == "AKS"
    assert r.resource_name == "test-aks"
    assert r.status == Status.HEALTHY
    assert r.action_required == ""


def test_check_aks_cluster_returns_resource_check():
    result = check_aks_cluster("test-cluster", "test-rg")
    assert isinstance(result, ResourceCheck)
    assert result.resource_type == "AKS"
    assert result.resource_name == "test-cluster"
    assert result.status in (Status.HEALTHY, Status.DEGRADED, Status.UNHEALTHY, Status.UNKNOWN)


def test_check_vnet_returns_resource_check():
    result = check_vnet_connectivity("test-vnet", "test-rg")
    assert isinstance(result, ResourceCheck)
    assert result.resource_type == "VNet"
    assert result.resource_name == "test-vnet"


def test_check_backup_vault_returns_resource_check():
    result = check_backup_vault("test-vault", "test-rg")
    assert isinstance(result, ResourceCheck)
    assert result.resource_type == "BackupVault"
    assert result.resource_name == "test-vault"


def test_run_health_check_empty_config():
    config = {"resource_group": "test-rg"}
    results = run_health_check(config)
    assert results == []


def test_run_health_check_full_config():
    config = {
        "resource_group": "hays-rg",
        "aks_clusters": ["prod-aks"],
        "vnets": ["prod-vnet"],
        "backup_vaults": ["prod-vault"],
    }
    results = run_health_check(config)
    assert len(results) == 3
    types = {r.resource_type for r in results}
    assert "AKS" in types
    assert "VNet" in types
    assert "BackupVault" in types


def test_run_health_check_multiple_clusters():
    config = {
        "resource_group": "rg",
        "aks_clusters": ["cluster-a", "cluster-b"],
        "vnets": [],
        "backup_vaults": [],
    }
    results = run_health_check(config)
    assert len(results) == 2
    assert all(r.resource_type == "AKS" for r in results)
