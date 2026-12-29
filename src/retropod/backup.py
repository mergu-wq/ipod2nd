"""Guarded computer backup orchestration and integrity manifests.

The only device-side operation implemented here is a full backup read via
idevicebackup2. No restore, erase, encryption toggle, or firmware command exists.
Backups are opt-in: the CLI only prints a plan unless --execute is supplied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Sequence

from retropod.device_info import (
    EXPECTED_BUILD_VERSION,
    EXPECTED_PRODUCT_TYPE,
    EXPECTED_PRODUCT_VERSION,
    DeviceInfoError,
    DeviceSnapshot,
    collect_device_info,
)

Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]
_CONFIRMATION = "BACKUP iPod2,1"
_MANIFEST_SUFFIX = ".retropod-manifest.json"
_CHUNK_SIZE = 1024 * 1024


class BackupError(RuntimeError):
    """Raised when a backup cannot safely be planned, run, or verified."""


@dataclass(frozen=True)
class BackupPlan:
    destination: str
    available_bytes: int
    device: DeviceSnapshot
    command: tuple[str, ...] = field(repr=False)

    @property
    def display_command(self) -> str:
        # Never reveal a device UDID in terminal output or generated reports.
        parts = list(self.command)
        if "-u" in parts:
            index = parts.index("-u")
            if index + 1 < len(parts):
                parts[index + 1] = "<redacted>"
        return " ".join(_quote(part) for part in parts)


@dataclass(frozen=True)
class BackupResult:
    destination: str
    manifest: str
    file_count: int
    total_bytes: int


def _quote(value: str) -> str:
    if not value or any(char.isspace() for char in value) or '"' in value:
        return '"' + value.replace('"', '\\"') + '"'
    return value


def manifest_path(backup_directory: Path) -> Path:
    return backup_directory.with_name(backup_directory.name + _MANIFEST_SUFFIX)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def _inventory_files(root: Path) -> list[dict[str, object]]:
    if root.is_symlink():
        raise BackupError("Backup directory cannot be a symbolic link.")
    if not root.is_dir():
        raise BackupError("Backup directory does not exist or is not a directory.")

    records: list[dict[str, object]] = []
    for current, directories, filenames in os.walk(root, followlinks=False):
        current_path = Path(current)
        for directory in list(directories):
            candidate = current_path / directory
            if candidate.is_symlink():
                raise BackupError(f"Symbolic link found in backup: {candidate.relative_to(root)}")
        for filename in filenames:
            candidate = current_path / filename
            if candidate.is_symlink():
                raise BackupError(f"Symbolic link found in backup: {candidate.relative_to(root)}")
            if not candidate.is_file():
                raise BackupError(f"Unsupported non-regular file in backup: {candidate.relative_to(root)}")
            relative = candidate.relative_to(root).as_posix()
            records.append({
                "path": relative,
                "size_bytes": candidate.stat().st_size,
                "sha256": _hash_file(candidate),
            })

    records.sort(key=lambda item: str(item["path"]))
    return records


def create_integrity_manifest(
    backup_directory: str | Path,
    *,
    device: DeviceSnapshot,
    tool_name: str = "idevicebackup2",
    now: datetime | None = None,
) -> BackupResult:
    """Write a sidecar integrity manifest without modifying backup contents."""
    supplied_root = Path(backup_directory).expanduser()
    if supplied_root.is_symlink():
        raise BackupError("Backup directory cannot be a symbolic link.")
    root = supplied_root.resolve()
    sidecar = manifest_path(root)
    if sidecar.exists():
        raise BackupError(f"Integrity manifest already exists: {sidecar}")

    files = _inventory_files(root)
    if not files:
        raise BackupError("Backup directory is empty; no integrity manifest was created.")

    total_bytes = sum(int(item["size_bytes"]) for item in files)
    timestamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    payload = {
        "schema_version": 1,
        "created_at_utc": timestamp.isoformat().replace("+00:00", "Z"),
        "tool": tool_name,
        "backup_directory": root.name,
        "device_profile": {
            "product_type": device.product_type,
            "product_version": device.product_version,
            "build_version": device.build_version,
        },
        "file_count": len(files),
        "total_bytes": total_bytes,
        "files": files,
        "integrity_note": (
            "SHA-256 inventory detects later file changes; it does not prove "
            "that the backup is restorable or contains every kind of device content."
        ),
    }

    sidecar.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=sidecar.parent,
        prefix=sidecar.name + ".",
        suffix=".tmp",
        delete=False,
    ) as temporary:
        temporary_path = Path(temporary.name)
        json.dump(payload, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        temporary.flush()

    temporary_path.replace(sidecar)
    return BackupResult(
        destination=str(root),
        manifest=str(sidecar),
        file_count=len(files),
        total_bytes=total_bytes,
    )


def verify_integrity_manifest(backup_directory: str | Path) -> BackupResult:
    """Verify that all files still match the backup's sidecar SHA-256 inventory."""
    supplied_root = Path(backup_directory).expanduser()
    if supplied_root.is_symlink():
        raise BackupError("Backup directory cannot be a symbolic link.")
    root = supplied_root.resolve()
    sidecar = manifest_path(root)
    if not sidecar.is_file():
        raise BackupError(f"Integrity manifest not found: {sidecar}")

    try:
        payload = json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BackupError(f"Could not read integrity manifest: {exc}") from exc

    if payload.get("schema_version") != 1:
        raise BackupError("Unsupported integrity manifest schema.")
    records = payload.get("files")
    if not isinstance(records, list) or not all(isinstance(item, dict) for item in records):
        raise BackupError("Integrity manifest has no valid file inventory.")

    current = _inventory_files(root)
    expected = sorted(records, key=lambda item: str(item.get("path", "")))
    if current != expected:
        raise BackupError(
            "Backup integrity check failed: files were added, removed, renamed, or changed."
        )

    total_bytes = sum(int(item["size_bytes"]) for item in current)
    if payload.get("file_count") != len(current) or payload.get("total_bytes") != total_bytes:
        raise BackupError("Backup integrity check failed: inventory totals do not match.")

    return BackupResult(
        destination=str(root),
        manifest=str(sidecar),
        file_count=len(current),
        total_bytes=total_bytes,
    )


