# Linux Mint / Ubuntu host setup

This guide prepares a Linux computer to inspect and export music from the iPod over USB. The iPod itself stays offline.

## 1. Prepare the host

On Linux Mint / Ubuntu-based systems:

```bash
sudo apt update
sudo apt install \
  git python3 python3-venv python3-pip \
  build-essential pkg-config checkinstall \
  autoconf automake libtool-bin \
  libplist-dev libimobiledevice-dev \
  libimobiledevice-utils libfuse3-dev usbmuxd curl
```

The ifuse 1.2.x build requires libimobiledevice 1.4.0 or newer. Check the installed development library:

```bash
pkg-config --modversion libimobiledevice-1.0
```

If the reported version is older than 1.4.0, stop here and update the host dependency before building ifuse 1.2.1. Do not use an older ifuse binary as a workaround.

## 2. Build the verified ifuse 1.2.1 release

ifuse 1.2.0 is known by its upstream project to cause data corruption due to a FUSE capability initialization bug. Version 1.2.1 includes the fix.

Download the official 1.2.1 source release and verify the pinned SHA-256:

```bash
mkdir -p ~/retropod-src
cd ~/retropod-src

curl -fL \
  https://github.com/libimobiledevice/ifuse/releases/download/1.2.1/ifuse-1.2.1.tar.bz2 \
  -o ifuse-1.2.1.tar.bz2

echo "9d490470ba6553f8052b385bb5330462e46fbe82131ebe65be47a1cc1c70e857  ifuse-1.2.1.tar.bz2" \
  | sha256sum -c -

tar xjf ifuse-1.2.1.tar.bz2
cd ifuse-1.2.1
./configure --prefix=/usr/local
make -j"$(nproc)"
sudo make install
sudo ldconfig
```

Verify the version:

```bash
ifuse -V
```

The result must report **1.2.1 or later**. RetroPod Lab refuses older versions.

Official sources:
- https://github.com/libimobiledevice/ifuse
- https://github.com/libimobiledevice/ifuse/releases/tag/1.2.1

## 3. Prepare USB / FUSE

Load the FUSE kernel module:

```bash
sudo modprobe fuse
```

Some distributions require your login user to be a member of the `fuse` group. Check first:

```bash
id | grep fuse
```

Follow the distribution's FUSE instructions if the group is required. If you add your user to a group, log out and back in before continuing.

Make sure usbmuxd is running:

```bash
systemctl status usbmuxd
```

## 4. Clone and install RetroPod Lab

```bash
cd ~
git clone https://github.com/mergu-wq/ipod2nd.git
cd ipod2nd

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Run the automated tests:

```bash
pytest -q
```

## 5. Connect the iPod without enabling Wi-Fi

1. Keep Wi-Fi and Bluetooth disabled on the iPod.
2. Turn on and unlock the iPod.
3. Connect it using the 30-pin USB cable.
4. If the iPod asks whether to trust this computer, approve the USB pairing on the iPod.
5. Keep other Apple devices disconnected so RetroPod Lab sees only this iPod.

Check host visibility:

```bash
idevice_id -l
retropod-doctor
```

The doctor checks the model profile and hides the UDID from its report. The expected profile is `iPod2,1 / iOS 4.2.1 / build 8C148`.

If the device is not detected, stop. Do not enter recovery/DFU, jailbreak, restore, or reset the iPod as a troubleshooting shortcut.

## 6. Run dry-runs first

Create folders on the computer:

```bash
mkdir -p ~/ipod-backups ~/ipod-exports
```

Full computer backup preflight:

```bash
retropod-backup create ~/ipod-backups/ipod2nd
```

Read-only media export preflight:

```bash
retropod-music export ~/ipod-exports/ipod2nd
```

Both commands should report the expected iPod profile and show a plan. A dry-run does not create the destination folder or start the operation.

Only after reviewing the plan should you use `--execute`. The tools then ask for a separate exact typed confirmation. Keep both the original iPod contents and the computer copies until their SHA-256 manifests verify successfully.

## 7. Inspect song names and playlist memberships

After the read-only media export completes:

```bash
retropod-library inspect ~/ipod-exports/ipod2nd
```

Machine-readable output:

```bash
retropod-library inspect ~/ipod-exports/ipod2nd --json
```

This reads the copied SQLite databases and maps song metadata to the exported media filenames. It does not modify the export or the iPod.

## Live USB note

A non-persistent Linux Mint live session can discard downloads, builds, and backup files when the computer shuts down. Use persistent storage or save the repository, backups, and exports to a separate USB drive with enough free space. Keep the backup drive connected only to the host computer; it is not part of the iPod USB connection.
