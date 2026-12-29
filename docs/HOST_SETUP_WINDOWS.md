# Windows 11 — first USB device check

This is the first, non-destructive hardware test for the iPod touch 2. It checks whether Windows and the libimobiledevice tools can see the iPod. It does not jailbreak, restore, mount, install anything on, or delete data from the iPod.

## Windows support caveat

The libimobiledevice project documents MSYS2 as its Windows build route, but warns that usbmuxd is not fully supported on Windows and that **Apple Mobile Device Support** must be installed (the component bundled with iTunes). This guide is therefore an experimental first connection check, not a guarantee of full Windows support.

Reference: https://libimobiledevice.org/ (Windows / MSYS2 section)

If Apple Mobile Device Support is already present, do not install another driver package. Installing that Apple driver component is not the same as using iTunes to manage music; RetroPod Lab does not use iTunes for its music workflow.

## 1. Install MSYS2

Download MSYS2 only from its official website:

https://www.msys2.org/

Install it using the default location if possible:

`C:\msys64`

Open **MSYS2 UCRT64** from the Start menu.

## 2. Update the package database

In the UCRT64 terminal:

```bash
pacman -Syu
```

If MSYS2 tells you to close the terminal, close it, reopen **MSYS2 UCRT64**, then run:

```bash
pacman -Su
```

## 3. Install the libimobiledevice command-line tools

```bash
pacman -S --needed mingw-w64-ucrt-x86_64-libimobiledevice
```

The MSYS2 package provides Windows executables including:
- `idevice_id.exe`
- `ideviceinfo.exe`
- `idevicepair.exe`
- `idevicebackup2.exe`

Package details and file list:
https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-libimobiledevice

## 4. Connect the iPod

1. Keep Wi-Fi and Bluetooth off on the iPod. USB does not require either.
2. Turn the iPod on and unlock it.
3. Connect it with the 30-pin cable directly to the computer (avoid an unpowered hub).
4. If iOS asks to trust the computer, approve the USB pairing on the iPod.
5. Keep other Apple devices disconnected.

If Windows does not detect the iPod, check Device Manager and the Apple Mobile Device Support installation. Do not switch the iPod into recovery/DFU and do not reset it as a troubleshooting shortcut.

## 5. Run only these read-only commands

In MSYS2 UCRT64:

```bash
idevice_id.exe -l
```

If a device identifier is listed, do not copy it into public logs or screenshots. Then run:

```bash
ideviceinfo.exe -k ProductType
ideviceinfo.exe -k ProductVersion
ideviceinfo.exe -k BuildVersion
```

Expected output for the reported target:

```text
iPod2,1
4.2.1
8C148
```

These commands only read device information. If the output differs, stop and record the three values; do not attempt jailbreak or restore.

## 6. Run RetroPod Doctor (optional)

Install Python 3.10+ for Windows from the official Python site if it is not already installed:

https://www.python.org/downloads/windows/

In the same MSYS2 UCRT64 terminal, add the MSYS2 tools to PATH for this terminal session and install the project:

```bash
export PATH="/ucrt64/bin:$PATH"

git clone https://github.com/mergu-wq/ipod2nd.git
cd ipod2nd

python -m venv .venv
source .venv/Scripts/activate
python -m pip install -e .
retropod-doctor
```

If the Python virtual environment cannot see the MSYS2 DLLs or executables, do not change system-wide PATH yet. Use the three direct `ideviceinfo.exe` commands above to complete the initial device check.

## 7. What this Windows stage can and cannot do

This stage is only intended to confirm USB visibility and read the model/firmware fields. It does not run the backup or ifuse music export workflow.

The current RetroPod Backup and ifuse Music Export paths are validated for Linux/macOS hosts in this project. If Windows cannot establish a stable USB connection, use the Linux Mint host setup guide next:

[HOST_SETUP_LINUX.md](HOST_SETUP_LINUX.md)

## What to record

A successful first check requires:
- one device listed by `idevice_id.exe -l`;
- ProductType `iPod2,1`;
- ProductVersion `4.2.1`;
- BuildVersion `8C148`.

Share only those three non-unique values and any error text. Do not share the UDID, serial number, pairing record, or other personal device identifiers.
