# Changelog

## Unreleased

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
