# Jailbreak research: iPod touch 2 / iOS 4.2.1

**Status: source-level compatibility found; not tested on the physical device.**

## Target

The user-reported model is MB531BT, with iOS 4.2.1 build 8C148. The expected Apple ProductType is `iPod2,1`. The RetroPod Doctor must read and verify ProductType, ProductVersion, and BuildVersion over USB before any device-changing action.

## Primary upstream

- Project: [LukeZGD/Legacy-iOS-Kit](https://github.com/LukeZGD/Legacy-iOS-Kit)
- Inspected source commit: `63179c3b4fe9d070bb0026f76feff8e763d1f37d`
- GitHub release: `Latest-v26.12.32`
- Release archive: `Legacy-iOS-Kit_v26.12.32.zip`
- GitHub release asset SHA-256: `d32ae0111d7f984ac7d55bdb75108cf1d7284f08ec808ed3f8d065824ed4171a`
- License: GPL-3.0
- Supported host families: Linux and macOS; x86_64 and arm64 are listed by the upstream README.

The upstream README lists iPod touch 2 jailbreak support for iOS 3.1 through 4.2.1.

## What the source code actually shows

The inspected `restore.sh` at the pinned source commit:

1. Maps ProductType `iPod2,1` to “iPod touch 2”.
2. Enables jailbreak preparation for a broad range including 4.x, with explicit model/version exceptions.
3. For the 4.2.1 target, the `4.2.[8761]` case adds a GreenPois0n payload bundle for the detected device/build and the `-punchd` option.
4. Adds the older filesystem table payload for 4.x.
5. Builds/uses a custom IPSW through the restore preparation pipeline.

Relevant source locations:
- `restore.sh` device mapping around lines 1166–1170.
- Jailbreak eligibility logic around lines 3138–3162.
- Payload selection around lines 3709–3750.
- Later custom IPSW/restore preparation around lines 4400 onward.

This is more specific than simply saying “run GreenPois0n RC6.1.” The current upstream tool has its own packaged jailbreak preparation path. We should not mix its steps with old standalone RC6.1 instructions.

## Data-loss warning

The inspected route builds a custom firmware image and enters the restore pipeline. We have **not** proven that this specific workflow preserves the installed contents on the target iPod. Treat it as potentially data-destructive.

Before attempting it:
- export/copy the music and other user data;
- create and validate a device backup where the legacy device supports it;
- preserve the original firmware/build information;
- inspect the exact menu/command flow for the pinned release;
- establish a recovery path;
- only then consider an explicitly approved device-changing step.

Do not run any restore, downgrade, erase, DFU or jailbreak command from RetroPod Lab automatically.

## Next engineering tasks

1. Review the upstream user guide and exact CLI/menu entry for “Jailbreak Device”.
2. Determine whether the 4.2.1 path performs a full restore, an in-place jailbreak, or has multiple paths.
3. Test the host USB chain without changing the device.
4. Verify backup/restore viability on a separate compatible device if available.
5. Only then integrate an adapter with dry-run, explicit confirmation and auditable command logging.

## Integrity caveat

The SHA-256 value above is the digest advertised in GitHub release metadata. It detects accidental mismatch against that metadata but is not a cryptographic publisher signature. GitHub marked the inspected source commit as unsigned. This is recorded so the project does not overstate authenticity.
