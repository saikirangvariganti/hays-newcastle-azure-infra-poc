"""
backup_status.py — Azure Backup job status checker for ITIL-aligned recovery operations.

Queries Azure Recovery Services Vault backup jobs and generates compliance reports
showing RTO/RPO adherence and failed backup alerts.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class BackupJobStatus(Enum):
    COMPLETED = "Completed"
    FAILED = "Failed"
    IN_PROGRESS = "InProgress"
    WARNING = "CompletedWithWarnings"


@dataclass
class BackupJob:
    vm_name: str
    vault_name: str
    status: BackupJobStatus
    start_time: datetime
    end_time: datetime | None
    size_gb: float = 0.0
    error_message: str = ""

    @property
    def duration_minutes(self) -> float:
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds() / 60
        return 0.0

    @property
    def rpo_compliant(self) -> bool:
        """RPO compliance: backup must be within 4 hours of now."""
        max_age = timedelta(hours=4)
        now = datetime.utcnow()
        reference = self.end_time or self.start_time
        return (now - reference) < max_age


@dataclass
class BackupReport:
    vault_name: str
    report_time: datetime
    jobs: list[BackupJob]

    @property
    def successful_jobs(self) -> list[BackupJob]:
        return [j for j in self.jobs if j.status == BackupJobStatus.COMPLETED]

    @property
    def failed_jobs(self) -> list[BackupJob]:
        return [j for j in self.jobs if j.status == BackupJobStatus.FAILED]

    @property
    def success_rate(self) -> float:
        if not self.jobs:
            return 0.0
        return len(self.successful_jobs) / len(self.jobs) * 100

    @property
    def rpo_compliant_count(self) -> int:
        return sum(1 for j in self.successful_jobs if j.rpo_compliant)


def get_mock_backup_jobs(vault_name: str) -> list[BackupJob]:
    """Return mock backup job data representing a healthy backup estate."""
    now = datetime.utcnow()
    return [
        BackupJob(
            vm_name="web-server-01",
            vault_name=vault_name,
            status=BackupJobStatus.COMPLETED,
            start_time=now - timedelta(hours=2, minutes=15),
            end_time=now - timedelta(hours=2),
            size_gb=45.2,
        ),
        BackupJob(
            vm_name="db-server-01",
            vault_name=vault_name,
            status=BackupJobStatus.COMPLETED,
            start_time=now - timedelta(hours=2, minutes=30),
            end_time=now - timedelta(hours=1, minutes=50),
            size_gb=128.7,
        ),
        BackupJob(
            vm_name="app-server-01",
            vault_name=vault_name,
            status=BackupJobStatus.COMPLETED,
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1, minutes=45),
            size_gb=32.1,
        ),
        BackupJob(
            vm_name="legacy-server-01",
            vault_name=vault_name,
            status=BackupJobStatus.FAILED,
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1, minutes=58),
            error_message="VSS writer failure — Volume Shadow Copy Service error",
        ),
    ]


def generate_backup_report(vault_name: str) -> BackupReport:
    """Generate a backup status report for the given vault."""
    jobs = get_mock_backup_jobs(vault_name)
    return BackupReport(
        vault_name=vault_name,
        report_time=datetime.utcnow(),
        jobs=jobs,
    )


def format_itil_alert(job: BackupJob) -> str:
    """Format a failed backup job as an ITIL-style alert."""
    return (
        f"BACKUP FAILURE ALERT\n"
        f"VM: {job.vm_name}\n"
        f"Vault: {job.vault_name}\n"
        f"Failed at: {job.start_time.strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"Error: {job.error_message}\n"
        f"Action: Investigate VSS writers on {job.vm_name} — run 'vssadmin list writers'\n"
        f"ITIL: Open P2 incident if not resolved within 1 hour"
    )


def print_backup_report(report: BackupReport) -> None:
    print(f"\n{'='*60}")
    print(f"AZURE BACKUP STATUS REPORT — {report.vault_name}")
    print(f"Generated: {report.report_time.strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*60}")
    print(f"Total jobs: {len(report.jobs)}")
    print(f"Successful: {len(report.successful_jobs)}")
    print(f"Failed: {len(report.failed_jobs)}")
    print(f"Success rate: {report.success_rate:.1f}%")
    print(f"RPO compliant (< 4hrs): {report.rpo_compliant_count}/{len(report.successful_jobs)}")

    if report.failed_jobs:
        print(f"\nFAILED BACKUP ALERTS:")
        for job in report.failed_jobs:
            print(f"\n{format_itil_alert(job)}")

    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    report = generate_backup_report("hays-backup-vault")
    print_backup_report(report)
