# Backup & integrity workflow

## Why this uses idevicebackup2

The upstream `idevicebackup2` manual describes it as a tool for devices running **iOS 4 or later** and documents the command shape:

```text
idevicebackup2 [OPTIONS] CMD [CMDOPTIONS] DIRECTORY
idevicebackup2 -u <UDID> backup --full <DIRECTORY>
```

This makes it a plausible computer-backup path for iOS 4.2.1. It does **not** prove that every old iPod touch backup will complete successfully with every modern host build. Physical-device validation is still required.

References:
- https://github.com/libimobiledevice/libimobiledevice/blob/master/docs/idevicebackup2.1
- https://manpages.debian.org/bookworm/libimobiledevice-utils/idevicebackup2.1.en.html

## CLI behavior

The project exposes:

```bash
retropod-backup create ./backups/ipod2nd
```

This is a **dry run**. It verifies:
- Linux/macOS host;
- `idevice_id`, `ideviceinfo`, and `idevicebackup2` are installed;
- exactly one paired device is visible;
- ProductType, iOS version and build match `iPod2,1 / 4.2.1 / 8C148`;
- destination parent exists and destination is empty or new;
- available host disk space is reported.

It prints a command with the UDID redacted and does not create the destination.

To start the backup, first create the parent folder, then run the command:

```bash
mkdir -p ./backups
retropod-backup create ./backups/ipod2nd --execute
```

The command asks the operator to type exactly `BACKUP iPod2,1`. Only then does it run a full computer backup. The implementation never constructs a restore, erase, firmware, encryption-toggle, DFU or jailbreak command.

After a successful backup command, the program writes a sidecar file next to the backup directory:

`ipod2nd.retropod-manifest.json`

The sidecar inventories every regular file using relative path, byte size and SHA-256. It does not modify the backup contents.

Verify the files later:

```bash
retropod-backup verify ./backups/ipod2nd
```

A passing check means the local files still match the stored inventory. It does **not** prove the backup is restorable, complete, or includes all data on the iPod.

## Important content limitation

A computer backup is not the same as a music export. Apple's current backup guide says computer backups exclude content synced from a Mac or PC, including imported MP3s/CDs, videos, books and photos. Therefore, do not assume that this backup contains the songs currently synced onto the iPod. A separate music-library export/copy feature will be designed and validated before any music cleanup or jailbreak attempt.

Reference: https://support.apple.com/en-us/108771

## Encryption

The tool does not change backup-encryption settings and does not pass a password on the command line. Existing device backup encryption state is left as-is. Keep any existing backup password safe; the tool does not collect or store it.

## Recovery / partial backup

If the backup command fails, the partial destination is deliberately preserved and no success manifest is written. Do not use a partial backup for restore. Keep it for diagnosis or move it aside after inspection.

## Testing boundary

Unit tests use fake device and backup commands. A real iPod touch 2 running iOS 4.2.1 must still be used to establish whether the current packaged libimobiledevice build can complete the backup protocol.
