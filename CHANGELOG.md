# Changelog

## Unreleased

- Added `retropod-library`: read-only SQLite inspection joining `Library.itdb` track metadata with `Locations.itdb` media paths and stored playlist memberships.
- Added fixture tests for song/title mapping, missing media reporting, symlink rejection and database immutability.
- Added `retropod-music`: read-only ifuse export of the standard `iTunes_Control` media tree with explicit confirmation and SHA-256 manifest.
- Pinned ifuse 1.2.1 and blocked upstream's known data-corrupting 1.2.0 release.
- Added `retropod-backup`: guarded full computer-backup preflight, explicit execution confirmation, and sidecar SHA-256 integrity verification.
- Added backup tests for target validation, UDID redaction, empty destination checks, confirmation gates, symlink rejection and post-backup integrity.
- Documented that a computer backup does not replace a separate export of music synced from a computer.
- Pinned the documented `idevicebackup2` iOS 4+ command syntax and marked physical iPod touch 2 validation as pending.

## 0.1.0 — Repository bootstrap

- Added target iPod touch 2 / iOS 4.2.1 device profile.
- Added architecture, roadmap, upstream inventory and safety documentation.
- Added read-only `retropod-info` and `retropod-doctor` CLI tools.
- Added unit tests and GitHub Actions test workflow.
- No jailbreak, restore, downgrade or device-file deletion operation is implemented.
