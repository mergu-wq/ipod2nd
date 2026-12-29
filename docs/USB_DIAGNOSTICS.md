# USB diagnostics

The `retropod-doctor` command is the next step before attempting any jailbreak work.

It checks:
- Whether the host is Linux/macOS or Windows.
- Whether `idevice_id` and `ideviceinfo` are installed.
- Whether exactly one paired iOS device is visible over USB.
- The device ProductType, iOS version and build.
- Whether those values match the expected iPod2,1 / 4.2.1 / 8C148 profile.

It intentionally does not display or save the device UDID.

## Install host utilities

Ubuntu / Linux Mint:

```bash
sudo apt update
sudo apt install libimobiledevice-utils
```

macOS:

```bash
brew install libimobiledevice
```

## Run

```bash
python -m pip install -e .
retropod-doctor
```

For machine-readable output:

```bash
retropod-doctor --json
```

## Interpreting the result

- `ok`: the check succeeded.
- `warning`: a non-destructive precondition is not met or needs human attention.
- `error`: required host tooling or a read operation failed.

The command refuses to select a device automatically if multiple paired devices are connected. Disconnect other Apple devices and run it again.

This command is read-only. It does not jailbreak, enter recovery/DFU, mount a filesystem, install packages, alter pairing, restore firmware, or delete music.