def _run(
    command: list[str],
    runner: Runner,
    *,
    timeout: int | None = 10,
) -> subprocess.CompletedProcess[str]:
    kwargs = {
        "capture_output": True,
        "text": True,
        "check": False,
    }
    if timeout is not None:
        kwargs["timeout"] = timeout
    try:
        return runner(command, **kwargs)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BackupError(f"Could not run {Path(command[0]).name}: {exc}") from exc


def build_backup_plan(
    destination: str | Path,
    *,
    runner: Runner = subprocess.run,
    which: Which = shutil.which,
    host_system: str | None = None,
) -> BackupPlan:
    """Preflight a full backup; this function does not create files or start backup."""
    system = host_system or platform.system()
    if system not in ("Linux", "Darwin"):
        raise BackupError(
            "Legacy-iOS-Kit host workflow is supported on Linux/macOS. "
            "Run this backup preflight from Linux Mint or macOS."
        )

    required = ("idevice_id", "ideviceinfo", "idevicebackup2")
    paths = {name: which(name) for name in required}
    missing = [name for name, path in paths.items() if not path]
    if missing:
        raise BackupError(
            "Missing libimobiledevice tools: " + ", ".join(missing)
            + ". Install the host utilities first."
        )

    listing = _run([str(paths["idevice_id"]), "-l"], runner)
    if listing.returncode != 0:
        raise BackupError("Could not enumerate USB-connected iOS devices.")
    device_ids = [line.strip() for line in (listing.stdout or "").splitlines() if line.strip()]
    if len(device_ids) != 1:
        raise BackupError(
            f"Expected exactly one paired iOS device; detected {len(device_ids)}. "
            "Disconnect other Apple devices and retry."
        )

    if not re.fullmatch(r"[0-9A-Fa-f]{40}", device_ids[0]):
        raise BackupError("The connected device identifier is not a valid 40-character iOS UDID.")

    try:
        device = collect_device_info(
            executable=str(paths["ideviceinfo"]),
            runner=runner,
            device_id=device_ids[0],
        )
    except DeviceInfoError as exc:
        raise BackupError(str(exc)) from exc

    if not (
        device.product_type == EXPECTED_PRODUCT_TYPE
        and device.product_version == EXPECTED_PRODUCT_VERSION
        and device.build_version == EXPECTED_BUILD_VERSION
    ):
        raise BackupError(
            "Connected device does not match the expected iPod2,1 / iOS 4.2.1 / 8C148 profile. "
            "No backup command was started."
        )

    root = Path(destination).expanduser()
    if root.is_symlink():
        raise BackupError("Backup destination cannot be a symbolic link.")
    if not root.is_absolute():
        root = Path.cwd() / root
    root = root.resolve(strict=False)

    if root == Path(root.anchor) or root == Path.home().resolve():
        raise BackupError("Choose a dedicated backup folder, not a filesystem or home root.")
    if root.is_symlink():
        raise BackupError("Backup destination cannot be a symbolic link.")
    if not root.parent.is_dir():
        raise BackupError("The parent folder for the backup destination must already exist.")
    if root.exists():
        if not root.is_dir():
            raise BackupError("Backup destination exists and is not a directory.")
        if any(root.iterdir()):
            raise BackupError("Backup destination already exists and is not empty.")
    if manifest_path(root).exists():
        raise BackupError("A previous integrity manifest already exists for this destination.")

    available = shutil.disk_usage(root.parent).free
    command = (
        str(paths["idevicebackup2"]),
        "-u",
        device_ids[0],
        "backup",
        "--full",
        str(root),
    )
    return BackupPlan(
        destination=str(root),
        available_bytes=available,
        device=device,
        command=command,
    )


