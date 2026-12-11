#!/usr/bin/env python3
"""
Airbuds Music Catalog - interactive command-line application (Checkpoint 3)
CSE 111 Fall 2026 | Author: Andrew Li

Purpose
-------
An application layer that "hides" all SQL behind a numbered menu. The user picks
an operation, types in any arguments it needs, and the program runs a
parameterized query against the SQLite database and prints the result.

Safety against SQL injection
----------------------------
Every value typed by the user is passed to SQLite as a bound parameter
(a "?" placeholder), never pasted into the SQL text. The only pieces of SQL
that change at run time (a column name in search/update) come from fixed
dictionaries defined in this file, never from user input.

Run
---
    python airbuds_app.py                 (uses Checkpoint2-dbase.sqlite3 in this folder)
    python airbuds_app.py path/to/db      (use a different database file)

Requires only Python 3 (sqlite3 is in the standard library).
"""

import os
import sqlite3
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(HERE, "Checkpoint2-dbase.sqlite")
SEED_FILE = os.path.join(HERE, "seed.sql")  

# Fixed whitelists: the SQL column used for a search/update comes from here,
# never from raw user text.
SEARCH_FIELDS = {"1": ("Title", "song"), "2": ("Artist", "artist"),
                 "3": ("Album", "album"), "4": ("Genre", "genre")}
UPDATE_FIELDS = {"1": ("Title", "title"), "2": ("Genre", "genre"),
                 "3": ("Duration (seconds)", "duration")}

# View used by the search feature (joins Songs, Albums, and Artists).
CREATE_VIEW_SQL = """
    CREATE VIEW IF NOT EXISTS SongCatalog AS
    SELECT s.songID, s.title AS song, s.genre, s.duration,
           al.title AS album, ar.name AS artist
    FROM Songs s
    JOIN Albums al ON s.albumID = al.albumID
    JOIN Artists ar ON al.artistID = ar.artistID"""


