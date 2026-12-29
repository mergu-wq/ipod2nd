import sqlite3
from pathlib import Path

import pytest

from retropod.library_db import (
    LibraryDbError,
    discover_database_pair,
    inspect_music_library,
)


def make_export(tmp_path: Path) -> Path:
    export = tmp_path / "ipod-music"
    control = export / "iTunes_Control"
    music = control / "Music" / "F00"
    dbdir = control / "iTunes" / "iTunes Library.itlp"
    music.mkdir(parents=True)
    dbdir.mkdir(parents=True)

    (music / "ABCD1234.mp3").write_bytes(b"track-data")
    (music / "EFGH5678.m4a").write_bytes(b"podcast-data")

    library = dbdir / "Library.itdb"
    with sqlite3.connect(library) as db:
        db.execute("""
            CREATE TABLE item (
                pid INTEGER PRIMARY KEY,
                media_kind INTEGER,
                title TEXT,
                artist TEXT,
                album TEXT,
                total_time_ms INTEGER,
                track_number INTEGER,
                disc_number INTEGER
            )
        """)
        db.execute("""
            CREATE TABLE container (
                pid INTEGER PRIMARY KEY,
                name TEXT
            )
        """)
        db.execute("""
            CREATE TABLE item_to_container (
                item_pid INTEGER,
                container_pid INTEGER,
                physical_order INTEGER
            )
        """)
        db.executemany(
            "INSERT INTO item VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (101, 1, "Midnight City", "M83", "Hurry Up, We're Dreaming", 240000, 2, 1),
                (102, 1, "Wait", "M83", "Hurry Up, We're Dreaming", 350000, 3, 1),
                (103, 2, "A Movie", "Director", "Film", 900000, 1, 1),
            ],
        )
        db.executemany(
            "INSERT INTO container VALUES (?, ?)",
            [(501, "Favorites"), (502, "Road Trip")],
        )
        db.executemany(
            "INSERT INTO item_to_container VALUES (?, ?, ?)",
            [(101, 501, 1), (101, 502, 3), (102, 502, 1)],
        )

    locations = dbdir / "Locations.itdb"
    with sqlite3.connect(locations) as db:
        db.execute("""
            CREATE TABLE base_location (
                id INTEGER PRIMARY KEY,
                path TEXT
            )
        """)
        db.execute("""
            CREATE TABLE location (
                item_pid INTEGER,
                sub_id INTEGER DEFAULT 0,
                base_location_id INTEGER,
                location TEXT,
                file_size INTEGER
            )
        """)
        db.execute("INSERT INTO base_location VALUES (1, 'iTunes_Control/Music')")
        db.executemany(
            "INSERT INTO location VALUES (?, 0, 1, ?, ?)",
            [
                (101, "F00/ABCD1234.mp3", 10),
                (102, "F00/MISSING.mp3", 12),
            ],
        )
    return export


def sha(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_inspect_maps_song_metadata_to_opaque_file_names(tmp_path):
    export = make_export(tmp_path)
    records = inspect_music_library(export)

    assert len(records) == 2  # movie media_kind is excluded
    first = records[0]
    assert first.title == "Midnight City"
    assert first.artist == "M83"
    assert first.album == "Hurry Up, We're Dreaming"
    assert first.duration_ms == 240000
    assert first.relative_path == "Music/F00/ABCD1234.mp3"
    assert first.file_exists is True
    assert first.database_file_size == 10
    assert first.playlist_names == ("Favorites", "Road Trip")


def test_inspect_reports_missing_local_media_file(tmp_path):
    records = inspect_music_library(make_export(tmp_path))
    missing = next(record for record in records if record.title == "Wait")
    assert missing.relative_path == "Music/F00/MISSING.mp3"
    assert missing.file_exists is False
    assert missing.playlist_names == ("Road Trip",)


def test_inspector_does_not_change_database_or_media_files(tmp_path):
    export = make_export(tmp_path)
    control = export / "iTunes_Control"
    before = {
        str(path.relative_to(export)): sha(path)
        for path in control.rglob("*")
        if path.is_file()
    }

    inspect_music_library(export)

    after = {
        str(path.relative_to(export)): sha(path)
        for path in control.rglob("*")
        if path.is_file()
    }
    assert after == before


def test_inspector_accepts_direct_itunes_control_path(tmp_path):
    export = make_export(tmp_path)
    records = inspect_music_library(export / "iTunes_Control")
    assert len(records) == 2


def test_inspector_rejects_unrecognized_database_layout(tmp_path):
    export = tmp_path / "empty-export"
    (export / "iTunes_Control" / "iTunes").mkdir(parents=True)
    with pytest.raises(LibraryDbError, match="database pair was not found"):
        inspect_music_library(export)


def test_inspector_rejects_symlink_database_file(tmp_path):
    export = make_export(tmp_path)
    control = export / "iTunes_Control"
    dbdir = control / "iTunes" / "iTunes Library.itlp"
    library = dbdir / "Library.itdb"
    moved = tmp_path / "outside-Library.itdb"
    library.rename(moved)
    library.symlink_to(moved)

    with pytest.raises(LibraryDbError, match="symbolic link"):
        discover_database_pair(export)


def test_inspector_rejects_path_traversal_in_locations_database(tmp_path):
    export = make_export(tmp_path)
    db = export / "iTunes_Control" / "iTunes" / "iTunes Library.itlp" / "Locations.itdb"
    with sqlite3.connect(db) as connection:
        connection.execute(
            "UPDATE location SET location = ? WHERE item_pid = 101",
            ("../../outside.mp3",),
        )
    with pytest.raises(LibraryDbError, match="Path traversal"):
        inspect_music_library(export)
