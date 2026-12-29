"""Read-only export of the iPod media directory through ifuse.

The exporter mounts only the normal AFC media chroot with FUSE's read-only
option. It never requests AFC2/root access and never writes to the device.
"""
from __future__ import annotations

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Sequence

from retropod.backup import (
    BackupError,
    BackupResult,
    create_integrity_manifest,
    verify_integrity_manifest,
)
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
MountChecker = Callable[[str | Path], bool]
_CONFIRMATION = "EXPORT MUSIC iPod2,1"


class MusicExportError(RuntimeError):
    """Raised when a read-only media export cannot safely run."""


@dataclass(frozen=True)
class MusicExportPlan:
    destination: str
    available_bytes: int
    device: DeviceSnapshot
    ifuse_path: str
    unmount_path: str
    ifuse_version: str
    device_id: str = field(repr=False)

    @property
    def display_command(self) -> str:
        return (
            f"{Path(self.ifuse_path).name} <temporary-mountpoint> "
            "--udid <redacted> -o ro"
        )


def _run(
    command: list[str],
    runner: Runner,
    *,
    timeout: int | None = 30,
) -> subprocess.CompletedProcess[str]:
    kwargs = {"capture_output": True, "text": True, "check": False}
    if timeout is not None:
        kwargs["timeout"] = timeout
    try:
        return runner(command, **kwargs)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MusicExportError(f"Could not run {Path(command[0]).name}: {exc}") from exc


def _safe_destination(destination: str | Path) -> Path:
    root = Path(destination).expanduser()
    if root.is_symlink():
        raise MusicExportError("Export destination cannot be a symbolic link.")
    if not root.is_absolute():
        root = Path.cwd() / root
    root = root.resolve(strict=False)

    if root == Path(root.anchor) or root == Path.home().resolve():
        raise MusicExportError("Choose a dedicated export folder, not a filesystem or home root.")
    if not root.parent.is_dir():
        raise MusicExportError("The parent folder for the export destination must already exist.")
    if root.exists():
        if not root.is_dir():
            raise MusicExportError("Export destination exists and is not a directory.")
        if any(root.iterdir()):
            raise MusicExportError("Export destination already exists and is not empty.")
    return root


def build_music_export_plan(
    destination: str | Path,
    *,
    runner: Runner = subprocess.run,
    which: Which = shutil.which,
    host_system: str | None = None,
) -> MusicExportPlan:
    """Preflight an export without mounting the device or creating any files."""
    system = host_system or platform.system()
    if system not in ("Linux", "Darwin"):
        raise MusicExportError("ifuse export is supported on Linux/macOS, not this host platform.")

    required = ("idevice_id", "ideviceinfo", "ifuse")
    paths = {name: which(name) for name in required}
    missing = [name for name, path in paths.items() if not path]
    if missing:
        raise MusicExportError(
            "Missing host tools: " + ", ".join(missing)
            + ". Install libimobiledevice and ifuse on the computer."
        )

    unmount_name = "umount" if system == "Darwin" else ( "fusermount3" if which("fusermount3") else "fusermount" )
    unmount_path = which(unmount_name)
    if not unmount_path:
        raise MusicExportError(f"Unmount utility '{unmount_name}' was not found.")

    version_result = _run([str(paths["ifuse"]), "-V"], runner)
    version_text = ((version_result.stdout or "") + " " + (version_result.stderr or "")).strip()
    if version_result.returncode != 0:
        raise MusicExportError("Could not read the installed ifuse version.")
    match = re.search(r"\b(\d+)\.(\d+)\.(\d+)\b", version_text)
    if not match:
        raise MusicExportError("Could not identify the ifuse version; refusing an unverified mount tool.")
    version_tuple = tuple(int(part) for part in match.groups())
    if version_tuple < (1, 2, 1):
        if version_tuple == (1, 2, 0):
            raise MusicExportError(
                "ifuse 1.2.0 has an upstream data-corruption bug. Install 1.2.1 or later."
            )
        raise MusicExportError(
            f"ifuse {match.group(0)} is older than the validated minimum 1.2.1. "
            "Install ifuse 1.2.1 or later."
        )

    listing = _run([str(paths["idevice_id"]), "-l"], runner)
    if listing.returncode != 0:
        raise MusicExportError("Could not enumerate USB-connected iOS devices.")
    device_ids = [line.strip() for line in (listing.stdout or "").splitlines() if line.strip()]
    if len(device_ids) != 1:
        raise MusicExportError(
            f"Expected exactly one paired iOS device; detected {len(device_ids)}. "
            "Disconnect other Apple devices and retry."
        )
    device_id = device_ids[0]
    if not re.fullmatch(r"[0-9A-Fa-f]{40}", device_id):
        raise MusicExportError("The connected device identifier is not a valid 40-character iOS UDID.")

    try:
        device = collect_device_info(
            executable=str(paths["ideviceinfo"]),
            runner=runner,
            device_id=device_id,
        )
    except DeviceInfoError as exc:
        raise MusicExportError(str(exc)) from exc

    if not (
        device.product_type == EXPECTED_PRODUCT_TYPE
        and device.product_version == EXPECTED_PRODUCT_VERSION
        and device.build_version == EXPECTED_BUILD_VERSION
    ):
        raise MusicExportError(
            "Connected device does not match the expected iPod2,1 / iOS 4.2.1 / 8C148 profile. "
            "No mount was started."
        )

    root = _safe_destination(destination)
    available = shutil.disk_usage(root.parent).free
    return MusicExportPlan(
        destination=str(root),
        available_bytes=available,
        device=device,
        ifuse_path=str(paths["ifuse"]),
        unmount_path=str(unmount_path),
        ifuse_version=match.group(0),
        device_id=device_id,
    )