def execute_backup(
    plan: BackupPlan,
    *,
    runner: Runner = subprocess.run,
    confirmation: Callable[[str], str] = input,
) -> BackupResult:
    """Run the one permitted device action after an explicit typed confirmation."""
    if Path(plan.command[0]).name != "idevicebackup2" or len(plan.command) != 6:
        raise BackupError("Backup plan contains an unexpected executable or argument count.")
    if plan.command[1] != "-u" or plan.command[3:5] != ("backup", "--full"):
        raise BackupError("Only the fixed full-backup command is permitted.")
    if Path(plan.command[5]).resolve() != Path(plan.destination).resolve():
        raise BackupError("Backup command destination does not match the approved destination.")
    if not (
        plan.device.product_type == EXPECTED_PRODUCT_TYPE
        and plan.device.product_version == EXPECTED_PRODUCT_VERSION
        and plan.device.build_version == EXPECTED_BUILD_VERSION
    ):
        raise BackupError("Backup plan device profile is not the expected iPod touch 2 profile.")
    if confirmation(
        f"To start a full computer backup of {plan.device.product_type}, "
        f"type exactly '{_CONFIRMATION}': "
    ) != _CONFIRMATION:
        raise BackupError("Confirmation did not match; no backup was started.")

    root = Path(plan.destination)
    if root.is_symlink():
        raise BackupError("Backup destination became a symbolic link after preflight.")
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise BackupError("Backup destination changed after preflight; refusing to overwrite.")
    if manifest_path(root).exists():
        raise BackupError("Integrity manifest appeared after preflight; refusing to overwrite.")

    root.mkdir(parents=False, exist_ok=True)
    result = _run(list(plan.command), runner, timeout=None)
    if result.returncode != 0:
        # Preserve the partial directory for inspection; never call it a completed backup.
        raise BackupError(
            "Backup command failed. The destination may contain an incomplete backup; "
            "do not use it for restore. Review the tool output and keep the partial folder."
        )

    try:
        return create_integrity_manifest(root, device=plan.device)
    except BackupError as exc:
        raise BackupError(
            "The backup command returned success, but its contents could not be validated. "
            f"No success manifest was created. Details: {exc}"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retropod-backup",
        description="Plan, create, and verify an iPod computer backup."
    )
    subparsers = parser.add_subparsers(dest="action", required=True)

    create = subparsers.add_parser("create", help="Preflight a full backup; dry-run by default.")
    create.add_argument("destination", help="New or empty backup folder on the computer.")
    create.add_argument(
        "--execute",
        action="store_true",
        help="Actually start the full backup after a second typed confirmation."
    )

    verify = subparsers.add_parser("verify", help="Verify a previously created integrity manifest.")
    verify.add_argument("destination", help="Backup folder to verify.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.action == "create":
            plan = build_backup_plan(args.destination)
            print(f"Target: {plan.device.product_type} / "
                  f"iOS {plan.device.product_version} ({plan.device.build_version})")
            print(f"Destination: {plan.destination}")
            print(f"Free space: {plan.available_bytes:,} bytes")
            print(f"Planned command: {plan.display_command}")
            print("Backup mode: full computer backup. No restore/erase command is available here.")
            if not args.execute:
                print("DRY RUN: no backup was started and no folder was created.")
                print("Add --execute to proceed; the tool will ask for a typed confirmation.")
                return 0
            result = execute_backup(plan)
            print("Backup command completed and the local SHA-256 inventory was written.")
            print(f"Files: {result.file_count:,}")
            print(f"Data: {result.total_bytes:,} bytes")
            print(f"Integrity manifest: {result.manifest}")
            print("Note: an integrity manifest is not proof that every device content type was backed up.")
            return 0

        result = verify_integrity_manifest(args.destination)
        print("Backup files match the stored SHA-256 inventory.")
        print(f"Files: {result.file_count:,}")
        print(f"Data: {result.total_bytes:,} bytes")
        print(f"Manifest: {result.manifest}")
        return 0
    except BackupError as exc:
        print(f"Backup error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
