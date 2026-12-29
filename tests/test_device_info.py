from types import SimpleNamespace

import pytest

from retropod.device_info import (
    DeviceInfoError,
    DeviceSnapshot,
    collect_device_info,
)


def test_reported_target_profile_matches():
    snapshot = DeviceSnapshot(
        product_type="iPod2,1",
        product_version="4.2.1",
        build_version="8C148",
    )
    assert snapshot.matches_reported_target is True


def test_different_device_does_not_match():
    snapshot = DeviceSnapshot(
        product_type="iPod4,1",
        product_version="4.2.1",
        build_version="8C148",
    )
    assert snapshot.matches_reported_target is False


def test_collect_reads_only_allowlisted_keys():
    values = {
        "ProductType": "iPod2,1",
        "ProductVersion": "4.2.1",
        "BuildVersion": "8C148",
    }
    calls = []

    def fake_runner(command, **kwargs):
        calls.append(command)
        return SimpleNamespace(
            returncode=0,
            stdout=values[command[-1]],
            stderr="",
        )

    snapshot = collect_device_info(executable="ideviceinfo", runner=fake_runner)

    assert snapshot.matches_reported_target is True
    assert calls == [
        ["ideviceinfo", "-k", "ProductType"],
        ["ideviceinfo", "-k", "ProductVersion"],
        ["ideviceinfo", "-k", "BuildVersion"],
    ]


def test_collect_fails_closed_on_command_error():
    def fake_runner(command, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr="device not found")

    with pytest.raises(DeviceInfoError):
        collect_device_info(executable="ideviceinfo", runner=fake_runner)
