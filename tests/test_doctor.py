from types import SimpleNamespace

from retropod.doctor import run_doctor


TARGET = {
    "ProductType": "iPod2,1",
    "ProductVersion": "4.2.1",
    "BuildVersion": "8C148",
}

def fake_environment(device_ids="UDID-PRIVATE\n"):
    calls = []

    def which(name):
        return f"/usr/bin/{name}"

    def runner(command, **kwargs):
        calls.append(command)
        if command[-2:] == ["-l"] or command[-1] == "-l":
            return SimpleNamespace(returncode=0, stdout=device_ids, stderr="")
        key = command[-1]
        return SimpleNamespace(returncode=0, stdout=TARGET[key], stderr="")

    return runner, which, calls


def test_doctor_recognizes_target_without_printing_udid():
    runner, which, calls = fake_environment()
    report = run_doctor(runner=runner, which=which, host_system="Linux")

    assert report.device is not None
    assert report.device.matches_reported_target
    assert not report.has_errors
    assert "UDID-PRIVATE" not in str(report.to_dict())
    assert calls[0] == ["/usr/bin/idevice_id", "-l"]
    assert all("UDID-PRIVATE" in call for call in calls[1:])


def test_doctor_does_not_choose_between_multiple_devices():
    runner, which, calls = fake_environment("ONE\nTWO\n")
    report = run_doctor(runner=runner, which=which, host_system="Linux")

    assert report.device is None
    assert any(item.name == "usb-device" and item.status == "warning"
               for item in report.diagnostics)
    assert len(calls) == 1


def test_windows_is_warning_not_claimed_as_supported():
    runner, which, calls = fake_environment(device_ids="")
    report = run_doctor(runner=runner, which=which, host_system="Windows")

    host = next(item for item in report.diagnostics
                if item.name == "legacy-ios-kit-host")
    assert host.status == "warning"
