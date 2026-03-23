"""Tests for backup_status.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from datetime import datetime, timedelta
from backup_status import (
    BackupJob, BackupJobStatus, BackupReport,
    generate_backup_report, format_itil_alert, get_mock_backup_jobs,
)


def make_job(status=BackupJobStatus.COMPLETED, hours_ago=2, error=""):
    now = datetime.utcnow()
    return BackupJob(
        vm_name="test-vm",
        vault_name="test-vault",
        status=status,
        start_time=now - timedelta(hours=hours_ago, minutes=15),
        end_time=now - timedelta(hours=hours_ago),
        size_gb=50.0,
        error_message=error,
    )


def test_backup_job_duration():
    job = make_job()
    assert abs(job.duration_minutes - 15.0) < 1.0


def test_backup_job_rpo_compliant_within_4hrs():
    job = make_job(hours_ago=2)
    assert job.rpo_compliant is True


def test_backup_job_rpo_non_compliant_beyond_4hrs():
    job = make_job(hours_ago=6)
    assert job.rpo_compliant is False


def test_backup_report_success_rate_100():
    jobs = [make_job() for _ in range(3)]
    report = BackupReport("vault", datetime.utcnow(), jobs)
    assert report.success_rate == 100.0


def test_backup_report_success_rate_partial():
    jobs = [
        make_job(status=BackupJobStatus.COMPLETED),
        make_job(status=BackupJobStatus.COMPLETED),
        make_job(status=BackupJobStatus.FAILED, error="VSS error"),
    ]
    report = BackupReport("vault", datetime.utcnow(), jobs)
    assert abs(report.success_rate - 66.67) < 0.1


def test_backup_report_failed_jobs():
    jobs = [
        make_job(status=BackupJobStatus.COMPLETED),
        make_job(status=BackupJobStatus.FAILED, error="disk error"),
    ]
    report = BackupReport("vault", datetime.utcnow(), jobs)
    assert len(report.failed_jobs) == 1
    assert report.failed_jobs[0].status == BackupJobStatus.FAILED


def test_format_itil_alert_contains_vm_name():
    job = make_job(status=BackupJobStatus.FAILED, error="VSS writer failure")
    alert = format_itil_alert(job)
    assert "test-vm" in alert
    assert "VSS writer failure" in alert
    assert "ITIL" in alert


def test_generate_backup_report_returns_report():
    report = generate_backup_report("test-vault")
    assert report.vault_name == "test-vault"
    assert len(report.jobs) > 0
    assert isinstance(report.success_rate, float)


def test_get_mock_backup_jobs_has_mixed_status():
    jobs = get_mock_backup_jobs("vault")
    statuses = {j.status for j in jobs}
    assert BackupJobStatus.COMPLETED in statuses
    assert BackupJobStatus.FAILED in statuses
