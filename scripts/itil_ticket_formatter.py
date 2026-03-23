"""
itil_ticket_formatter.py — ITIL-compliant ticket formatter for infrastructure incidents.

Formats incident, change request, and problem records in ITIL v3 structure
for submission to ITSM tools (ServiceNow, Jira Service Management, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class TicketType(Enum):
    INCIDENT = "Incident"
    CHANGE = "Change Request"
    PROBLEM = "Problem Record"


class Priority(Enum):
    P1 = "P1 — Critical"
    P2 = "P2 — High"
    P3 = "P3 — Medium"
    P4 = "P4 — Low"


class ChangeType(Enum):
    STANDARD = "Standard"
    NORMAL = "Normal"
    EMERGENCY = "Emergency"


@dataclass
class IncidentTicket:
    title: str
    priority: Priority
    affected_service: str
    description: str
    impact: str
    urgency: str
    raised_by: str = "monitoring-automation"
    assigned_team: str = "platform-team"
    created_at: datetime = field(default_factory=datetime.utcnow)
    tags: list[str] = field(default_factory=list)

    def format(self) -> str:
        return (
            f"═══ ITIL INCIDENT RECORD ═══\n"
            f"Title:           {self.title}\n"
            f"Priority:        {self.priority.value}\n"
            f"Created:         {self.created_at.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Affected Service:{self.affected_service}\n"
            f"Raised By:       {self.raised_by}\n"
            f"Assigned Team:   {self.assigned_team}\n"
            f"Tags:            {', '.join(self.tags)}\n"
            f"\nImpact:\n{self.impact}\n"
            f"\nUrgency:\n{self.urgency}\n"
            f"\nDescription:\n{self.description}\n"
            f"{'─'*50}"
        )


@dataclass
class ChangeRequest:
    title: str
    change_type: ChangeType
    description: str
    justification: str
    implementation_plan: str
    rollback_plan: str
    risk_assessment: str
    raised_by: str = "platform-team"
    cab_approval_required: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)

    def format(self) -> str:
        cab_text = "Yes — CAB approval required" if self.cab_approval_required else "No — pre-approved standard change"
        return (
            f"═══ ITIL CHANGE REQUEST ═══\n"
            f"Title:             {self.title}\n"
            f"Change Type:       {self.change_type.value}\n"
            f"Created:           {self.created_at.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Raised By:         {self.raised_by}\n"
            f"CAB Approval:      {cab_text}\n"
            f"\nJustification:\n{self.justification}\n"
            f"\nDescription:\n{self.description}\n"
            f"\nImplementation Plan:\n{self.implementation_plan}\n"
            f"\nRollback Plan:\n{self.rollback_plan}\n"
            f"\nRisk Assessment:\n{self.risk_assessment}\n"
            f"{'─'*50}"
        )


@dataclass
class ProblemRecord:
    title: str
    related_incidents: list[str]
    root_cause: str
    workaround: str
    permanent_fix: str
    lessons_learned: str
    raised_by: str = "platform-team"
    created_at: datetime = field(default_factory=datetime.utcnow)

    def format(self) -> str:
        incidents = ", ".join(self.related_incidents) if self.related_incidents else "None"
        return (
            f"═══ ITIL PROBLEM RECORD ═══\n"
            f"Title:           {self.title}\n"
            f"Created:         {self.created_at.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Raised By:       {self.raised_by}\n"
            f"Related Incidents: {incidents}\n"
            f"\nRoot Cause:\n{self.root_cause}\n"
            f"\nWorkaround:\n{self.workaround}\n"
            f"\nPermanent Fix:\n{self.permanent_fix}\n"
            f"\nLessons Learned:\n{self.lessons_learned}\n"
            f"{'─'*50}"
        )


def create_azure_incident(alert_name: str, resource: str, severity: str) -> IncidentTicket:
    """Create an ITIL incident ticket from an Azure/Prometheus alert."""
    priority_map = {
        "critical": Priority.P1,
        "high": Priority.P2,
        "warning": Priority.P2,
        "medium": Priority.P3,
        "low": Priority.P4,
    }
    priority = priority_map.get(severity.lower(), Priority.P3)
    return IncidentTicket(
        title=f"[AZURE ALERT] {alert_name} — {resource}",
        priority=priority,
        affected_service=resource,
        description=f"Automated alert triggered: {alert_name}\nResource: {resource}\nSeverity: {severity}",
        impact=f"Service '{resource}' is experiencing degradation — end users may be affected",
        urgency="Immediate investigation required to restore normal service operation",
        tags=["azure", "automated", severity.lower()],
    )


if __name__ == "__main__":
    # Example: Azure backup failure incident
    incident = create_azure_incident(
        alert_name="BackupJobFailed",
        resource="legacy-server-01 (hays-backup-vault)",
        severity="high"
    )
    print(incident.format())

    # Example: Change request for Terraform module update
    change = ChangeRequest(
        title="Update Azure AKS node pool to Kubernetes 1.29",
        change_type=ChangeType.NORMAL,
        description="Upgrade AKS cluster node pools from k8s 1.28 to 1.29 (security patch)",
        justification="CVE-2024-1234 patched in 1.29 — required for compliance",
        implementation_plan="1. Backup config\n2. Test in dev\n3. Apply to staging\n4. Notify stakeholders\n5. Apply to prod",
        rollback_plan="kubectl rollout undo on affected deployments; contact Azure support if node pool rollback needed",
        risk_assessment="Low risk — rolling upgrade, zero-downtime. Tested in dev/staging first.",
    )
    print(change.format())