def _copy_regular_tree(source: Path, destination: Path) -> tuple[int, int]:
    if source.is_symlink() or not source.is_dir():
        raise MusicExportError("Mounted iTunes_Control directory is missing or unsafe.")

    copied_files = 0
    copied_bytes = 0
    destination.mkdir(parents=True, exist_ok=False)

    for current, directories, filenames in os.walk(source, followlinks=False):
        current_path = Path(current)
        relative = current_path.relative_to(source)
        target_dir = destination / relative
        for directory in list(directories):
            candidate = current_path / directory
            if candidate.is_symlink():
                raise MusicExportError(
                    f"Symbolic link found in media library: {candidate.relative_to(source)}"
                )
            (target_dir / directory).mkdir(exist_ok=True)

        for filename in filenames:
            candidate = current_path / filename
            if candidate.is_symlink():
                raise MusicExportError(
                    f"Symbolic link found in media library: {candidate.relative_to(source)}"
                )
            if not candidate.is_file():
                raise MusicExportError(
                    f"Unsupported file type in media library: {candidate.relative_to(source)}"
                )
            target = target_dir / filename
            shutil.copy2(candidate, target)
            copied_files += 1
            copied_bytes += target.stat().st_size

    if copied_files == 0:
        raise MusicExportError("The iPod's iTunes_Control folder contains no regular files.")
    return copied_files, copied_bytes


