from pathlib import Path
from types import SimpleNamespace

import pytest

from retropod.music_export import (
    MusicExportError,
    build_music_export_plan,
    execute_music_export,
)
from retropod.device_info import DeviceSnapshot


TARGET = {
    "ProductType": "iPod2,1",
    "ProductVersion": "4.2.1",
    "BuildVersion": "8C148",
}
VALID_UDID = "a" * 40


def fake_host(tmp_path, *, version="ifuse 1.2.1", device_ids=VALID_UDID + "\n", target=None):
    calls = []
    values = target or TARGET
    mounted = {"value": False}

    def which(name):
        mapping = {
            "idevice_id": str(tmp_path / "idevice_id"),
            "ideviceinfo": str(tmp_path / "ideviceinfo"),
            "ifuse": str(tmp_path / "ifuse"),
            "fusermount3": str(tmp_path / "fusermount3"),
            "fusermount": None,
            "umount": None,
        }
        return mapping.get(name)

    def runner(command, **kwargs):
        calls.append(command)
        if command[0].endswith("ifuse") and command[1:2] == ["-V"]:
            return SimpleNamespace(returncode=0, stdout=version, stderr="")
        if command[0].endswith("idevice_id"):
            return SimpleNamespace(returncode=0, stdout=device_ids, stderr="")
        if command[0].endswith("ideviceinfo"):
            return SimpleNamespace(returncode=0, stdout=values[command[-1]], stderr="")
        if command[0].endswith("ifuse"):
            mount = Path(command[1])
            tree = mount / "iTunes_Control"
            (tree / "Music" / "F00").mkdir(parents=True)
            (tree / "Music" / "F00" / "ABCD.mp3").write_bytes(b"song-bytes")
            (tree / "iTunes").mkdir()
            (tree / "iTunes" / "iTunes Library.itdb").write_bytes(b"library-db")
            mounted["value"] = True
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if command[0].endswith("fusermount3"):
            mounted["value"] = False
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        raise AssertionError(f"Unexpected command: {command}")

    def is_mount(_path):
        return mounted["value"]

    return runner, which, calls, is_mount


def test_music_export_plan_is_dry_and_shows_read_only_mount(tmp_path):
    runner, which, calls, _ = fake_host(tmp_path)
    destination = tmp_path / "music-export"
    plan = build_music_export_plan(destination, runner=runner, which=which, host_system="Linux")

    assert plan.device.matches_reported_target
    assert "ro" in plan.display_command
    assert VALID_UDID not in plan.display_command
    assert not destination.exists()
    assert len(calls) == 5  # ifuse version + device list + three identity reads


def test_music_export_rejects_ifuse_120(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path, version="ifuse 1.2.0")
    with pytest.raises(MusicExportError, match="data-corruption bug"):
        build_music_export_plan(tmp_path / "music-export", runner=runner, which=which, host_system="Linux")


def test_music_export_rejects_versions_older_than_121(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path, version="ifuse 1.1.4")
    with pytest.raises(MusicExportError, match="older than the validated minimum"):
        build_music_export_plan(tmp_path / "music-export", runner=runner, which=which, host_system="Linux")


def test_music_export_plan_repr_hides_device_identifier(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path)
    plan = build_music_export_plan(
        tmp_path / "music-export", runner=runner, which=which, host_system="Linux"
    )
    assert VALID_UDID not in repr(plan)


def test_music_export_rejects_wrong_device(tmp_path):
    wrong = dict(TARGET)
    wrong["ProductVersion"] = "4.1"
    runner, which, _calls, _ = fake_host(tmp_path, target=wrong)
    with pytest.raises(MusicExportError, match="does not match"):
        build_music_export_plan(tmp_path / "music-export", runner=runner, which=which, host_system="Linux")


