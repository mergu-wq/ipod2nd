"""Read a small, non-sensitive set of iOS device identity fields.

This module does not pair, jailbreak, mount, write to, or modify the device.
It only invokes ideviceinfo for three explicitly allow-listed keys.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from typing import Callable, Sequence

EXPECTED_PRODUCT_TYPE = "iPod2,1"
EXPECTED_PRODUCT_VERSION = "4.2.1"
EXPECTED_BUILD_VERSION = "8C148"
ALLOWED_KEYS = ("ProductType", "ProductVersion", "BuildVersion")

class DeviceInfoError(RuntimeError):
    """Raised when read-only device information cannot be collected."""

@dataclass(frozen=True)
class DeviceSnapshot:
    product_type: str
    product_version: str
    build_version: str

    @property
    def matches_reported_target(self) -> bool:
        return (
            self.product_type == EXPECTED_PRODUCT_TYPE
            and self.product_version == EXPECTED_PRODUCT_VERSION
            and self.build_version == EXPECTED_BUILD_VERSION
        )

    def to_dict(self) -> dict[str, str | bool]:
        return {
            **asdict(self),
            "matches_reported_target": self.matches_reported_target,
        }

Runner = Callable[..., subprocess.CompletedProcess[str]]

def collect_device_info(
    executable: str | None = None,
    runner: Runner = subprocess.run,
    device_id: str | None = None,
) -> DeviceSnapshot:
    """Read allow-listed keys; optionally target a device without exposing its ID."""
    binary = executable or shutil.which("ideviceinfo")
    if not binary:
        raise DeviceInfoError(
            "ideviceinfo bulunamadı. Bilgisayara libimobiledevice araçlarını kurun."
        )

    values: dict[str, str] = {}
    for key in ALLOWED_KEYS:
        command = [binary]
        if device_id:
            command.extend(["-u", device_id])
        command.extend(["-k", key])
        try:
            result = runner(
                command,
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise DeviceInfoError(f"{key} okunamadı: {exc}") from exc

        if result.returncode != 0:
            detail = (result.stderr or "").strip()
            raise DeviceInfoError(
                f"{key} okunamadı. USB bağlantısını ve eşleştirme durumunu kontrol edin."
                + (f" Ayrıntı: {detail}" if detail else "")
            )

        value = (result.stdout or "").strip()
        if not value:
            raise DeviceInfoError(f"{key} boş döndü; cihaz bilgisi doğrulanamadı.")
        values[key] = value

    return DeviceSnapshot(
        product_type=values["ProductType"],
        product_version=values["ProductVersion"],
        build_version=values["BuildVersion"],
    )

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retropod-info",
        description="Bağlı iPod'un sınırlı ve hassas olmayan kimlik bilgilerini oku.",
    )
    parser.add_argument("--json", action="store_true", help="Sonucu JSON olarak yazdır.")
    return parser

def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        snapshot = collect_device_info()
    except DeviceInfoError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(snapshot.to_dict(), indent=2, ensure_ascii=False))
    else:
        print("RetroPod Lab — salt okunur cihaz kontrolü")
        print(f"ProductType   : {snapshot.product_type}")
        print(f"iOS sürümü    : {snapshot.product_version}")
        print(f"Build         : {snapshot.build_version}")
        print("Hedef profili : " + ("EŞLEŞTİ" if snapshot.matches_reported_target else "EŞLEŞMEDİ"))
        print("Bu işlem cihazda değişiklik yapmadı.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
