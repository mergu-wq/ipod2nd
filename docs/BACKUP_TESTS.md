# Backup test scenarios

- Dry-run never creates the destination.
- Only one paired device is accepted.
- Wrong ProductType/version/build is rejected before backup command construction.
- UDID is redacted from displayed command and never included in the local sidecar manifest.
- Existing non-empty destination is never overwritten.
- Backup command is impossible to invoke without `--execute` and a typed confirmation.
- The command is always `idevicebackup2 -u <UDID> backup --full <DIRECTORY>`; no user-supplied subcommand is accepted.
- Non-zero backup exit keeps partial files but does not mark them complete.
- The SHA-256 sidecar is created outside the backup tree and refuses overwrite.
- File changes, additions, removals, and symlinks are detected/rejected during verification.
- The sidecar proves local integrity only, not restorability or backup completeness.
