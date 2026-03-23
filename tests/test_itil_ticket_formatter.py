"""Tests for itil_ticket_formatter.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from itil_ticket_formatter import (
    IncidentTicket, ChangeRequest, ProblemRecord,
    Priority, ChangeType, TicketType,
    create_azure_incident,
)


def make_incident(**kwargs):
    defaults = dict(
        title="Test incident",
        priority=Priority.P2,
        affected_service="test-service",
        description="Something broke",
        impact="Users affected",
        urgency="Immediate",
    )
    defaults.update(kwargs)
    return IncidentTicket(**defaults)


def test_incident_creation():
    ticket = make_incident()
    assert ticket.title == "Test incident"
    assert ticket.priority == Priority.P2
    assert ticket.raised_by == "monitoring-automation"


def test_incident_format_contains_title():
    ticket = make_incident(title="AKS node down")
    formatted = ticket.format()
    assert "AKS node down" in formatted


def test_incident_format_contains_priority():
    ticket = make_incident(priority=Priority.P1)
    formatted = ticket.format()
    assert "P1" in formatted


def test_change_request_creation():
    cr = ChangeRequest(
        title="Upgrade AKS",
        change_type=ChangeType.NORMAL,
        description="Node upgrade",
        justification="Security patch",
        implementation_plan="Step 1",
        rollback_plan="Rollback step",
        risk_assessment="Low risk",
    )
    assert cr.title == "Upgrade AKS"
    assert cr.cab_approval_required is True


def test_change_request_format_contains_type():
    cr = ChangeRequest(
        title="Patch Windows",
        change_type=ChangeType.EMERGENCY,
        description="Emergency patch",
        justification="CVE fix",
        implementation_plan="Apply patch",
        rollback_plan="Remove patch",
        risk_assessment="Medium",
    )
    formatted = cr.format()
    assert "Emergency" in formatted
    assert "Patch Windows" in formatted


def test_problem_record_creation():
    pr = ProblemRecord(
        title="Recurring backup failure",
        related_incidents=["INC-001", "INC-002"],
        root_cause="VSS writer conflict",
        workaround="Restart VSS writers manually",
        permanent_fix="Disable conflicting backup agents",
        lessons_learned="Monitor VSS writer status proactively",
    )
    assert len(pr.related_incidents) == 2
    assert "VSS" in pr.root_cause


def test_problem_record_format():
    pr = ProblemRecord(
        title="Disk space issue",
        related_incidents=["INC-005"],
        root_cause="Log rotation not configured",
        workaround="Manual disk cleanup",
        permanent_fix="Add log rotation policy",
        lessons_learned="Automate disk monitoring alerts",
    )
    formatted = pr.format()
    assert "INC-005" in formatted
    assert "Log rotation" in formatted


def test_create_azure_incident_critical():
    ticket = create_azure_incident("PodCrashLoop", "prod-api", "critical")
    assert ticket.priority == Priority.P1
    assert "PodCrashLoop" in ticket.title
    assert "azure" in ticket.tags


def test_create_azure_incident_warning():
    ticket = create_azure_incident("HighMemory", "app-server", "warning")
    assert ticket.priority == Priority.P2


def test_create_azure_incident_unknown_severity():
    ticket = create_azure_incident("Alert", "resource", "obscure-level")
    assert ticket.priority == Priority.P3
