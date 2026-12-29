from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from retropod.backup import (
    BackupError,
    build_backup_plan,
    create_integrity_manifest,
    execute_backup,
    verify_integrity_manifest,
)
from retropod.device_info import DeviceSnapshot


TARGET = {
    "ProductType": "iPod2,1",
    "ProductVersion": "4.2.1",
    "BuildVersion": "8C148",
}


def fake_host(tmp_path, *, device_ids=("a" * 40) + "\n", target=None):
    calls = []
    values = target or TARGET

    def which(name):
        return str(tmp_path / name)

    def runner(command, **kwargs):
        calls.append(command)
        if command[0].endswith("idevice_id"):
            return SimpleNamespace(returncode=0, stdout=device_ids, stderr="")
        if command[0].endswith("ideviceinfo"):
            return SimpleNamespace(returncode=0, stdout=values[command[-1]], stderr="")
        if command[0].endswith("idevicebackup2"):
            destination = Path(command[-1])
            destination.mkdir(parents=True, exist_ok=True)
            (destination / "Manifest.plist").write_bytes(b"fake-backup-manifest")
            (destination / "snapshot.dat").write_bytes(b"fake-device-data")
            return SimpleNamespace(returncode=0, stdout="Backup completed", stderr="")
        raise AssertionError(f"Unexpected command: {command}")

    return runner, which, calls


def test_backup_plan_is_dry_preflight_and_redacts_udid(tmp_path):
    runner, which, calls = fake_host(tmp_path)
    destination = tmp_path / "ipod-backup"
    plan = build_backup_plan(
        destination,
        runner=runner,
        which=which,
        host_system="Linux",
    )

    assert plan.device.matches_reported_target
    assert plan.command[-3:] == ("backup", "--full", str(destination))
    assert ("a" * 40) not in plan.display_command
    assert ("a" * 40) not in str(plan)
    assert not destination.exists()
    assert len(calls) == 4  # enumerate + three allow-listed identity reads


def test_backup_plan_refuses_multiple_devices(tmp_path):
    runner, which, calls = fake_host(tmp_path, device_ids=("1" * 40) + "\n" + ("2" * 40) + "\n")
    with pytest.raises(BackupError, match="exactly one"):
        build_backup_plan(tmp_path / "backup", runner=runner, which=which, host_system="Linux")
    assert len(calls) == 1


def test_backup_plan_refuses_wrong_device_profile(tmp_path):
    wrong = dict(TARGET)
    wrong["ProductType"] = "iPod4,1"
    runner, which, calls = fake_host(tmp_path, target=wrong)
    with pytest.raises(BackupError, match="does not match"):
        build_backup_plan(tmp_path / "backup", runner=runner, which=which, host_system="Linux")
    assert not any(call[0].endswith("idevicebackup2") for call in calls)


def test_backup_plan_refuses_nonempty_destination(tmp_path):
    destination = tmp_path / "backup"
    destination.mkdir()
    (destination / "keep.txt").write_text("keep", encoding="utf-8")
    runner, which, _ = fake_host(tmp_path)
    with pytest.raises(BackupError, match="not empty"):
        build_backup_plan(destination, runner=runner, which=which, host_system="Linux")


def test_execute_backup_requires_exact_confirmation(tmp_path):
    runner, which, calls = fake_host(tmp_path)
    destination = tmp_path / "backup"
    plan = build_backup_plan(destination, runner=runner, which=which, host_system="Linux")

    with pytest.raises(BackupError, match="Confirmation"):
        execute_backup(plan, runner=runner, confirmation=lambda _: "yes")

    assert not destination.exists()
    assert not any(call[0].endswith("idevicebackup2") for call in calls)


def test_execute_backup_creates_hash_manifest_and_verify_passes(tmp_path):
    runner, which, _ = fake_host(tmp_path)
    destination = tmp_path / "backup"
    plan = build_backup_plan(destination, runner=runner, which=which, host_system="Linux")

    result = execute_backup(
        plan,
        runner=runner,
        confirmation=lambda _: "BACKUP iPod2,1",
    )

    assert result.file_count == 2
    assert Path(result.manifest).is_file()
    assert verify_integrity_manifest(destination).total_bytes == len(b"fake-backup-manifest") + len(b"fake-device-data")


def test_verify_detects_changed_backup_file(tmp_path):
    runner, which, _ = fake_host(tmp_path)
    destination = tmp_path / "backup"
    plan = build_backup_plan(destination, runner=runner, which=which, host_system="Linux")
    execute_backup(plan, runner=runner, confirmation=lambda _: "BACKUP iPod2,1")

    (destination / "snapshot.dat").write_bytes(b"changed")
    with pytest.raises(BackupError, match="integrity check failed"):
        verify_integrity_manifest(destination)


def test_manifest_uses_fixed_utc_timestamp_and_does_not_modify_backup(tmp_path):
    destination = tmp_path / "backup"
    destination.mkdir()
    original = destination / "track.dat"
    original.write_bytes(b"original")
    snapshot = DeviceSnapshot("iPod2,1", "4.2.1", "8C148")

    result = create_integrity_manifest(
        destination,
        device=snapshot,
        now=datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc),
    )

    assert original.read_bytes() == b"original"
    assert Path(result.manifest).parent == destination.parent
    assert "2026-12-29T12:00:00Z" in Path(result.manifest).read_text(encoding="utf-8")


def test_manifest_refuses_symbolic_links(tmp_path):
    destination = tmp_path / "backup"
    destination.mkdir()
    external = tmp_path / "external.txt"
    external.write_text("private", encoding="utf-8")
    (destination / "link.txt").symlink_to(external)

    with pytest.raises(BackupError, match="Symbolic link"):
        create_integrity_manifest(
            destination,
            device=DeviceSnapshot("iPod2,1", "4.2.1", "8C148"),
        )