# =============================================================================
# Database connection
# =============================================================================
def connect(db_path):
    """Open the database, enforce foreign keys, and make sure the view exists."""
    if not os.path.exists(db_path):
        sys.exit(f"Database file not found: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(CREATE_VIEW_SQL)
    conn.commit()
    return conn


def next_id(conn, table, column):
    """Return the next unused integer ID (table/column names are fixed in code)."""
    return conn.execute(f"SELECT COALESCE(MAX({column}), 0) + 1 FROM {table}").fetchone()[0]


# =============================================================================
# Input helpers (all validation happens here, before any SQL runs)
# =============================================================================
def ask_str(prompt, allow_empty=False):
    while True:
        text = input(prompt).strip()
        if text or allow_empty:
            return text
        print("  Input cannot be empty.")


def ask_int(prompt, minimum=None, maximum=None):
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if minimum is not None and value < minimum:
            print(f"  Must be at least {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"  Must be at most {maximum}.")
        else:
            return value


def ask_date(prompt):
    while True:
        text = input(prompt).strip()
        try:
            datetime.strptime(text, "%Y-%m-%d")
            return text
        except ValueError:
            print("  Use the format YYYY-MM-DD.")


def confirm(prompt):
    return input(prompt + " (y/n): ").strip().lower() == "y"


def print_table(headers, rows):
    """Print query results as an aligned text table."""
    if not rows:
        print("  (no rows)")
        return
    text_rows = [["" if v is None else str(v) for v in row] for row in rows]
    widths = [max(len(str(h)), *(len(r[i]) for r in text_rows))
              for i, h in enumerate(headers)]
    border = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    print(border)
    print("| " + " | ".join(str(h).ljust(w) for h, w in zip(headers, widths)) + " |")
    print(border)
    for r in text_rows:
        print("| " + " | ".join(v.ljust(w) for v, w in zip(r, widths)) + " |")
    print(border)
    print(f"  {len(rows)} row(s)")


# =============================================================================
# "Pick a record" helpers: search by name fragment, list matches, choose an ID
# =============================================================================
def pick_artist(conn, label="Artist"):
    frag = ask_str(f"{label} name contains (Enter to list all): ", allow_empty=True)
    rows = conn.execute(
        "SELECT artistID, name, country FROM Artists WHERE name LIKE ? ORDER BY name",
        (f"%{frag}%",)).fetchall()
    return _choose(rows, ["ID", "Name", "Country"], "artist")


def pick_album(conn):
    frag = ask_str("Album title contains (Enter to list all): ", allow_empty=True)
    rows = conn.execute(
        """SELECT al.albumID, al.title, ar.name, al.releaseDate
           FROM Albums al JOIN Artists ar ON al.artistID = ar.artistID
           WHERE al.title LIKE ? ORDER BY al.title COLLATE NOCASE""", (f"%{frag}%",)).fetchall()
    return _choose(rows, ["ID", "Album", "Artist", "Released"], "album")


def pick_song(conn):
    frag = ask_str("Song title contains (Enter to list all): ", allow_empty=True)
    rows = conn.execute(
        """SELECT s.songID, s.title, al.title, ar.name
           FROM Songs s JOIN Albums al ON s.albumID = al.albumID
                        JOIN Artists ar ON al.artistID = ar.artistID
           WHERE s.title LIKE ? ORDER BY s.title COLLATE NOCASE""", (f"%{frag}%",)).fetchall()
    return _choose(rows, ["ID", "Song", "Album", "Artist"], "song")


def _choose(rows, headers, noun):
    """Show the matches and make the user choose one of the listed IDs (0 cancels)."""
    if not rows:
        print(f"  No matching {noun}s.")
        return None
    print_table(headers, rows)
    valid = {r[0] for r in rows}
    while True:
        chosen = ask_int(f"Enter {noun} ID (0 to cancel): ", minimum=0)
        if chosen == 0:
            return None
        if chosen in valid:
            return chosen
        print("  Please choose an ID from the list above.")


# =============================================================================
# BROWSE & SEARCH (read-only queries)
# =============================================================================
def search_songs(conn):
    """Search the SongCatalog view by title, artist, album, or genre (LIKE ?)."""
    print("Search by: 1) Title  2) Artist  3) Album  4) Genre")
    choice = ask_str("Choice: ")
    if choice not in SEARCH_FIELDS:
        print("  Invalid choice.")
        return
    label, column = SEARCH_FIELDS[choice]          # column comes from the whitelist
    keyword = ask_str(f"{label} contains: ")
    rows = conn.execute(
        f"""SELECT song, artist, album, genre, duration FROM SongCatalog
            WHERE {column} LIKE ? ORDER BY artist, album, song""",
        (f"%{keyword}%",)).fetchall()
    print_table(["Song", "Artist", "Album", "Genre", "Seconds"], rows)


def album_tracklist(conn):
    """Show every song on one album, with all credited artists (correlated subquery)."""
    album_id = pick_album(conn)
    if album_id is None:
        return
    rows = conn.execute(
        """SELECT s.songID, s.title, s.genre, s.duration,
                  (SELECT GROUP_CONCAT(a.name, ', ')
                   FROM ArtistContributions ac JOIN Artists a ON ac.artistID = a.artistID
                   WHERE ac.songID = s.songID) AS credited_artists
           FROM Songs s WHERE s.albumID = ? ORDER BY s.songID""", (album_id,)).fetchall()
    print_table(["ID", "Song", "Genre", "Seconds", "Credited artists"], rows)


def artist_profile(conn):
    """Show an artist's details, albums, and every song they are credited on."""
    artist_id = pick_artist(conn)
    if artist_id is None:
        return
    info = conn.execute("SELECT name, country, debutYear FROM Artists WHERE artistID = ?",
                        (artist_id,)).fetchall()
    print("\nArtist:")
    print_table(["Name", "Country", "Debut year"], info)
    albums = conn.execute(
        "SELECT title, releaseDate FROM Albums WHERE artistID = ? ORDER BY releaseDate",
        (artist_id,)).fetchall()
    print("\nAlbums:")
    print_table(["Album", "Released"], albums)
    credits = conn.execute(
        """SELECT s.title, al.title,
                  CASE WHEN al.artistID = ac.artistID THEN 'Main' ELSE 'Featured' END
           FROM ArtistContributions ac
           JOIN Songs s ON ac.songID = s.songID
           JOIN Albums al ON s.albumID = al.albumID
           WHERE ac.artistID = ? ORDER BY al.releaseDate, s.songID""",
        (artist_id,)).fetchall()
    print("\nSong credits:")
    print_table(["Song", "Album", "Role"], credits)


def songs_longer_than(conn):
    """List songs longer than a number of seconds given by the user."""
    seconds = ask_int("Minimum length in seconds: ", minimum=0)
    rows = conn.execute(
        "SELECT song, artist, genre, duration FROM SongCatalog "
        "WHERE duration > ? ORDER BY duration DESC", (seconds,)).fetchall()
    print_table(["Song", "Artist", "Genre", "Seconds"], rows)


# =============================================================================
# REPORTS (aggregation, window functions, NOT EXISTS)
# =============================================================================
def genre_statistics(conn):
    """GROUP BY / HAVING: song count and duration statistics per genre."""
    minimum = ask_int("Only show genres with at least how many songs? ", minimum=1)
    rows = conn.execute(
        """SELECT genre, COUNT(*), ROUND(AVG(duration), 1), MIN(duration), MAX(duration)
           FROM Songs GROUP BY genre HAVING COUNT(*) >= ?
           ORDER BY COUNT(*) DESC, genre""", (minimum,)).fetchall()
    print_table(["Genre", "Songs", "Avg seconds", "Shortest", "Longest"], rows)


def top_songs_per_genre(conn):
    """CTE + ROW_NUMBER window function: the N longest songs in each genre."""
    n = ask_int("How many songs per genre? ", minimum=1)
    rows = conn.execute(
        """WITH ranked AS (
               SELECT genre, title, duration,
                      ROW_NUMBER() OVER (PARTITION BY genre ORDER BY duration DESC) AS rn
               FROM Songs)
           SELECT genre, rn, title, duration FROM ranked
           WHERE rn <= ? ORDER BY genre, rn""", (n,)).fetchall()
    print_table(["Genre", "Position", "Song", "Seconds"], rows)


def credit_leaderboard(conn):
    """DENSE_RANK window function: artists ranked by number of song credits."""
    rows = conn.execute(
        """SELECT a.name, COUNT(*) AS credits,
                  DENSE_RANK() OVER (ORDER BY COUNT(*) DESC) AS credit_rank
           FROM Artists a JOIN ArtistContributions ac ON a.artistID = ac.artistID
           GROUP BY a.artistID, a.name ORDER BY credit_rank, a.name""").fetchall()
    print_table(["Artist", "Song credits", "Rank"], rows)


def artists_without_albums(conn):
    """Correlated NOT EXISTS: artists who have never released an album."""
    rows = conn.execute(
        """SELECT a.name, a.country FROM Artists a
           WHERE NOT EXISTS (SELECT 1 FROM Albums al WHERE al.artistID = a.artistID)
           ORDER BY a.name""").fetchall()
    print_table(["Artist", "Country"], rows)


# =============================================================================
# CATALOG ADMIN (INSERT / UPDATE / DELETE)
# =============================================================================
def add_artist(conn):
    name = ask_str("Artist name: ")
    country = ask_str("Country (Enter to skip): ", allow_empty=True) or None
    year = ask_int("Debut year: ", minimum=1800, maximum=datetime.now().year)
    new_id = next_id(conn, "Artists", "artistID")
    conn.execute("INSERT INTO Artists (artistID, name, country, debutYear) VALUES (?, ?, ?, ?)",
                 (new_id, name, country, year))
    conn.commit()
    print(f"  Added artist '{name}' with ID {new_id}.")


def add_album(conn):
    artist_id = pick_artist(conn, "Album's artist:")
    if artist_id is None:
        return
    title = ask_str("Album title: ")
    released = ask_date("Release date (YYYY-MM-DD): ")
    new_id = next_id(conn, "Albums", "albumID")
    conn.execute("INSERT INTO Albums (albumID, title, releaseDate, artistID) VALUES (?, ?, ?, ?)",
                 (new_id, title, released, artist_id))
    conn.commit()
    print(f"  Added album '{title}' with ID {new_id}.")


def add_song(conn):
    """Insert a song AND credit the album's artist in one transaction."""
    album_id = pick_album(conn)
    if album_id is None:
        return
    title = ask_str("Song title: ")
    duration = ask_int("Duration in seconds: ", minimum=1)
    genres = [r[0] for r in conn.execute("SELECT DISTINCT genre FROM Songs ORDER BY genre")]
    print("  Existing genres: " + ", ".join(genres))
    genre = ask_str("Genre: ")
    album_artist, released = conn.execute(
        "SELECT artistID, releaseDate FROM Albums WHERE albumID = ?", (album_id,)).fetchone()
    new_id = next_id(conn, "Songs", "songID")
    try:
        conn.execute("INSERT INTO Songs (songID, title, duration, genre, albumID, releaseDate) "
                     "VALUES (?, ?, ?, ?, ?, ?)",
                     (new_id, title, duration, genre, album_id, released))
        conn.execute("INSERT INTO ArtistContributions (songID, artistID) VALUES (?, ?)",
                     (new_id, album_artist))
        conn.commit()
        print(f"  Added song '{title}' with ID {new_id} and credited the album's artist.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"  Could not add song (changes undone): {err}")


def credit_artist(conn):
    """Add a (song, artist) row to the many-to-many ArtistContributions table."""
    print("Choose the song:")
    song_id = pick_song(conn)
    if song_id is None:
        return
    print("Choose the artist to credit:")
    artist_id = pick_artist(conn)
    if artist_id is None:
        return
    exists = conn.execute("SELECT 1 FROM ArtistContributions WHERE songID = ? AND artistID = ?",
                          (song_id, artist_id)).fetchone()
    if exists:
        print("  That artist is already credited on this song.")
        return
    conn.execute("INSERT INTO ArtistContributions (songID, artistID) VALUES (?, ?)",
                 (song_id, artist_id))
    conn.commit()
    print("  Artist credited.")


def update_song(conn):
    song_id = pick_song(conn)
    if song_id is None:
        return
    print("Update: 1) Title  2) Genre  3) Duration")
    choice = ask_str("Choice: ")
    if choice not in UPDATE_FIELDS:
        print("  Invalid choice.")
        return
    label, column = UPDATE_FIELDS[choice]          # column comes from the whitelist
    if column == "duration":
        value = ask_int("New duration in seconds: ", minimum=1)
    else:
        value = ask_str(f"New {label.lower()}: ")
    conn.execute(f"UPDATE Songs SET {column} = ? WHERE songID = ?", (value, song_id))
    conn.commit()
    print("  Song updated.")


def update_artist_country(conn):
    artist_id = pick_artist(conn)
    if artist_id is None:
        return
    country = ask_str("New country: ")
    conn.execute("UPDATE Artists SET country = ? WHERE artistID = ?", (country, artist_id))
    conn.commit()
    print("  Artist updated.")


def delete_song(conn):
    """Delete a song. Its credits must be deleted first (foreign key), so both
    DELETEs run in one transaction."""
    song_id = pick_song(conn)
    if song_id is None:
        return
    if not confirm("Delete this song and its artist credits?"):
        print("  Cancelled.")
        return
    try:
        conn.execute("DELETE FROM ArtistContributions WHERE songID = ?", (song_id,))
        conn.execute("DELETE FROM Songs WHERE songID = ?", (song_id,))
        conn.commit()
        print("  Song deleted.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"  Could not delete (changes undone): {err}")


def delete_album(conn):
    """Delete an album along with its songs and their artist credits."""
    album_id = pick_album(conn)
    if album_id is None:
        return
    count = conn.execute("SELECT COUNT(*) FROM Songs WHERE albumID = ?",
                         (album_id,)).fetchone()[0]
    if not confirm(f"This album has {count} song(s). Delete the album and all its songs?"):
        print("  Cancelled.")
        return
    conn.execute("""DELETE FROM ArtistContributions
                    WHERE songID IN (SELECT songID FROM Songs WHERE albumID = ?)""",
                 (album_id,))
    conn.execute("DELETE FROM Songs WHERE albumID = ?", (album_id,))
    conn.execute("DELETE FROM Albums WHERE albumID = ?", (album_id,))
    conn.commit()
    print("  Album deleted.")


def delete_artist(conn):
    """Delete an artist only if they have no albums (otherwise albums would be orphaned)."""
    artist_id = pick_artist(conn)
    if artist_id is None:
        return
    albums = conn.execute("SELECT COUNT(*) FROM Albums WHERE artistID = ?",
                          (artist_id,)).fetchone()[0]
    if albums > 0:
        print(f"  Cannot delete: this artist has {albums} album(s).")
        return
    if not confirm("Delete this artist and their song credits?"):
        print("  Cancelled.")
        return
    try:
        conn.execute("DELETE FROM ArtistContributions WHERE artistID = ?", (artist_id,))
        conn.execute("DELETE FROM Artists WHERE artistID = ?", (artist_id,))
        conn.commit()
        print("  Artist deleted.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"  Could not delete (changes undone): {err}")


def reset_demo_data(conn):
    """Drop every table and rebuild the original sample data from the seed file."""
    if not os.path.exists(SEED_FILE):
        print("  Seed file Checkpoint2-seed.sql not found next to this program.")
        return
    if not confirm("This erases all changes and restores the original data. Continue?"):
        print("  Cancelled.")
        return
    conn.execute("PRAGMA foreign_keys = OFF")
    conn.executescript("DROP VIEW IF EXISTS SongCatalog; "
                       "DROP TABLE IF EXISTS ArtistContributions; "
                       "DROP TABLE IF EXISTS Songs; DROP TABLE IF EXISTS Albums; "
                       "DROP TABLE IF EXISTS Artists;")
    with open(SEED_FILE, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(CREATE_VIEW_SQL)
    conn.commit()
    print("  Demo data restored.")


# =============================================================================
# Menu
# =============================================================================
MENU = """
==================== AIRBUDS MUSIC CATALOG ====================
 BROWSE & SEARCH
   1. Search songs (title / artist / album / genre)
   2. View an album's track list
   3. View an artist's profile (albums and credits)
   4. Songs longer than a given length
 REPORTS
   5. Genre statistics
   6. Longest songs in each genre
   7. Artist credit leaderboard
   8. Artists with no albums
 CATALOG ADMIN (changes data)
   9. Add an artist
  10. Add an album
  11. Add a song (and credit its main artist)
  12. Credit an additional artist on a song
  13. Update a song
  14. Update an artist's country
  15. Delete a song
  16. Delete an artist
  17. Delete an album
  18. Reset demo data
   0. Exit
================================================================"""

ACTIONS = {"1": search_songs, "2": album_tracklist, "3": artist_profile,
           "4": songs_longer_than, "5": genre_statistics, "6": top_songs_per_genre,
           "7": credit_leaderboard, "8": artists_without_albums, "9": add_artist,
           "10": add_album, "11": add_song, "12": credit_artist, "13": update_song,
           "14": update_artist_country, "15": delete_song, "16": delete_artist,
           "17": delete_album, "18": reset_demo_data}


def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else DB_FILE
    conn = connect(db_path)
    try:
        while True:
            print(MENU)
            choice = input("Select an option: ").strip()
            if choice == "0":
                break
            action = ACTIONS.get(choice)
            if action is None:
                print("  Invalid option. Please enter a number from the menu.")
                continue
            print()
            try:
                action(conn)
            except sqlite3.Error as err:        # unexpected database problem
                conn.rollback()
                print(f"  Database error: {err}")
            input("\nPress Enter to return to the menu...")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        conn.close()
        print("Goodbye!")


if __name__ == "__main__":
    main()