"""Read-only host and USB diagnostics for RetroPod Lab.

No pairing, mounting, jailbreak, filesystem write, or restore operation is
performed. UDIDs are used internally for targeted reads but never displayed.
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from typing import Callable, Sequence

from retropod.device_info import (
    DeviceInfoError,
    DeviceSnapshot,
    collect_device_info,
)

Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]

@dataclass(frozen=True)
class Diagnostic:
    name: str
    status: str
    detail: str

@dataclass(frozen=True)
class DoctorReport:
    host: str
    diagnostics: tuple[Diagnostic, ...]
    device: DeviceSnapshot | None

    @property
    def has_errors(self) -> bool:
        return any(item.status == "error" for item in self.diagnostics)

    def to_dict(self) -> dict:
        return {
            "host": self.host,
            "diagnostics": [asdict(item) for item in self.diagnostics],
            "device": self.device.to_dict() if self.device else None,
            "has_errors": self.has_errors,
        }


def _run(
    command: list[str],
    runner: Runner,
    *,
    timeout: int = 10,
) -> subprocess.CompletedProcess[str]:
    try:
        return runner(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise DeviceInfoError(str(exc)) from exc


def run_doctor(
    *,
    runner: Runner = subprocess.run,
    which: Which = shutil.which,
    host_system: str | None = None,
) -> DoctorReport:
    """Check host tools and, when exactly one is connected, read device identity."""
    system = host_system or platform.system()
    diagnostics: list[Diagnostic] = []
    device: DeviceSnapshot | None = None

    if system in ("Linux", "Darwin"):
        diagnostics.append(Diagnostic(
            "legacy-ios-kit-host", "ok",
            f"{system} is a supported host family for Legacy-iOS-Kit."
        ))
    elif system == "Windows":
        diagnostics.append(Diagnostic(
            "legacy-ios-kit-host", "warning",
            "Windows is not a supported native host for Legacy-iOS-Kit. "
            "Use Linux/macOS (for example, a Linux Mint live USB) for that stage."
        ))
    else:
        diagnostics.append(Diagnostic(
            "legacy-ios-kit-host", "warning",
            f"Host platform {system} is not listed as supported by Legacy-iOS-Kit."
        ))

    required = ("idevice_id", "ideviceinfo")
    paths = {name: which(name) for name in required}
    for name, path in paths.items():
        diagnostics.append(Diagnostic(
            f"tool:{name}",
            "ok" if path else "error",
            f"Found at {path}" if path else
            f"{name} was not found. Install libimobiledevice utilities on the computer."
        ))

    if not all(paths.values()):
        return DoctorReport(system, tuple(diagnostics), None)

    try:
        listing = _run([paths["idevice_id"], "-l"], runner)
    except DeviceInfoError as exc:
        diagnostics.append(Diagnostic("usb-enumeration", "error", str(exc)))
        return DoctorReport(system, tuple(diagnostics), None)

    if listing.returncode != 0:
        detail = (listing.stderr or "").strip()
        diagnostics.append(Diagnostic(
            "usb-enumeration", "error",
            "Could not enumerate paired USB devices."
            + (f" {detail}" if detail else "")
        ))
        return DoctorReport(system, tuple(diagnostics), None)

    device_ids = [line.strip() for line in (listing.stdout or "").splitlines() if line.strip()]
    if not device_ids:
        diagnostics.append(Diagnostic(
            "usb-device", "warning",
            "No paired iOS device was detected. Check the 30-pin cable, USB port, "
            "device lock state, and host pairing/trust."
        ))
        return DoctorReport(system, tuple(diagnostics), None)

    if len(device_ids) > 1:
        diagnostics.append(Diagnostic(
            "usb-device", "warning",
            f"{len(device_ids)} devices were detected. No device was selected "
            "automatically; disconnect others before running this safe first check."
        ))
        return DoctorReport(system, tuple(diagnostics), None)

    diagnostics.append(Diagnostic(
        "usb-device", "ok", "Exactly one paired iOS device was detected."
    ))

    try:
        device = collect_device_info(
            executable=paths["ideviceinfo"],
            runner=runner,
            device_id=device_ids[0],
        )
    except DeviceInfoError as exc:
        diagnostics.append(Diagnostic("device-identity", "error", str(exc)))
        return DoctorReport(system, tuple(diagnostics), None)

    if device.matches_reported_target:
        diagnostics.append(Diagnostic(
            "device-profile", "ok",
            "Connected device matches the reported iPod2,1 / iOS 4.2.1 / 8C148 profile."
        ))
    else:
        diagnostics.append(Diagnostic(
            "device-profile", "warning",
            "Connected device differs from the reported target profile. "
            "No modification will be attempted."
        ))

    diagnostics.append(Diagnostic(
        "write-safety", "ok",
        "This diagnostic is read-only: it does not jailbreak, pair, mount, restore, "
        "erase, or write files to the device."
    ))
    return DoctorReport(system, tuple(diagnostics), device)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retropod-doctor",
        description="Run safe, read-only host and iPod USB checks."
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run_doctor()
    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print("RetroPod Lab — Doctor (read-only)")
        print(f"Host: {report.host}")
        for item in report.diagnostics:
            print(f"[{item.status.upper()}] {item.name}: {item.detail}")
        if report.device:
            print(f"ProductType: {report.device.product_type}")
            print(f"iOS: {report.device.product_version} ({report.device.build_version})")
        print("No device modifications were performed.")
    return 1 if report.has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