def execute_music_export(
    plan: MusicExportPlan,
    *,
    runner: Runner = subprocess.run,
    confirmation: Callable[[str], str] = input,
    mount_checker: MountChecker = os.path.ismount,
    temp_dir_factory: Callable[..., str] = tempfile.mkdtemp,
    cleanup: Callable[[str], None] = shutil.rmtree,
) -> BackupResult:
    """Mount the standard media AFC chroot read-only and copy iTunes_Control."""
    if Path(plan.ifuse_path).name != "ifuse":
        raise MusicExportError("Unexpected mount executable.")
    if Path(plan.destination).is_symlink():
        raise MusicExportError("Export destination became a symbolic link after preflight.")
    if not (
        plan.device.product_type == EXPECTED_PRODUCT_TYPE
        and plan.device.product_version == EXPECTED_PRODUCT_VERSION
        and plan.device.build_version == EXPECTED_BUILD_VERSION
    ):
        raise MusicExportError("Export plan device profile is not the expected iPod touch 2 profile.")

    if confirmation(
        f"Copy the iPod's media library to the computer? Type exactly '{_CONFIRMATION}': "
    ) != _CONFIRMATION:
        raise MusicExportError("Confirmation did not match; no media mount was started.")

    root = Path(plan.destination)
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise MusicExportError("Export destination changed after preflight; refusing to overwrite.")
    if root.parent != root.parent.resolve() or not root.parent.is_dir():
        raise MusicExportError("Export destination parent changed after preflight.")

    mount_path = Path(temp_dir_factory(prefix="retropod-ifuse-"))
    mounted = False
    export_error: Exception | None = None
    unmount_error: Exception | None = None

    try:
        mount_command = [
            plan.ifuse_path,
            str(mount_path),
            "--udid",
            plan.device_id,
            "-o",
            "ro",
        ]
        result = _run(mount_command, runner, timeout=45)
        if result.returncode != 0:
            raise MusicExportError("ifuse could not mount the iPod media directory read-only.")
        mounted = bool(mount_checker(mount_path))
        if not mounted:
            raise MusicExportError("ifuse returned success but the mount point is not mounted.")

        source = mount_path / "iTunes_Control"
        music_dir = source / "Music"
        if not music_dir.is_dir():
            raise MusicExportError(
                "The mounted media directory does not contain iTunes_Control/Music. "
                "No files were exported; keep the iPod unchanged for further inspection."
            )

        root.mkdir(parents=False, exist_ok=True)
        target = root / "iTunes_Control"
        _copy_regular_tree(source, target)

    except Exception as exc:
        export_error = exc

    finally:
        still_mounted = bool(mount_checker(mount_path))
        if still_mounted:
            unmount_command = (
                [plan.unmount_path, "-u", str(mount_path)]
                if Path(plan.unmount_path).name.startswith("fusermount")
                else [plan.unmount_path, str(mount_path)]
            )
            try:
                unmount_result = _run(unmount_command, runner, timeout=30)
                if unmount_result.returncode != 0 and mount_checker(mount_path):
                    unmount_error = MusicExportError(
                        "The read-only ifuse mount could not be released. "
                        f"Mount point left in place for manual unmount: {mount_path}"
                    )
            except MusicExportError as exc:
                if mount_checker(mount_path):
                    unmount_error = MusicExportError(
                        f"{exc}. Mount point left in place for manual unmount: {mount_path}"
                    )

        if not mount_checker(mount_path):
            cleanup(str(mount_path))

    if unmount_error:
        raise unmount_error
    if export_error:
        raise MusicExportError(
            f"Media export did not complete. Any partial computer copy was preserved: {export_error}"
        ) from export_error

    try:
        return create_integrity_manifest(
            root,
            device=plan.device,
            tool_name=f"ifuse-{plan.ifuse_version}-read-only-media-export",
        )
    except BackupError as exc:
        raise MusicExportError(
            "Media files were copied, but the integrity manifest could not be created. "
            f"The copied folder was preserved: {exc}"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retropod-music",
        description="Read-only export of synced iPod music to the computer."
    )
    subparsers = parser.add_subparsers(dest="action", required=True)

    export = subparsers.add_parser("export", help="Preflight media export; dry-run by default.")
    export.add_argument("destination", help="New or empty folder on the computer.")
    export.add_argument("--execute", action="store_true", help="Mount read-only and copy after confirmation.")

    verify = subparsers.add_parser("verify", help="Verify a previous media export.")
    verify.add_argument("destination", help="Export folder to verify.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.action == "export":
            plan = build_music_export_plan(args.destination)
            print(f"Target: {plan.device.product_type} / "
                  f"iOS {plan.device.product_version} ({plan.device.build_version})")
            print(f"ifuse version: {plan.ifuse_version}")
            print(f"Destination: {plan.destination}")
            print(f"Free space: {plan.available_bytes:,} bytes")
            print(f"Planned mount: {plan.display_command}")
            print("Mount access: standard media AFC chroot only; FUSE read-only option enabled.")
            print("No --root/AFC2 access is used.")
            if not args.execute:
                print("DRY RUN: no mount was started and no files were copied.")
                print("Add --execute to proceed; the tool will ask for a typed confirmation.")
                return 0
            result = execute_music_export(plan)
            print("Read-only media export completed.")
            print(f"Files: {result.file_count:,}")
            print(f"Data: {result.total_bytes:,} bytes")
            print(f"Integrity manifest: {result.manifest}")
            print("Original song names may be stored in the copied iTunes database; filenames can be opaque.")
            return 0

        result = verify_integrity_manifest(args.destination)
        print("Export files match the stored SHA-256 inventory.")
        print(f"Files: {result.file_count:,}")
        print(f"Data: {result.total_bytes:,} bytes")
        print(f"Manifest: {result.manifest}")
        return 0
    except (MusicExportError, BackupError) as exc:
        print(f"Music export error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