def test_music_export_rejects_multiple_devices(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path, device_ids=VALID_UDID + "\n" + ("b" * 40) + "\n")
    with pytest.raises(MusicExportError, match="exactly one"):
        build_music_export_plan(tmp_path / "music-export", runner=runner, which=which, host_system="Linux")


def test_music_export_requires_typed_confirmation(tmp_path):
    runner, which, calls, is_mount = fake_host(tmp_path)
    destination = tmp_path / "music-export"
    plan = build_music_export_plan(destination, runner=runner, which=which, host_system="Linux")

    with pytest.raises(MusicExportError, match="Confirmation"):
        execute_music_export(
            plan,
            runner=runner,
            confirmation=lambda _: "yes",
            mount_checker=is_mount,
        )

    assert not destination.exists()
    assert not any(call[0].endswith("ifuse") and "-o" in call for call in calls)


def test_music_export_mounts_readonly_copies_itunes_control_and_unmounts(tmp_path):
    runner, which, calls, is_mount = fake_host(tmp_path)
    destination = tmp_path / "music-export"
    plan = build_music_export_plan(destination, runner=runner, which=which, host_system="Linux")

    result = execute_music_export(
        plan,
        runner=runner,
        confirmation=lambda _: "EXPORT MUSIC iPod2,1",
        mount_checker=is_mount,
    )

    mount_command = next(call for call in calls if call[0].endswith("ifuse") and "-o" in call)
    assert mount_command[-2:] == ["-o", "ro"]
    assert "--root" not in mount_command
    assert (destination / "iTunes_Control" / "Music" / "F00" / "ABCD.mp3").read_bytes() == b"song-bytes"
    assert (destination / "iTunes_Control" / "iTunes" / "iTunes Library.itdb").is_file()
    assert result.file_count == 2
    assert Path(result.manifest).is_file()
    assert not is_mount(mount_command[1])


def test_music_export_preserves_partial_copy_if_unmount_fails(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path)
    mounted = {"value": False}

    def failing_runner(command, **kwargs):
        result = runner(command, **kwargs)
        if command[0].endswith("ifuse") and "-o" in command:
            mounted["value"] = True
        if command[0].endswith("fusermount3"):
            return SimpleNamespace(returncode=1, stdout="", stderr="busy")
        return result

    def is_mount(_path):
        return mounted["value"]

    destination = tmp_path / "music-export"
    plan = build_music_export_plan(destination, runner=runner, which=which, host_system="Linux")
    with pytest.raises(MusicExportError, match="manual unmount"):
        execute_music_export(
            plan,
            runner=failing_runner,
            confirmation=lambda _: "EXPORT MUSIC iPod2,1",
            mount_checker=is_mount,
        )


def test_music_export_refuses_symlink_in_media_tree(tmp_path):
    runner, which, _calls, _ = fake_host(tmp_path)
    mounted = {"value": False}

    def symlink_runner(command, **kwargs):
        if command[0].endswith("ifuse") and command[1:2] == ["-V"]:
            return runner(command, **kwargs)
        if command[0].endswith("idevice_id") or command[0].endswith("ideviceinfo"):
            return runner(command, **kwargs)
        if command[0].endswith("ifuse"):
            mount = Path(command[1])
            tree = mount / "iTunes_Control"
            (tree / "Music").mkdir(parents=True)
            external = tmp_path / "outside.mp3"
            external.write_bytes(b"outside")
            (tree / "Music" / "link.mp3").symlink_to(external)
            mounted["value"] = True
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if command[0].endswith("fusermount3"):
            mounted["value"] = False
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        raise AssertionError(command)

    def is_mount(_path):
        return mounted["value"]

    destination = tmp_path / "music-export"
    plan = build_music_export_plan(destination, runner=runner, which=which, host_system="Linux")
    with pytest.raises(MusicExportError, match="Symbolic link"):
        execute_music_export(
            plan,
            runner=symlink_runner,
            confirmation=lambda _: "EXPORT MUSIC iPod2,1",
            mount_checker=is_mount,
        )
