# Read-only music library export

## Why this path does not require jailbreak

The official ifuse project mounts the normal media directory of an iOS device over Apple's AFC protocol. Its README says the default mount exposes the device's media chroot containing music and pictures. Root filesystem access is a separate `--root` option that requires jailbreak and AFC2; RetroPod Lab never uses that option.

For iPod touch 2 / iOS 4.2.1, the exact backing directory name may differ from modern iOS. The mounted AFC root is what matters. The exporter looks for:

```text
iTunes_Control/
  Music/
  iTunes/
  Artwork/ (when present)
```

The Music directory contains media files, often in `F00`, `F01`, etc. subfolders with opaque filenames. The iTunes subfolder contains metadata databases and playlist information. The `retropod-library` command reads the SQLite `Library.itdb` and `Locations.itdb` pair to map opaque filenames back to titles, artists and albums. It never writes to these databases.

## ifuse version safety

Use ifuse **1.2.1 or later**. Upstream explicitly warns that version 1.2.0 has a serious bug that causes data corruption; 1.2.1 fixes the FUSE capability initialization bug.

- ifuse repository: https://github.com/libimobiledevice/ifuse
- 1.2.1 release: https://github.com/libimobiledevice/ifuse/releases/tag/1.2.1
- 1.2.1 source commit: `f7eac74184ff240c8ba9cf9b413eed75968a462a`

The application verifies the installed version and refuses anything older than 1.2.1, including the known-bad 1.2.0.

## Usage

Dry run:

```bash
mkdir -p ./exports
retropod-music export ./exports/ipod-music
```

The dry run checks:
- Linux/macOS host;
- `idevice_id`, `ideviceinfo`, `ifuse`, and unmount utility exist;
- ifuse version is readable and not the known-bad 1.2.0 release;
- exactly one device is paired;
- device matches `iPod2,1 / 4.2.1 / 8C148`;
- destination is new or empty;
- available computer disk space is reported.

Actual export:

```bash
retropod-music export ./exports/ipod-music --execute
```

The tool asks the operator to type `EXPORT MUSIC iPod2,1`.

The mount command uses the standard media AFC share with FUSE's read-only mount option:

```bash
ifuse <temporary-mountpoint> --udid <UDID> -o ro
```

It does not pass `--root`, does not request AFC2, and does not mount the root filesystem. It copies the entire `iTunes_Control` directory to the computer, then unmounts the device and writes a sidecar SHA-256 manifest outside the export directory.

Inspect song names and their exported file paths:

```bash
retropod-library inspect ./exports/ipod-music
```

For machine-readable output use `--json`. The inspector opens the copied databases with SQLite `mode=ro` and does not alter them.

Verify later:

```bash
retropod-music verify ./exports/ipod-music
```

## Safety and limits

- This is a file copy, not a music-library modification. The iPod is not altered.
- If mount/unmount fails, a partial host copy may remain. It is not marked complete.
- The exporter preserves the original iTunes database, artwork and opaque music filenames. A later parser will map song IDs to titles.
- Physical iPod touch 2 / iOS 4.2.1 testing is still required. If the media share does not expose `iTunes_Control/Music`, the tool stops without trying jailbreak or root access.
- The copied music should be treated as a private personal backup. Copyright and usage rights remain with the user.
