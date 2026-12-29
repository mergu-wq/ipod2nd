# iPod touch music SQLite databases — read-only inspection

## File layout

The libgpod documentation describes iPhone/iPod touch devices as storing both:
- a compressed iTunes database used by iTunes (`iTunesCDB`);
- SQLite databases used by the device's Music app.

For iPhone OS devices, the SQLite databases are documented under:

```text
iTunes_Control/
  iTunes/
    iTunes Library.itlp/
      Library.itdb
      Locations.itdb
      Locations.itdb.cbk
      ...
  Music/
    F00/
    F01/
    ...
```

The historical libgpod documentation describes:
- `Library.itdb`: item metadata including title, artist and album;
- `Locations.itdb`: mapping from item identifiers to media-file locations;
- `Locations.itdb.cbk`: a checksum file associated with Locations.itdb.

References:
- https://github.com/strawberrymusicplayer/strawberry-libgpod/blob/master/README.sqlite
- https://github.com/gtkpod/libgpod/blob/main/src/itdb_sqlite_queries.h
- https://sourceforge.net/p/gtkpod/mailman/gtkpod-devel/thread/456379.87181.qm%40web26602.mail.ukl.yahoo.com/

A 2011 exploration of an iPod touch 4 running iOS 4.1 also documents song metadata in `Library.itdb` and file paths in `Locations.itdb`. This is useful historical evidence for iOS 4-era iPod touch devices, but it is not a substitute for checking the exact 2nd-generation device.

## What RetroPod Lab does

`retropod-library inspect ./exports/ipod-music`:
1. Finds `iTunes_Control` and the `Library.itdb` / `Locations.itdb` pair.
2. Opens both database files with SQLite URI `mode=ro`.
3. Enables SQLite `query_only` for the connections.
4. Reads song metadata from the `item` table.
5. Joins `item.pid` to `location.item_pid`, then to `base_location.id`.
6. Combines `base_location.path` and `location.location` to resolve the copied media file.
7. Reports whether each referenced file exists in the export.

The initial reader selects audio song entries using the media-kind song flag where available. Movies and other non-song media are not included in the first view.

## What it does not do

- It does not modify SQLite data.
- It does not generate or update `Locations.itdb.cbk`.
- It does not modify `iTunesCDB`, `Library.itdb`, or `Locations.itdb`.
- It does not rename, move, or delete music files.
- It does not write anything to the physical iPod.
- It does not assume that every database schema is identical; missing/unsupported tables produce a clear error.

## Usage

```bash
retropod-library inspect ./exports/ipod-music
```

For JSON:

```bash
retropod-library inspect ./exports/ipod-music --json
```

The output includes the song title, artist, album, duration, track/disc number, indexed playlist names, relative file path, and whether the file exists in the copied export. Smart-playlist rules are not evaluated; only stored item-to-container memberships are displayed.

## Deletion is a later phase

The SQLite files on an iPod touch are not merely a disposable cache. The device uses checksums and, on some versions, post-processing commands. In particular, libgpod documentation describes a checksum file for Locations.itdb and an iPhone/iPod touch HashInfo requirement for writing valid databases.

Therefore the current parser is intentionally read-only. A future delete workflow must first establish the exact iOS 4.2.1 schema, checksum behavior, playlist implications, and a proven restore path. No delete operation will be added until it can make a verifiable consistent backup and update every required database correctly.
