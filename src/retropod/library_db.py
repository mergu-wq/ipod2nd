"""Read-only inspector for the legacy iPod Touch SQLite music databases.

This module never updates the database, writes the iPod, repairs checksums, or
modifies iTunes_Control. It maps item metadata from Library.itdb to file paths
stored in Locations.itdb.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Sequence
from urllib.parse import quote


class LibraryDbError(RuntimeError):
    """Raised when the exported iPod music databases cannot be inspected safely."""


@dataclass(frozen=True)
class DatabasePair:
    media_root: Path
    library_db: Path
    locations_db: Path


@dataclass(frozen=True)
class LibraryTrack:
    item_pid: int
    title: str | None
    artist: str | None
    album: str | None
    duration_ms: int | None
    track_number: int | None
    disc_number: int | None
    media_kind: int | None
    relative_path: str | None
    file_exists: bool
    database_file_size: int | None
    playlist_names: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _reject_symlink(path: Path, label: str) -> None:
    if path.is_symlink():
        raise LibraryDbError(f"{label} cannot be a symbolic link: {path}")


def discover_database_pair(export_root: str | Path) -> DatabasePair:
    """Locate the iPhone/iPod Touch SQLite DB pair in a copied iTunes_Control tree."""
    supplied = Path(export_root).expanduser()
    _reject_symlink(supplied, "Export directory")
    root = supplied.resolve()

    if root.name == "iTunes_Control":
        media_root = root
    elif (root / "iTunes_Control").is_dir():
        media_root = root / "iTunes_Control"
    else:
        raise LibraryDbError(
            "Could not find iTunes_Control. Pass either the music-export folder "
            "or its iTunes_Control directory."
        )

    _reject_symlink(media_root, "iTunes_Control directory")
    media_root = media_root.resolve()
    itunes_dir = media_root / "iTunes"
    _reject_symlink(itunes_dir, "iTunes directory")
    if not itunes_dir.is_dir():
        raise LibraryDbError("iTunes_Control/iTunes directory was not found.")

    candidates = (
        itunes_dir / "iTunes Library.itlp",
        itunes_dir / "iTunes Library",
        itunes_dir,
    )
    for directory in candidates:
        library = directory / "Library.itdb"
        locations = directory / "Locations.itdb"
        if library.is_file() and locations.is_file():
            _reject_symlink(library, "Library.itdb")
            _reject_symlink(locations, "Locations.itdb")
            return DatabasePair(media_root, library.resolve(), locations.resolve())

    expected = (
        "iTunes_Control/iTunes/iTunes Library.itlp/Library.itdb and "
        "iTunes_Control/iTunes/iTunes Library.itlp/Locations.itdb"
    )
    raise LibraryDbError(
        "The expected SQLite database pair was not found. Looked in the legacy "
        "iTunes Library.itlp / iTunes Library folders. Expected " + expected
    )


def _open_readonly(path: Path) -> sqlite3.Connection:
    _reject_symlink(path, "SQLite database")
    if not path.is_file():
        raise LibraryDbError(f"SQLite database not found: {path}")
    # URI mode=ro prevents SQLite from creating or altering the database file.
    uri = f"file:{quote(str(path.resolve()), safe='/')}?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA query_only = ON")
        return connection
    except sqlite3.Error as exc:
        raise LibraryDbError(f"Could not open {path.name} read-only: {exc}") from exc


def _table_columns(connection: sqlite3.Connection, table: str) -> set[str]:
    try:
        rows = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
    except sqlite3.Error as exc:
        raise LibraryDbError(f"Could not inspect table {table}: {exc}") from exc
    return {str(row["name"]) for row in rows}


def _safe_relative_media_path(base_path: str | None, location: str | None) -> str | None:
    if not location:
        return None

    combined: list[str] = []
    for raw in (base_path or "", location):
        normalized = raw.replace("\\", "/")
        pure = PurePosixPath(normalized)
        if pure.is_absolute():
            raise LibraryDbError("Absolute paths are not allowed in the iPod media database.")
        for part in pure.parts:
            if part in ("", ".", "/"):
                continue
            if part == "..":
                raise LibraryDbError("Path traversal entry found in the iPod media database.")
            combined.append(part)

    while combined and combined[0] == "iTunes_Control":
        combined.pop(0)
    if not combined:
        return None
    return PurePosixPath(*combined).as_posix()


def _resolve_exported_file(media_root: Path, relative_path: str | None) -> tuple[str | None, bool]:
    if relative_path is None:
        return None, False

    pure = PurePosixPath(relative_path)
    if pure.is_absolute() or ".." in pure.parts:
        raise LibraryDbError("Unsafe relative media path found in the iPod database.")

    candidate = media_root.joinpath(*pure.parts)
    _reject_symlink(candidate, "Media file")
    resolved = candidate.resolve(strict=False)
    try:
        resolved.relative_to(media_root.resolve())
    except ValueError as exc:
        raise LibraryDbError("Media path escapes the exported iTunes_Control directory.") from exc

    if resolved.is_symlink():
        raise LibraryDbError("Media file cannot be a symbolic link.")
    return relative_path, resolved.is_file()


def inspect_music_library(export_root: str | Path) -> list[LibraryTrack]:
    """Read song metadata and local file paths without modifying any database."""
    pair = discover_database_pair(export_root)
    library = _open_readonly(pair.library_db)
    locations = _open_readonly(pair.locations_db)

    try:
        item_columns = _table_columns(library, "item")
        if "pid" not in item_columns:
            raise LibraryDbError("Library.itdb item table does not contain a pid column.")

        location_columns = _table_columns(locations, "location")
        base_columns = _table_columns(locations, "base_location")
        required_location = {"item_pid", "location", "base_location_id"}
        if not required_location.issubset(location_columns):
            raise LibraryDbError("Locations.itdb location table has an unsupported schema.")
        if not {"id", "path"}.issubset(base_columns):
            raise LibraryDbError("Locations.itdb base_location table has an unsupported schema.")

        metadata_columns = (
            "title", "artist", "album", "total_time_ms",
            "track_number", "disc_number", "media_kind",
        )
        selections = ["i.pid AS item_pid"]
        for column in metadata_columns:
            if column in item_columns:
                selections.append(f'i."{column}" AS "{column}"')
            else:
                selections.append(f'NULL AS "{column}"')

        sql = (
            "SELECT " + ", ".join(selections)
            + ' FROM item AS i'
        )
        if "media_kind" in item_columns:
            sql += " WHERE (COALESCE(i.media_kind, 0) & 1) != 0"
        elif "is_song" in item_columns:
            sql += " WHERE COALESCE(i.is_song, 0) = 1"
        sql += " ORDER BY COALESCE(i.title, '') COLLATE NOCASE, i.pid"

        try:
            item_rows = library.execute(sql).fetchall()
        except sqlite3.Error as exc:
            raise LibraryDbError(f"Could not read Library.itdb items: {exc}") from exc

        location_selection = [
            "l.item_pid AS item_pid",
            "l.location AS location",
            "b.path AS base_path",
        ]
        if "file_size" in location_columns:
            location_selection.append("l.file_size AS file_size")
        else:
            location_selection.append("NULL AS file_size")
        if "sub_id" in location_columns:
            location_sql = (
                "SELECT " + ", ".join(location_selection)
                + " FROM location AS l LEFT JOIN base_location AS b "
                  "ON b.id = l.base_location_id WHERE COALESCE(l.sub_id, 0) = 0"
            )
        else:
            location_sql = (
                "SELECT " + ", ".join(location_selection)
                + " FROM location AS l LEFT JOIN base_location AS b "
                  "ON b.id = l.base_location_id"
            )

        try:
            location_rows = locations.execute(location_sql).fetchall()
        except sqlite3.Error as exc:
            raise LibraryDbError(f"Could not read Locations.itdb paths: {exc}") from exc

        playlist_by_pid: dict[int, list[tuple[int, str]]] = {}
        link_columns = _table_columns(library, "item_to_container")
        container_columns = _table_columns(library, "container")
        if (
            {"item_pid", "container_pid"}.issubset(link_columns)
            and {"pid", "name"}.issubset(container_columns)
        ):
            order_expr = (
                "COALESCE(link.physical_order, 0)"
                if "physical_order" in link_columns else "0"
            )
            playlist_sql = (
                "SELECT link.item_pid AS item_pid, c.name AS playlist_name, "
                + order_expr
                + " AS playlist_order FROM item_to_container AS link "
                  "JOIN container AS c ON c.pid = link.container_pid "
                  "WHERE c.name IS NOT NULL AND c.name != '' "
                  "ORDER BY link.item_pid, playlist_order, c.name COLLATE NOCASE"
            )
            try:
                for playlist_row in library.execute(playlist_sql).fetchall():
                    playlist_by_pid.setdefault(int(playlist_row["item_pid"]), []).append(
                        (int(playlist_row["playlist_order"]), str(playlist_row["playlist_name"]))
                    )
            except sqlite3.Error as exc:
                raise LibraryDbError(f"Could not read playlist memberships: {exc}") from exc

        path_by_pid: dict[int, tuple[str | None, int | None]] = {}
        for row in location_rows:
            pid = int(row["item_pid"])
            if pid in path_by_pid:
                continue
            relative = _safe_relative_media_path(row["base_path"], row["location"])
            file_size = int(row["file_size"]) if row["file_size"] is not None else None
            path_by_pid[pid] = (relative, file_size)

        records: list[LibraryTrack] = []
        for row in item_rows:
            pid = int(row["item_pid"])
            relative, file_size = path_by_pid.get(pid, (None, None))
            relative, exists = _resolve_exported_file(pair.media_root, relative)
            duration = int(row["total_time_ms"]) if row["total_time_ms"] is not None else None
            records.append(LibraryTrack(
                item_pid=pid,
                title=row["title"],
                artist=row["artist"],
                album=row["album"],
                duration_ms=duration,
                track_number=int(row["track_number"]) if row["track_number"] is not None else None,
                disc_number=int(row["disc_number"]) if row["disc_number"] is not None else None,
                media_kind=int(row["media_kind"]) if row["media_kind"] is not None else None,
                relative_path=relative,
                file_exists=exists,
                database_file_size=file_size,
                playlist_names=tuple(
                    name for _, name in playlist_by_pid.get(pid, [])
                ),
            ))
        return records
    finally:
        library.close()
        locations.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="retropod-library",
        description="Inspect an exported iPod Touch music library in read-only mode."
    )
    subparsers = parser.add_subparsers(dest="action", required=True)
    inspect = subparsers.add_parser("inspect", help="List songs and match metadata to exported files.")
    inspect.add_argument("export_root", help="Music export directory or its iTunes_Control folder.")
    inspect.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        records = inspect_music_library(args.export_root)
    except LibraryDbError as exc:
        print(f"Library database error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps([record.to_dict() for record in records], ensure_ascii=False, indent=2))
        return 0

    print(f"Read-only library inspection: {len(records)} audio records")
    for record in records:
        title = record.title or "(untitled)"
        artist = record.artist or "(unknown artist)"
        album = record.album or "(unknown album)"
        state = "FILE FOUND" if record.file_exists else "FILE NOT FOUND"
        playlists = ", ".join(record.playlist_names) if record.playlist_names else "(none indexed)"
        print(f"{state:14} | {artist} — {title} | {album} | "
              f"Playlists: {playlists} | {record.relative_path or '(no path)'}")
    print("The source databases and exported media files were not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
