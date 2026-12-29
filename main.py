

from http.server import HTTPServer, BaseHTTPRequestHandler
import os
import sys
from urllib.parse import urlparse, unquote, quote
import hashlib
import base64
import secrets
import sqlite3
import json
import re
import time
from datetime import datetime, timezone, timedelta
from collections import deque
from html import escape as html_escape
from http.cookies import SimpleCookie, CookieError

# MUCYO MOVIES browser tab icon (original multi-size ICO).
FAVICON_ICO = base64.b64decode(
    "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"
    "cYjPWjkOAP8D3Kb16yHQ53oAAAAASUVORK5CYII="
)

sessions = {}
watchlist_removals = {}
ACCOUNT_AVATARS = {
    "🎬": "Cinema", "🦁": "Lion", "🐼": "Panda", "🚀": "Rocket",
    "🦊": "Fox", "⭐": "Star", "🍿": "Popcorn"
}
SQLITE_PATH = os.environ.get("MUCYO_DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mucyo_users.db"))
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
MIGRATION_MODE = "--migrate" in sys.argv[1:]
if MIGRATION_MODE and not DATABASE_URL:
    import getpass
    DATABASE_URL = getpass.getpass("PostgreSQL connection string (hidden): ").strip()
if MIGRATION_MODE and not DATABASE_URL:
    raise SystemExit("Migration stopped: no database connection string was provided.")
if os.environ.get("RENDER") and not DATABASE_URL:
    raise SystemExit("DATABASE_URL is required on Render to protect persistent movie and account data.")

USE_POSTGRES = bool(DATABASE_URL)
INTEGRITY_ERRORS = (sqlite3.IntegrityError,)
if USE_POSTGRES:
    if not DATABASE_URL.startswith(("postgresql://", "postgres://")):
        raise SystemExit("DATABASE_URL must be a PostgreSQL connection URL.")
    try:
        import psycopg
        from psycopg.conninfo import conninfo_to_dict
    except ImportError:
        raise SystemExit('Install the PostgreSQL driver first: python -m pip install "psycopg[binary]"')
    INTEGRITY_ERRORS += (psycopg.IntegrityError,)
    try:
        connection_options = conninfo_to_dict(DATABASE_URL)
    except psycopg.Error:
        raise SystemExit("Invalid PostgreSQL connection string. Check the database provider's connection settings.")
    if connection_options.get("sslmode") in ("disable", "allow", "prefer"):
        raise SystemExit("An encrypted PostgreSQL connection is required. Use sslmode=require or verify-full.")
    if connection_options.get("sslmode") not in (None, "require", "verify-ca", "verify-full"):
        raise SystemExit("Unsupported PostgreSQL TLS mode.")
    DB_SSLMODE = connection_options.get("sslmode", "require")


class DatabaseCursor:
    """Small adapter for this application's fixed, parameterized SQL statements."""
    def __init__(self, cursor):
        self.raw = cursor

    def execute(self, query, params=()):
        if USE_POSTGRES:
            # All SQL statements are defined by the application. User values
            # are passed separately and never interpreted as SQL.
            query = query.replace("?", "%s")
        self.raw.execute(query, params)
        return self

    def executemany(self, query, params):
        if USE_POSTGRES:
            query = query.replace("?", "%s")
        self.raw.executemany(query, params)
        return self

    def fetchone(self):
        return self.raw.fetchone()

    def fetchall(self):
        return self.raw.fetchall()

    @property
    def description(self):
        return self.raw.description


class DatabaseConnection:
    def __init__(self, connection):
        self.raw = connection

    def cursor(self):
        return DatabaseCursor(self.raw.cursor())

    def execute(self, query, params=()):
        return self.cursor().execute(query, params)

    def executemany(self, query, params):
        return self.cursor().executemany(query, params)

    def commit(self):
        self.raw.commit()

    def close(self):
        self.raw.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        try:
            if exc_type is None:
                self.raw.commit()
            else:
                self.raw.rollback()
        finally:
            self.raw.close()


def get_database():
    if USE_POSTGRES:
        raw = psycopg.connect(DATABASE_URL, sslmode=DB_SSLMODE, connect_timeout=12)
        db = DatabaseConnection(raw)
        try:
            # Keep app tables outside the public schema exposed by many
            # hosted database APIs. Never put account tables in a public API.
            db.execute("SET search_path TO mucyo_movies")
        except Exception:
            db.close()
            raise
        return db
    return DatabaseConnection(sqlite3.connect(SQLITE_PATH, timeout=10))


ID_TYPE = "BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY" if USE_POSTGRES else "INTEGER PRIMARY KEY AUTOINCREMENT"


def create_database():
    with get_database() as db:
        if USE_POSTGRES:
            db.execute("CREATE SCHEMA IF NOT EXISTS mucyo_movies")
            db.execute("REVOKE ALL ON SCHEMA mucyo_movies FROM PUBLIC")
            db.execute("SET search_path TO mucyo_movies")
        db.execute(f"""
            CREATE TABLE IF NOT EXISTS users (
                id {ID_TYPE},
                profile_name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                avatar TEXT DEFAULT '🎬'
            )
        """)
        if USE_POSTGRES:
            db.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar TEXT DEFAULT '🎬'")
        else:
            columns = {row[1] for row in db.execute("PRAGMA table_info(users)").fetchall()}
            if "avatar" not in columns:
                db.execute("ALTER TABLE users ADD COLUMN avatar TEXT DEFAULT '🎬'")
        db.execute(f"""
            CREATE TABLE IF NOT EXISTS watchlist (
                id {ID_TYPE},
                username TEXT NOT NULL,
                movie_title TEXT NOT NULL,
                UNIQUE(username, movie_title)
            )
        """)


DEFAULT_MOVIES = [('Big Buck Bunny', 'animation', 'A fun animated adventure.', 'https://upload.wikimedia.org/wikipedia/commons/c/c5/Big_buck_bunny_poster_big.jpg', 'YE7VzlLtp-4', 'https://www.w3schools.com/html/mov_bbb.mp4', '', '', 1), ('Elephants Dream', 'animation', 'Explore a mysterious animated world.', 'https://upload.wikimedia.org/wikipedia/commons/0/0c/ElephantsDreamPoster.jpg', 'TLkA0RELQ1g', 'https://storage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4', '', '', 2), ('Sintel', 'adventure', 'A fantasy adventure.', 'https://upload.wikimedia.org/wikipedia/commons/8/8f/Sintel_poster.jpg', 'eRsGyueVLvQ', 'https://storage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4', '', '', 3), ('The Lion King', 'adventure', '', '', '', '/videos/lionking.mp4', '', '', 0), ('Finding Nemo', 'adventure', 'A clownfish travels across the ocean to find his missing son.', '', 'SPHfeNgogVs', '/videos/findingnemo.mp4', '2003', '100 minutes', 12), ('Toy Story', 'comedy', 'Toys come to life when humans are not around.', '', '4KPTXpQehio', '/videos/toystory.mp4', '1995', '81 minutes', 11), ('Shrek', 'comedy', 'An ogre goes on an adventure to rescue a princess.', '', '', '/videos/shrek.mp4', '2001', '90 minutes', 0), ('Cars', 'adventure', 'A racing car discovers friendship in a small town.', '', '', '/videos/cars.mp4', '2006', '117 minutes', 0), ('Frozen', 'adventure', 'Two sisters face an icy adventure in their kingdom.', '/posters/frozen.jpg', 'QpYMGqMPYlY', '/videos/frozen.mp4', '2013', '102 minutes', 4), ('Moana', 'adventure', 'An ocean adventure.', '/posters/moana.jpg', 'LKFuXETZUsI', '/videos/moana.mp4', '', '', 15), ('Coco', 'adventure', 'A musical family adventure.', '/posters/coco.jpg', 'awzWdtCezDo', '/videos/coco.mp4', '', '', 17), ('The Incredibles', 'action', 'A superhero family adventure.', '', 'SOKY7XyOHTA', '/videos/incredibles.mp4', '', '', 16), ('Madagascar', 'comedy', '', '', '', '/videos/madagascar.mp4', '', '', 0), ('Kung Fu Panda', 'action', '', '/posters/kungfupanda.jpg', '', '/videos/kungfupanda.mp4', '', '', 0), ('Ratatouille', 'comedy', 'A cooking adventure.', '', 'niD-jahFURU', '/videos/ratatouille.mp4', '', '', 13), ('Up', 'adventure', 'An unforgettable adventure.', '/posters/up.jpg', 'HWEW_qTLSEE', '/videos/up.mp4', '', '', 10), ('WALL-E', 'adventure', "A robot's space adventure.", '', 'alIq_wG9FNk', '/videos/walle.mp4', '', '', 9), ('Monsters Inc', 'comedy', '', '', '', '/videos/monstersinc.mp4', '', '', 0), ('Despicable Me', 'comedy', '', '', '', '/videos/despicableme.mp4', '', '', 0), ('How to Train Your Dragon', 'adventure', '', '', '', '/videos/dragon.mp4', '', '', 0), ('The Croods', 'adventure', '', '', '', '/videos/croods.mp4', '', '', 0), ('Ice Age', 'comedy', '', '/posters/iceage.jpg', '', '/videos/iceage.mp4', '', '', 0), ('Tangled', 'adventure', '', '', '', '/videos/tangled.mp4', '', '', 0), ('Puss in Boots', 'adventure', '', '', '', '/videos/pussinboots.mp4', '', '', 0), ('The Secret Life of Pets', 'comedy', '', '', '', '/videos/secretlife.mp4', '', '', 0), ('Sing', 'comedy', '', '', '', '/videos/sing.mp4', '', '', 0), ('Brave', 'adventure', 'A courageous adventure.', '', 'SJdtPSruy48', '/videos/brave.mp4', '', '', 14), ('The Good Dinosaur', 'adventure', '', '', '', '/videos/gooddinosaur.mp4', '', '', 0), ('Inside Out', 'comedy', '', '', '', '/videos/insideout.mp4', '', '', 0), ('Inside Out 2', 'comedy', '', '', '', '/videos/insideout2.mp4', '', '', 0), ('Elemental', 'adventure', '', '', '', '/videos/elemental.mp4', '', '', 0), ('Encanto', 'adventure', 'A magical family adventure.', '', 'a6h3pj76rQY', '/videos/encanto.mp4', '', '', 5), ('The Bad Guys', 'comedy', '', '', '', '/videos/badguys.mp4', '', '', 0), ('Megamind', 'comedy', '', '', '', '/videos/megamind.mp4', '', '', 0), ('Hotel Transylvania', 'comedy', '', '', '', '/videos/hoteltransylvania.mp4', '', '', 0), ('Rio', 'adventure', '', '', '', '/videos/rio.mp4', '', '', 0), ('The Angry Birds Movie', 'comedy', '', '', '', '/videos/angrybirds.mp4', '', '', 0), ('The Lorax', 'adventure', '', '', '', '/videos/lorax.mp4', '', '', 0), ('Minions', 'comedy', '', '', '', '/videos/minions.mp4', '', '', 0), ('Lightyear', 'adventure', '', '', '', '/videos/lightyear.mp4', '', '', 0), ('Onward', 'adventure', '', '', '', '/videos/onward.mp4', '', '', 0), ('Luca', 'adventure', '', '', '', '/videos/luca.mp4', '', '', 0), ('The Super Mario Bros. Movie', 'adventure', 'A gaming adventure.', '', 'TnGl01FkMMo', '/videos/mario.mp4', '', '', 8), ('Spider-Man: Into the Spider-Verse', 'action', 'A superhero adventure.', '', 'g4Hbz2jLxvQ', '/videos/spiderman.mp4', '', '', 6), ('Spider-Man: Across the Spider-Verse', 'action', 'A superhero adventure.', '', 'cqGjhVJWtEg', '/videos/spiderman2.mp4', '', '', 7), ('The Lego Movie', 'comedy', 'A brick-built adventure.', '', 'fZ_J8p5R9d0', '/videos/lego.mp4', '', '', 19), ('The Lego Batman Movie', 'comedy', '', '', '', '/videos/legobatman.mp4', '', '', 0), ('Paddington', 'comedy', '', '', '', '/videos/paddington.mp4', '', '', 0), ('Paddington 2', 'comedy', '', '', '', '/videos/paddington2.mp4', '', '', 0), ('The Jungle Book', 'adventure', '', '', '', '/videos/junglebook.mp4', '', '', 0), ('Mulan', 'action', '', '', '', '/videos/mulan.mp4', '', '', 0), ('Aladdin', 'adventure', '', '', '', '/videos/aladdin.mp4', '', '', 0), ('Beauty and the Beast', 'adventure', '', '', '', '/videos/beautybeast.mp4', '', '', 0), ('The Little Mermaid', 'adventure', '', '', '', '/videos/mermaid.mp4', '', '', 0), ('Zootopia', 'comedy', 'An animal city adventure.', '', 'jWM0ct-OLsM', '/videos/zootopia.mp4', '', '', 18), ('Wreck-It Ralph', 'comedy', '', '', '', '/videos/ralph.mp4', '', '', 0), ('Ralph Breaks the Internet', 'comedy', '', '', '', '/videos/ralph2.mp4', '', '', 0), ('Bolt', 'adventure', '', '', '', '/videos/bolt.mp4', '', '', 0), ('Chicken Run', 'comedy', '', '', '', '/videos/chickenrun.mp4', '', '', 0), ('The Peanuts Movie', 'comedy', '', '', '', '/videos/peanuts.mp4', '', '', 0), ('Ferdinand', 'comedy', '', '', '', '/videos/ferdinand.mp4', '', '', 0), ('The Boss Baby', 'comedy', '', '', '', '/videos/bossbaby.mp4', '', '', 0), ('The Boss Baby: Family Business', 'comedy', '', '', '', '/videos/bossbaby2.mp4', '', '', 0), ('Trolls', 'comedy', '', '', '', '/videos/trolls.mp4', '', '', 0), ('Trolls World Tour', 'comedy', '', '', '', '/videos/trolls2.mp4', '', '', 0), ('The SpongeBob Movie', 'comedy', '', '', '', '/videos/spongebob.mp4', '', '', 0), ('Sonic the Hedgehog', 'adventure', '', '', '', '/videos/sonic.mp4', '', '', 0), ('Sonic the Hedgehog 2', 'adventure', '', '', '', '/videos/sonic2.mp4', '', '', 0), ('Sonic the Hedgehog 3', 'adventure', '', '', '', '/videos/sonic3.mp4', '', '', 0), ('The Mitchells vs. the Machines', 'comedy', '', '', '', '/videos/mitchells.mp4', '', '', 0), ('The Sea Beast', 'adventure', '', '', '', '/videos/seabeast.mp4', '', '', 0), ('Nimona', 'adventure', '', '', '', '/videos/nimona.mp4', '', '', 0), ('Klaus', 'adventure', '', '', '', '/videos/klaus.mp4', '', '', 0), ('The Polar Express', 'adventure', '', '', '', '/videos/polarexpress.mp4', '', '', 0), ('Arthur Christmas', 'comedy', '', '', '', '/videos/arthurchristmas.mp4', '', '', 0), ('Rise of the Guardians', 'adventure', '', '', '', '/videos/guardians.mp4', '', '', 0), ('Over the Hedge', 'comedy', '', '', '', '/videos/hedge.mp4', '', '', 0), ('Bee Movie', 'comedy', '', '', '', '/videos/beemovie.mp4', '', '', 0), ('The Adventures of Tintin', 'adventure', '', '', '', '/videos/tintin.mp4', '', '', 0), ('Cloudy with a Chance of Meatballs', 'comedy', '', '', '', '/videos/cloudy.mp4', '', '', 0), ('Cloudy with a Chance of Meatballs 2', 'comedy', '', '', '', '/videos/cloudy2.mp4', '', '', 0), ('The Princess and the Frog', 'adventure', '', '', '', '/videos/princessfrog.mp4', '', '', 0), ("The Emperor's New Groove", 'comedy', '', '', '', '/videos/emperor.mp4', '', '', 0), ('Atlantis: The Lost Empire', 'adventure', '', '', '', '/videos/atlantis.mp4', '', '', 0), ('Treasure Planet', 'adventure', '', '', '', '/videos/treasureplanet.mp4', '', '', 0), ('Spirit: Stallion of the Cimarron', 'adventure', '', '', '', '/videos/spirit.mp4', '', '', 0), ('The Iron Giant', 'adventure', '', '', '', '/videos/irongiant.mp4', '', '', 0), ('Coraline', 'adventure', '', '', '', '/videos/coraline.mp4', '', '', 0), ('ParaNorman', 'comedy', '', '', '', '/videos/paranorman.mp4', '', '', 0), ('The Boxtrolls', 'adventure', '', '', '', '/videos/boxtrolls.mp4', '', '', 0), ('The Addams Family', 'comedy', '', '', '', '/videos/addams.mp4', '', '', 0), ('The Addams Family 2', 'comedy', '', '', '', '/videos/addams2.mp4', '', '', 0), ('The Wild Robot', 'adventure', '', '', '', '/videos/wildrobot.mp4', '', '', 0), ('Migration', 'adventure', '', '', '', '/videos/migration.mp4', '', '', 0), ('Ruby Gillman: Teenage Kraken', 'comedy', '', '', '', '/videos/rubygillman.mp4', '', '', 0), ('Wish', 'adventure', '', '', '', '/videos/wish.mp4', '', '', 0), ('The Garfield Movie', 'comedy', '', '', '', '/videos/garfield.mp4', '', '', 0), ('PAW Patrol: The Movie', 'adventure', '', '', '', '/videos/pawpatrol.mp4', '', '', 0), ('PAW Patrol: The Mighty Movie', 'adventure', '', '', '', '/videos/pawpatrol2.mp4', '', '', 0)]

# Create tables once; import starter movies only if no catalog was imported before.
def initialize_catalog(seed=True):
    title_type = "TEXT NOT NULL" if USE_POSTGRES else "TEXT NOT NULL COLLATE NOCASE UNIQUE"
    with get_database() as db:
        db.execute(f"""CREATE TABLE IF NOT EXISTS admin_catalog (
            id {ID_TYPE},
            title {title_type},
            genre TEXT NOT NULL,
            summary TEXT NOT NULL DEFAULT '',
            poster TEXT NOT NULL DEFAULT '',
            trailer TEXT NOT NULL DEFAULT '',
            video TEXT NOT NULL DEFAULT '',
            date TEXT NOT NULL DEFAULT '',
            duration TEXT NOT NULL DEFAULT '',
            featured_rank INTEGER NOT NULL DEFAULT 0
        )""")
        if USE_POSTGRES:
            db.execute("CREATE UNIQUE INDEX IF NOT EXISTS admin_catalog_title_ci ON admin_catalog (lower(title))")
        db.execute("CREATE TABLE IF NOT EXISTS admin_catalog_meta (key TEXT PRIMARY KEY)")
        # Additive upgrade: the existing catalog, accounts, and watchlists stay intact.
        db.execute("""CREATE TABLE IF NOT EXISTS trailer_launch_daily (
            movie_id BIGINT NOT NULL REFERENCES admin_catalog(id) ON DELETE CASCADE,
            launch_date TEXT NOT NULL,
            launches BIGINT NOT NULL DEFAULT 0 CHECK (launches >= 0),
            PRIMARY KEY (movie_id, launch_date)
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS trailer_launch_date_idx ON trailer_launch_daily (launch_date)")
        db.execute("DELETE FROM trailer_launch_daily WHERE launch_date < ?", (launch_cutoff(30),))
        if seed and not db.execute("SELECT 1 FROM admin_catalog_meta WHERE key='seeded'").fetchone():
            db.executemany("""INSERT INTO admin_catalog
                (title,genre,summary,poster,trailer,video,date,duration,featured_rank)
                VALUES (?,?,?,?,?,?,?,?,?)""", DEFAULT_MOVIES)
            db.execute("INSERT INTO admin_catalog_meta VALUES ('seeded')")


def launch_cutoff(days):
    return (datetime.now(timezone.utc).date() - timedelta(days=days - 1)).isoformat()


def get_catalog():
    with get_database() as db:
        cursor = db.execute("""SELECT movie.*,
            COALESCE(recent.launches_7d, 0) AS launches_7d
            FROM admin_catalog AS movie
            LEFT JOIN (
                SELECT movie_id, CAST(SUM(launches) AS BIGINT) AS launches_7d
                FROM trailer_launch_daily
                WHERE launch_date >= ? AND launch_date <= ?
                GROUP BY movie_id
            ) AS recent ON recent.movie_id = movie.id
            ORDER BY movie.id""", (launch_cutoff(7), launch_cutoff(1)))
        fields = [column[0] for column in cursor.description]
        return [dict(zip(fields, row)) for row in cursor.fetchall()]


launch_attempts = deque()
last_launch_prune = None


def record_trailer_launch(movie_id):
    """Record only an aggregate per movie and UTC calendar day."""
    global last_launch_prune
    now = time.monotonic()
    while launch_attempts and now - launch_attempts[0] >= 60:
        launch_attempts.popleft()
    # Lightweight service-wide throttle. No IP addresses or viewer IDs are stored.
    if len(launch_attempts) >= 120:
        return 429
    launch_attempts.append(now)
    today = launch_cutoff(1)
    with get_database() as db:
        if last_launch_prune != today:
            db.execute("DELETE FROM trailer_launch_daily WHERE launch_date < ?", (launch_cutoff(30),))
        row = db.execute("""INSERT INTO trailer_launch_daily (movie_id, launch_date, launches)
            SELECT id, ?, 1 FROM admin_catalog WHERE id=? AND trailer<>''
            ON CONFLICT (movie_id, launch_date) DO UPDATE SET
                launches = trailer_launch_daily.launches + 1
            RETURNING movie_id""", (today, movie_id)).fetchone()
    last_launch_prune = today
    return 204 if row else 404


def read_migration_source(path, include_accounts=False):
    # Open read-only: migrating cannot alter or erase the existing local data.
    from pathlib import Path
    source = Path(path).resolve()
    if not source.is_file():
        raise ValueError("Local SQLite database was not found.")
    connection = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
    try:
        if not connection.execute("SELECT 1 FROM admin_catalog_meta WHERE key='seeded'").fetchone():
            raise ValueError("Local catalog has not been initialized.")
        movies = connection.execute("""SELECT title,genre,summary,poster,trailer,video,date,duration,featured_rank
            FROM admin_catalog ORDER BY id""").fetchall()
        accounts = []
        watchlist = []
        if include_accounts:
            accounts = connection.execute("SELECT profile_name,username,password_hash,salt,avatar FROM users ORDER BY id").fetchall()
            watchlist = connection.execute("SELECT username,movie_title FROM watchlist ORDER BY id").fetchall()
        return movies, accounts, watchlist
    finally:
        connection.close()


def migrate_local_to_cloud(path, include_accounts=False):
    if not USE_POSTGRES:
        raise ValueError("A PostgreSQL database is required for migration.")
    movies, accounts, watchlist = read_migration_source(path, include_accounts)
    with get_database() as db:
        # Refuse to overwrite any previously initialized or populated database.
        if (db.execute("SELECT 1 FROM admin_catalog_meta WHERE key='seeded'").fetchone()
            or db.execute("SELECT 1 FROM admin_catalog LIMIT 1").fetchone()
            or db.execute("SELECT 1 FROM users LIMIT 1").fetchone()
            or db.execute("SELECT 1 FROM watchlist LIMIT 1").fetchone()):
            raise ValueError("Destination already contains data. Migration stopped to avoid overwriting it.")
        if movies:
            db.executemany("""INSERT INTO admin_catalog
                (title,genre,summary,poster,trailer,video,date,duration,featured_rank)
                VALUES (?,?,?,?,?,?,?,?,?)""", movies)
        if accounts:
            db.executemany("INSERT INTO users (profile_name,username,password_hash,salt,avatar) VALUES (?,?,?,?,?)", accounts)
        if watchlist:
            db.executemany("INSERT INTO watchlist (username,movie_title) VALUES (?,?)", watchlist)
        db.execute("INSERT INTO admin_catalog_meta VALUES ('seeded')")
    return len(movies), len(accounts), len(watchlist)


# Existing open demo/sample links from the user's catalog. No media is downloaded
# by this application to check them. Extra local video files are opt-in.
EXISTING_DEMO_LINKS = frozenset(row[5] for row in DEFAULT_MOVIES[:3])
try:
    authorized_raw = json.loads(os.environ.get("MUCYO_AUTHORIZED_VIDEO_TITLES", "[]"))
    AUTHORIZED_LOCAL_VIDEO_TITLES = frozenset(title for title in authorized_raw if isinstance(title, str)) if isinstance(authorized_raw, list) else frozenset()
except (ValueError, TypeError):
    AUTHORIZED_LOCAL_VIDEO_TITLES = frozenset()


def video_is_available(movie):
    video = movie.get("video", "")
    if video and video in EXISTING_DEMO_LINKS:
        return True  # Existing sample link; remote availability is not guaranteed.
    if movie.get("title") not in AUTHORIZED_LOCAL_VIDEO_TITLES:
        return False
    if not re.fullmatch(r"/videos/[A-Za-z0-9_.-]+\.mp4", video, re.I):
        return False
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos", os.path.basename(video))
    return os.path.isfile(path)


def homepage_html():
    # Prevent imported data from terminating the script element.
    catalog = get_catalog()
    for movie in catalog:
        movie["video_available"] = video_is_available(movie)
    payload = json.dumps(catalog, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return html.replace("__MUCYO_CATALOG_JSON__", payload, 1)


ADMIN_PASSWORD = os.environ.get("MUCYO_ADMIN_PASSWORD", "")
ADMIN_ENABLED = len(ADMIN_PASSWORD) >= 12
admin_sessions = {}
admin_attempts = []
ADMIN_GENRES = ("action", "comedy", "adventure", "animation")


def valid_poster(value):
    if not value:
        return True
    if re.fullmatch(r"/posters/[A-Za-z0-9_.-]+\.(?:jpg|jpeg|png|webp)", value, re.I):
        return True
    try:
        parsed = urlparse(value)
        return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password and not any(c in value for c in ('"', "'", "<", ">", "\\", "\n", "\r", " "))
    except ValueError:
        return False


def admin_document(title, content):
    return """<!doctype html><html lang="en"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>""" + html_escape(title) + """ · MUCYO MOVIES</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico?v=mucyo1">
    <style>
    *{box-sizing:border-box}body{background:#0b111d;color:#eef2fa;margin:0;font:15px/1.6 Arial,sans-serif}
    header{background:#111c2b;border-bottom:1px solid #283548;padding:18px 5%;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
    .brand{font-size:20px;font-weight:800;letter-spacing:.6px;color:#f0f5ff}
    a{color:#a5c9ff;text-decoration:none}a:hover{text-decoration:underline}
    main{max-width:1080px;margin:35px auto;padding:0 18px 50px}
    .panel{background:#141f30;border:1px solid #2b3c52;border-radius:14px;padding:24px;margin:16px 0}
    .compact{max-width:480px;margin:50px auto}
    h1{font-size:30px;line-height:1.2;margin:0 0 8px}h2{font-size:19px;margin:0 0 15px}
    p{margin:0 0 15px}.muted{color:#a6b3c6}.notice{padding:12px 16px;background:#182d45;border-radius:8px;margin:16px 0}
    .error{background:#402128;color:#ffd2d6}label{display:block;font-weight:bold;margin:12px 0 5px}
    input,select,textarea{font:inherit;color:#f6f8ff;background:#0d1624;border:1px solid #40546e;border-radius:7px;padding:10px;width:100%}
    input:focus,select:focus,textarea:focus{outline:2px solid #7cb5ff;outline-offset:1px}
    textarea{min-height:85px;resize:vertical}button,.btn{font:inherit;font-weight:bold;display:inline-block;padding:9px 15px;border:0;border-radius:7px;background:#6ba6ee;color:#091523;cursor:pointer;text-decoration:none}
    .secondary{background:#283a52;color:#f1f6ff}.danger{background:#4d2631;color:#ffdde4}
    .actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:18px}
    .toolbar{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}
    .fields{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}
    .table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;min-width:530px}th,td{text-align:left;padding:12px;border-bottom:1px solid #2b3b50}
    th{color:#a6b3c6;font-size:13px}td a{white-space:nowrap}.count{color:#a6caff}
    .inline{display:inline;margin:0}small{color:#a6b3c6}
    @media(max-width:650px){.fields{grid-template-columns:1fr}.panel{padding:17px}h1{font-size:25px}}
    </style></head><body><header><span class="brand">MUCYO MOVIES / Admin</span><a href="/">View website</a></header>
    <main>""" + content + "</main></body></html>"

html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>MUCYO MOVIES</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico?v=mucyo1">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>
(function () {
    const root = document.documentElement;
    const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const started = performance.now();
    const minimum = reduced ? 0 : 750;
    let dismissed = false;
    let finished = false;
    let finishTimer;
    let fadeTimer;
    let safetyTimer;
    function dismiss() {
        if (dismissed) return;
        dismissed = true;
        clearTimeout(finishTimer);
        clearTimeout(fadeTimer);
        clearTimeout(safetyTimer);
        root.classList.remove("mucyo-loading", "mucyo-loaded");
    }
    function ready() {
        if (dismissed || finished) return;
        finished = true;
        finishTimer = setTimeout(function () {
            if (dismissed) return;
            if (reduced) { dismiss(); return; }
            const status = document.getElementById("mucyoSplashStatus");
            if (status) status.textContent = "Ready";
            root.classList.add("mucyo-loaded");
            fadeTimer = setTimeout(dismiss, 230);
        }, Math.max(0, minimum - (performance.now() - started)));
    }
    // Register the escape routes before revealing the overlay. If scripting is
    // disabled, the splash is hidden by default and normal content is visible.
    safetyTimer = setTimeout(dismiss, 4500);
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", ready, {once:true});
    } else {
        ready();
    }
    window.addEventListener("pageshow", function (event) {
        if (event.persisted) dismiss();
    });
    root.classList.add("mucyo-loading");
})();
</script>

<style>
* {
    box-sizing: border-box;
}

body {
    background: #080808;
    color: white;
    font-family: Arial, sans-serif;
    margin: 0;
}

header {
    background: #080808;
    padding: 22px 5%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #252525;
}

.logo {
    color: #e50914;
    font-size: 28px;
    font-weight: bold;
}

nav a {
    color: white;
    text-decoration: none;
    margin-left: 20px;
}

button {
    background: #e50914;
    color: white;
    border: none;
    padding: 13px 24px;
    border-radius: 5px;
    cursor: pointer;
    font-weight: bold;
}

button:hover {
    background: #b20710;
}

.search {
    padding: 30px 5% 10px;
}

input {
    width: 100%;
    max-width: 500px;
    padding: 15px;
    background: #202020;
    color: white;
    border: 1px solid #444;
    border-radius: 6px;
    font-size: 16px;
}

h2 {
    margin: 30px 5% 15px;
}

.trending-section {
    padding: 16px 5% 24px;
    margin: 0 0 10px;
}
.trending-heading {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 6px 18px;
    margin-bottom: 15px;
}
.trending-heading h2 { margin: 0; font-size: 25px; }
.trending-heading .trending-period { color: #a8b9cc; font-size: 13px; }
.trending-empty {
    padding: 20px;
    margin: 0;
    border: 1px solid #26354b;
    border-radius: 12px;
    color: #b8c8dc;
    background: #0e192a;
}
.trending-rail {
    display: grid;
    grid-auto-flow: column;
    grid-auto-columns: minmax(150px, 190px);
    overflow-x: auto;
    gap: 16px;
    padding: 4px 2px 14px;
    scroll-snap-type: x proximity;
    scrollbar-color: #405575 #101825;
}
.trending-card {
    background: linear-gradient(145deg, #172b49, #071326);
    border: 1px solid rgba(77,166,255,.28);
    color: #eef4fc;
    border-radius: 12px;
    padding: 9px;
    font: inherit;
    text-align: left;
    display: flex;
    flex-direction: column;
    gap: 8px;
    scroll-snap-align: start;
    min-width: 0;
}
.trending-rail[hidden], .trending-empty[hidden] { display: none; }
.trending-card:hover { background: #1b3458; border-color: #4da6ff; }
.trending-card:focus-visible { outline: 2px solid #78b7ff; outline-offset: 2px; }
.trending-card img {
    width: 100%;
    aspect-ratio: 2/3;
    display: block;
    object-fit: cover;
    border-radius: 7px;
    background: #0a1423;
}
.trending-card strong { font-size: 15px; line-height: 1.35; overflow-wrap: anywhere; }
.trending-card small { color: #a7b9d2; font-size: 12px; margin-top: auto; }
.resume-card {
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: linear-gradient(145deg,#172b49,#071326);
    border: 1px solid rgba(77,166,255,.28);
    border-radius: 12px;
    padding: 9px;
    min-width: 0;
    scroll-snap-align: start;
}
.resume-card img {
    width: 100%;
    aspect-ratio: 2/3;
    object-fit: cover;
    border-radius: 7px;
    background: #0a1423;
}
.resume-card strong { color: #eef4fc; font-size: 15px; line-height:1.35; overflow-wrap:anywhere; }
.resume-card small { color: #a7b9d2; font-size: 12px; }
.resume-card progress { width:100%; height:6px; accent-color:#62b1ff; border-radius:6px; }
.resume-card .resume-action { width:100%; padding:10px 6px; margin-top:auto; }
.resume-card .resume-remove { background:transparent; color:#b9c9de; padding:5px; font-size:12px; }
.resume-card .resume-remove:hover { background:#283b53; }
#detailsVideo[hidden] { display:none; }
#detailsVideo { margin: 8px 0 0 8px; background:#284c76; }
#videoStatus { color:#c8d8ef; margin:10px 5%; }

@media(max-width:600px) {
    .trending-rail { grid-auto-columns: minmax(125px, 44vw); gap: 12px; }
    .trending-heading h2 { font-size: 21px; }
}

.movies {
    display: flex;
    flex-wrap: wrap;
    gap: 22px;
    padding: 10px 5% 35px;
}
.categories {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    padding: 10px 5%;
}

.categories button {
    background: #252525;
    border: 1px solid #e50914;
}

.categories button:hover {
    background: #e50914;
}

.movie {
    background: linear-gradient(145deg, #172b49, #071326);
    width: 230px;
    padding: 12px;
    border-radius: 18px;
    transition: all 0.35s ease;
    cursor: pointer;
    border: 1px solid rgba(77, 166, 255, 0.2);
    box-shadow: 0 5px 20px rgba(0,0,0,0.5);
    overflow: hidden;
}

.movie:hover {
    transform: translateY(-10px) scale(1.04);
    border-color: #4da6ff;
    box-shadow: 0 0 28px rgba(77,166,255,0.5);
}

.movie img {
    width: 100%;
    height: 310px;
    object-fit: cover;
    border-radius: 12px;
    transition: transform 0.4s ease;
}

.movie:hover img {
    transform: scale(1.06);
}

.movie h3 {
    font-size: 17px;
    color: white;
    margin: 14px 0;
    font-weight: bold;
}

.rating {
    color: #ffd700;
    font-size: 15px;
    font-weight: bold;
    margin: 8px 0;
}

.description {
    color: #cccccc;
    font-size: 13px;
    line-height: 1.5;
    margin: 8px 0;
}

.movie button {
    width: 100%;
    padding: 12px;
    margin-top: 8px;
    border-radius: 8px;
    font-weight: bold;
    cursor: pointer;
    transition: 0.3s ease;
}

.player-section {
    text-align: center;
    padding: 30px 15px 60px;
}

video {
    width: 90%;
    max-width: 850px;
    background: black;
    border-radius: 10px;
}

footer {
    background: #151515;
    text-align: center;
    padding: 25px;
    color: #888;
}

@media (max-width: 600px) {
    .hero h1 {
        font-size: 34px;
    }

    .movie {
        width: calc(50% - 12px);
    }

    nav a {
        margin-left: 8px;
        font-size: 13px;
    }
}

/* Movie details overlay */
#movieDetails {
    display:none; position:fixed; inset:0; z-index:999999;
    overflow-y:auto; overscroll-behavior:contain;
    background:#0b111b; color:#edf2fa;
}
#movieDetails [hidden] { display:none !important; }
.featured-movie {
    min-height: 480px;
    margin: 35px 0;
    padding: 60px;
    display: flex;
    align-items: center;
    position: relative;
    overflow: hidden;
    background:
        linear-gradient(90deg, #071326 5%, rgba(7,19,38,0.85) 45%, rgba(7,19,38,0.15)),
        linear-gradient(0deg, #071326, transparent 60%),
        url("https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=1600");
    background-size: cover;
    background-position: center;
    border-radius: 20px;
    border: 1px solid rgba(77,166,255,0.3);
    box-shadow: 0 0 35px rgba(0,140,255,0.25);
}
#featuredTrailerFrame {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border: none;
    z-index: 0;
    pointer-events: none;
}

.featured-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(0, 0, 0, 0.95),
        rgba(0, 0, 0, 0.55),
        rgba(0, 0, 0, 0.15)
    );
    z-index: 1;
}

.featured-content {
    position: relative;
    z-index: 2;
}

.featured-content {
    max-width: 600px;
    position: relative;
    z-index: 2;
}
.featured-movie {
    min-height: 550px;
    position: relative;
    overflow: hidden;
    isolation: isolate;
    background-size: cover;
    background-position: center;
    border-radius: 20px;
}

.featured-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(0, 0, 0, 0.95),
        rgba(0, 0, 0, 0.55),
        rgba(0, 0, 0, 0.15)
    );
    z-index: 1;
}

.featured-content {
    position: relative;
    z-index: 1;
    max-width: 650px;
    padding: 50px 0;
}

#featuredTitle,
#featuredDescription {
    transition: opacity 0.5s ease;
}

@media (max-width: 768px) {
    .featured-movie {
        min-height: 420px;
        padding: 25px;
    }

    .featured-content {
        padding: 30px 0;
    }

    #featuredTitle {
        font-size: 32px;
    }
}

.featured-label {
    display: inline-block;
    color: #4da6ff;
    font-weight: bold;
    letter-spacing: 4px;
    font-size: 14px;
    margin-bottom: 15px;
}

.featured-content h1 {
    font-size: 58px;
    color: white;
    margin: 15px 0;
    text-shadow: 0 4px 15px black;
}

.featured-content p {
    color: #e0e8f5;
    font-size: 18px;
    line-height: 1.8;
    margin-bottom: 25px;
}

@media (max-width: 600px) {
    .featured-movie {
        min-height: 350px;
        padding: 25px;
    }

    .featured-content h1 {
        font-size: 35px;
    }
}

.featured-content p {
    font-size: 17px;
    line-height: 1.6;
}
/* Cinematic homepage: keep details, player and account pages independent. */
body { background:#0b111b; color:#edf2fa; }
body > [hidden], #browse [hidden], #featuredMovie [hidden] { display:none !important; }
.site-header {
    padding: 19px 5%; position:sticky; top:0; z-index:30;
    background:rgba(11,17,27,.96); border-bottom:1px solid #263245;
    gap:18px; backdrop-filter:blur(14px);
}
.site-header .logo {
    color:#fff; font-size:23px; font-weight:900; letter-spacing:-.8px;
    text-decoration:none; white-space:nowrap;
}
.site-header .logo span { color:#f05258; }
.site-header nav { display:flex; gap:24px; align-items:center; }
.site-header nav a { margin:0; font-size:14px; color:#c1cede; font-weight:600; }
.site-header nav a:hover { color:#fff; }
.site-header .profile-button { border:1px solid #42526b; border-radius:8px; padding:9px 15px; }
#browse, #trendingMovies { scroll-margin-top:100px; }
#featuredMovie {
    display:flex; align-items:flex-end; margin:0; border:0; border-radius:0; box-shadow:none;
    min-height:clamp(430px, 50vw, 650px); padding:clamp(32px, 6vw, 90px) 5% 90px;
    background-color:#101d30; background-position:center 28%; background-repeat:no-repeat;
}
#featuredTrailerFrame { width:74%; left:auto; right:0; height:100%; pointer-events:none; }
.featured-overlay {
    background:linear-gradient(90deg,#0b111b 0%,rgba(11,17,27,.95) 23%,rgba(11,17,27,.25) 75%),
        linear-gradient(0deg,#0b111b 0%,transparent 42%);
}
.featured-content { padding:0; z-index:2; width:min(640px,100%); }
.featured-label { color:#a4c4e8; letter-spacing:2px; font-size:12px; text-transform:uppercase; margin:0; }
#featuredTitle { font-size:clamp(36px, 5vw, 72px); line-height:1.07; letter-spacing:-.035em; margin:16px 0; overflow-wrap:anywhere; }
#featuredDescription {
    color:#d4dfed; line-height:1.65; font-size:clamp(15px,1.5vw,18px); max-width:540px;
    display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:4; overflow:hidden;
}
.featured-actions { display:flex; align-items:center; flex-wrap:wrap; gap:12px; }
#featuredWatch, .featured-browse {
    border-radius:9px; font-size:14px; padding:15px 23px; font-weight:700; text-decoration:none;
    display:inline-flex; align-items:center; justify-content:center; min-height:48px;
}
#featuredWatch { background:#df3e49; color:#fff; }
#featuredWatch:hover { background:#f05760; }
.featured-browse { background:#26364c; color:white; }
.featured-browse:hover { background:#354862; }
.featured-navigation { position:absolute; right:5%; bottom:28px; z-index:3; display:flex; gap:7px; align-items:center; }
.featured-navigation button, .rail-controls button {
    background:#182538; color:#e5effc; border:1px solid #35465d; border-radius:8px; padding:8px 14px; min-height:38px;
}
.featured-navigation button:first-child, .featured-navigation button:last-child, .rail-controls button { font-size:24px; line-height:1; }
.featured-navigation button:hover:not(:disabled), .rail-controls button:hover:not(:disabled) { background:#364e6c; }
.featured-navigation button:disabled, .rail-controls button:disabled { opacity:.35; cursor:default; }
.trending-section { padding:20px 5% 22px; margin:0; }
.trending-heading h2, #browseHeading { font-size:clamp(22px,2.5vw,29px); letter-spacing:-.5px; }
.trending-empty { background:#151f2d; border:1px solid #2a3a50; font-size:14px; padding:16px; }
.trending-rail { grid-auto-columns:clamp(140px,17vw,200px); gap:16px; }
.trending-card, .resume-card { background:#151f2e; border-color:#29384c; }
#browse { padding:30px 5% 44px; }
.browse-heading { display:flex; align-items:center; justify-content:space-between; gap:20px; flex-wrap:wrap; }
#browseHeading { margin:0; }
.catalog-search { display:flex; align-items:center; gap:8px; flex:0 1 390px; }
.catalog-search input { border:1px solid #34455b; background:#141e2c; border-radius:9px; min-width:0; }
#clearSearch { background:#24344a; padding:13px; }
.categories { padding:20px 0 10px; gap:8px; }
.categories button { background:#172334; border:1px solid #324359; border-radius:20px; padding:10px 17px; font-size:13px; }
.categories button[aria-pressed="true"] { background:#e5edf7; color:#132031; border-color:#e5edf7; }
.categories button:hover:not([aria-pressed="true"]) { background:#2a3e58; border-color:#57799b; }
.category-row { margin:22px 0 30px; min-width:0; }
.category-heading { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:11px; }
.category-heading h3 { font-size:22px; margin:0; letter-spacing:-.4px; }
.rail-controls { display:flex; gap:6px; }
.category-rail { display:grid; grid-auto-flow:column; grid-auto-columns:clamp(164px,15.5vw,225px);
    overflow-x:auto; gap:14px; padding:5px 2px 15px; scroll-snap-type:x proximity;
    scrollbar-width:thin; scrollbar-color:#405575 #101825; }
#movies .movie {
    background:#141e2d; border:1px solid #2a384b; border-radius:12px;
    width:100%; min-width:0; margin:0; padding:9px; display:flex; flex-direction:column;
    box-shadow:none; scroll-snap-align:start; overflow:hidden; transition:background .2s ease,border-color .2s ease,transform .2s ease;
}
#movies .movie:hover { transform:translateY(-3px); background:#1c2a3e; border-color:#6984a4; box-shadow:none; }
#movies .movie img { display:block; height:auto; aspect-ratio:2/3; border-radius:7px; background:#24334a; object-fit:cover; }
#movies .movie:hover img { transform:none; }
#movies .movie h3 { font-size:15px; line-height:1.35; margin:11px 2px 6px; overflow-wrap:anywhere; }
#movies .description { color:#aabacf; font-size:12px; margin:0 2px 10px; line-height:1.45; display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden; }
#movies .movie > .watch-button { margin-top:auto; padding:10px 5px; font-size:12px; background:#354b67; border-radius:7px; }
#movies .movie > .watch-button:hover { background:#466182; }
#movies .watchlist-button { background:transparent; color:#b6cce5; border:1px solid #34485e; padding:8px 5px; font-size:12px; }
#movies .watchlist-button:hover { background:#253850; }
#catalogEmpty { color:#c0cfe0; padding:20px 0; }
.site-header a:focus-visible, #featuredMovie a:focus-visible, #featuredMovie button:focus-visible,
#browse button:focus-visible, #browse input:focus-visible, .category-rail:focus-visible {
    outline:2px solid #91c5ff; outline-offset:2px;
}
footer { background:#111a27; border-top:1px solid #28364a; color:#9eafc4; }
@media(max-width:700px) {
    .site-header { position:relative; padding:14px 5%; flex-wrap:wrap; gap:13px; }
    .site-header .logo { font-size:21px; }
    .site-header nav { gap:15px; flex-wrap:wrap; }
    .site-header nav a { font-size:13px; }
    #featuredMovie { min-height:440px; padding:32px 5% 85px; }
    #featuredTrailerFrame { width:100%; height:65%; top:0; }
    .featured-overlay { background:linear-gradient(0deg,#0b111b 4%,rgba(11,17,27,.9) 35%,rgba(11,17,27,.05) 100%); }
    #featuredTitle { font-size:clamp(33px,8vw,50px); }
    #featuredDescription { -webkit-line-clamp:3; }
    .featured-navigation { bottom:22px; }
    .catalog-search { flex:1 1 100%; }
    .category-rail { grid-auto-columns:clamp(148px,44vw,200px); gap:12px; }
    .trending-rail { grid-auto-columns:clamp(135px,42vw,190px); }
    #browse, #trendingMovies { scroll-margin-top:10px; }
}
@media(prefers-reduced-motion:reduce) {
    #featuredTitle,#featuredDescription,#movies .movie,#movies .movie img { transition:none; }
    #movies .movie:hover { transform:none; }
}

/* Cinematic movie details: independent of homepage cards and account settings. */
#movieDetails .details-nav {
    position:sticky; top:0; z-index:5; display:flex; align-items:center; justify-content:space-between;
    padding:16px max(5%,18px); gap:14px; background:rgba(11,17,27,.94);
    border-bottom:1px solid #29374a; backdrop-filter:blur(15px);
}
#detailsBack {
    display:inline-flex; align-items:center; background:#1b293b; border:1px solid #37465c;
    padding:12px 17px; color:#e9f1fc; border-radius:8px; font-size:14px;
}
#detailsBack:hover { background:#2b3c53; }
.details-brand { font-size:20px; font-weight:900; letter-spacing:-.5px; white-space:nowrap; }
.details-brand span { color:#f05258; }
#movieDetails .details-hero {
    position:relative; isolation:isolate; overflow:hidden; background:#111c2b;
    min-height:clamp(460px, 46vw, 650px); display:flex; align-items:center;
}
.details-backdrop { position:absolute; z-index:-2; inset:-24px; background-size:cover; background-position:center 38%; filter:blur(15px); opacity:.58; transform:scale(1.025); }
#movieDetails .details-hero::after {
    content:""; position:absolute; inset:0; z-index:-1;
    background:linear-gradient(90deg,#0b111b 2%,rgba(11,17,27,.95) 20%,rgba(11,17,27,.55) 66%,rgba(11,17,27,.25)),
        linear-gradient(0deg,#0b111b 0%,transparent 43%);
}
.details-hero-inner {
    width:100%; max-width:1550px; margin:auto; display:grid; grid-template-columns:minmax(0, 1.65fr) minmax(180px, .75fr);
    align-items:center; gap:clamp(30px,6vw,100px); padding:clamp(35px,5.7vw,85px) 7%;
}
#movieDetails .details-information { min-width:0; max-width:850px; }
.details-genre { display:inline-block; color:#c3d8ee; background:#2a3b51; border:1px solid #4b617a;
    border-radius:999px; padding:6px 12px; font-size:12px; font-weight:700; text-transform:capitalize; }
#detailsTitle { font-size:clamp(38px,5vw,76px); letter-spacing:-.045em; margin:15px 0 19px; line-height:1.04; overflow-wrap:anywhere; }
.movie-metadata { display:flex; flex-wrap:wrap; gap:12px 25px; margin:0 0 20px; color:#b7c6da; font-size:14px; }
.movie-metadata > span { display:flex; flex-direction:column; gap:4px; }
.movie-metadata strong { color:#f0f5fc; font-weight:600; }
.metadata-label { color:#9eb4ce; font-size:12px; }
#detailsSummary { font-size:clamp(15px,1.6vw,18px); line-height:1.7; color:#d1ddea; max-width:650px; margin:0 0 28px; overflow-wrap:anywhere; }
.details-actions { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
#detailsWatch, #detailsVideo, .details-watchlist { margin:0; padding:15px 21px; border-radius:9px; min-height:48px; color:#fff; font-size:14px; line-height:1.2; font-weight:700; }
#detailsWatch { background:#df3e49; border:1px solid #df3e49; }
#detailsWatch:hover:not(:disabled) { background:#f05760; }
#detailsVideo, .details-watchlist { background:#20324a; border:1px solid #435a74; }
#detailsVideo:hover, .details-watchlist:hover { background:#2d4665; }
#detailsWatch:disabled { opacity:.55; cursor:not-allowed; background:#263449; border-color:#3e5068; }
.details-availability { margin:14px 0 0; font-size:13px; line-height:1.5; color:#b7c6d8; }
.details-poster {
    justify-self:center; position:relative; width:min(100%,330px); aspect-ratio:2/3; border-radius:15px;
    background:linear-gradient(145deg,#24354c,#101b2c); box-shadow:0 22px 60px rgba(0,0,0,.65);
    overflow:hidden; border:1px solid rgba(205,224,247,.23); display:flex; align-items:center; justify-content:center;
}
.details-poster img { display:block; position:absolute; inset:0; object-fit:cover; width:100%; height:100%; }
#detailsPosterFallback { color:#bdcadd; font-size:13px; padding:15px; }
#movieDetails .details-player { padding:25px 7% 36px; max-width:1550px; margin:auto; text-align:left; scroll-margin-top:80px; }
.details-player-heading { display:flex; flex-wrap:wrap; gap:15px; justify-content:space-between; align-items:center; margin-bottom:16px; }
.details-player-heading h2 { font-size:25px; margin:0 0 5px; letter-spacing:-.4px; }
#playerMovieTitle { margin:0; color:#9db0c8; font-size:14px; }
.details-player-actions { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
#movieDetails .details-player-actions button { background:#1e2c40; color:#edf3fb; margin:0; padding:10px 13px; font-size:13px; border:1px solid #3e5068; border-radius:7px; }
#movieDetails .details-player-actions button:hover { background:#324a67; }
#movieDetails #videoStatus { position:absolute; z-index:4; top:10px; left:12px; right:12px; max-width:680px; margin:0 auto; padding:12px; border-radius:8px; border:1px solid #415773; background:rgba(21,38,59,.95); font-size:14px; pointer-events:none; }
/* Cinematic player: native YouTube controls remain inside the embedded trailer. */
#movieDetails .cinema-player {
    position:relative; width:100%; max-width:100%; overflow:hidden;
    background:#000; border:1px solid #354457; border-radius:14px;
    box-shadow:0 18px 46px rgba(0,0,0,.36);
}
#movieDetails .cinema-player:focus-visible { outline:2px solid #a1ceff; outline-offset:3px; }
#movieDetails #youtubeTrailerPlayer { display:block; width:100%; aspect-ratio:16/9; height:auto; max-height:78vh; border:0; }
#movieDetails .direct-video-stage {
    position:relative; display:grid; place-items:center; aspect-ratio:16/9; max-height:78vh;
    min-height:180px; width:100%; background:#000; overflow:hidden;
}
#movieDetails .video-surface { position:absolute; inset:0; background:#000; }
#movieDetails .direct-video-stage video { display:block; position:absolute; inset:0;
    width:100%; height:100%; max-width:none; max-height:none; object-fit:contain; background:#000; }
#movieDetails #centerPlay {
    position:absolute; top:50%; left:50%; transform:translate(-50%,-50%);
    display:grid; place-items:center; width:clamp(56px,8vw,82px); height:clamp(56px,8vw,82px);
    padding:0 0 0 3px; border-radius:50%; border:1px solid rgba(255,255,255,.6);
    background:rgba(19,28,43,.84); color:white; font-size:clamp(23px,3.4vw,34px);
    box-shadow:0 8px 28px rgba(0,0,0,.5); backdrop-filter:blur(8px);
}
#movieDetails #centerPlay:hover { background:#df3e49; }
#movieDetails #playerLoading {
    position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
    pointer-events:none; color:#e9f2ff; font-size:14px;
}
#playerLoading span { display:flex; align-items:center; gap:9px; background:rgba(12,18,28,.85); padding:13px 17px; border-radius:99px; }
#playerLoading span::before { content:""; width:15px; height:15px; border:2px solid #6c809b; border-top-color:#f05258; border-radius:50%; animation:playerSpin .8s linear infinite; }
@keyframes playerSpin { to { transform:rotate(360deg); } }
#movieDetails .player-controls {
    position:absolute; bottom:0; left:0; right:0; display:flex; flex-direction:column;
    gap:6px; padding:22px 16px 12px; color:#f3f7fc;
    background:linear-gradient(0deg,rgba(6,10,17,.98),rgba(6,10,17,.88) 70%,rgba(6,10,17,0));
    opacity:1; transition:opacity .24s ease;
}
#movieDetails .cinema-player.hide-controls .player-controls { opacity:0; pointer-events:none; }
#movieDetails .cinema-player.hide-controls { cursor:none; }
.player-timeline { display:flex; align-items:center; padding:0 2px; min-height:20px; }
#movieDetails #progressBar {
    --played:0%; --buffered:0%; appearance:none; -webkit-appearance:none;
    background:linear-gradient(to right,#f05258 0%,#f05258 var(--played),#7b8b9e var(--played),#7b8b9e var(--buffered),#465264 var(--buffered),#465264 100%);
    display:block; padding:0; border:0; border-radius:8px; width:100%; max-width:none; height:5px; margin:9px 0;
    accent-color:#f05258; cursor:pointer; touch-action:pan-y;
}
#movieDetails #progressBar::-webkit-slider-thumb {
    appearance:none; -webkit-appearance:none; height:13px; width:13px; border:0;
    border-radius:50%; background:#fff; box-shadow:0 0 0 2px #f05258;
}
#movieDetails #progressBar::-moz-range-thumb { height:13px; width:13px; border:0; border-radius:50%; background:#fff; box-shadow:0 0 0 2px #f05258; }
#movieDetails #progressBar:disabled { opacity:.6; cursor:default; }
@media(pointer:coarse) {
    #movieDetails #progressBar { height:9px; }
    #movieDetails #progressBar::-webkit-slider-thumb { width:18px; height:18px; }
    #movieDetails #progressBar::-moz-range-thumb { width:18px; height:18px; }
}
.player-control-row { display:flex; align-items:center; justify-content:space-between; gap:8px 14px; flex-wrap:wrap; }
.player-control-group { display:flex; align-items:center; gap:7px; flex-wrap:wrap; }
#movieDetails .player-controls button {
    background:transparent; border:1px solid transparent; color:#f0f5fd;
    padding:7px 9px; min-height:36px; border-radius:7px; font-size:13px; line-height:1.15;
}
#movieDetails .player-controls button:hover { background:rgba(229,238,250,.13); border-color:#57677d; }
#movieDetails .player-controls button:disabled { opacity:.38; cursor:default; }
#movieDetails #playButton { background:#df3e49; min-width:77px; }
#movieDetails #playButton:hover { background:#f05760; }
#videoTime { color:#d8e2ef; font-size:12px; font-variant-numeric:tabular-nums; white-space:nowrap; padding:0 4px; }
#movieDetails #volumeControl { appearance:auto; padding:0; width:68px; margin:0; max-width:100%; accent-color:#f05258; cursor:pointer; }
#movieDetails #speedControl {
    min-height:35px; padding:6px 7px; border-radius:7px; border:1px solid #41536e;
    background:#172235; color:#edf4fc; font-size:13px;
}
#movieDetails .details-player.theater-mode { padding-left:2%; padding-right:2%; max-width:none; }
#movieDetails .details-player.theater-mode .cinema-player { border-radius:8px; border-color:#57708d; }
#movieDetails .details-player.theater-mode .direct-video-stage, #movieDetails .details-player.theater-mode #youtubeTrailerPlayer { max-height:88vh; }
#movieDetails .details-player-actions button[aria-pressed="true"] { background:#405a7c; border-color:#7a96b7; }
#movieDetails .cinema-player:is(:fullscreen,:-webkit-full-screen) {
    width:100%; height:100%; max-width:none; max-height:none; border:0; border-radius:0; box-shadow:none; background:#000;
}
#movieDetails .cinema-player:is(:fullscreen,:-webkit-full-screen) .direct-video-stage {
    width:100%; height:100%; min-height:0; max-height:none; aspect-ratio:auto;
}
#movieDetails .cinema-player:is(:fullscreen,:-webkit-full-screen) #youtubeTrailerPlayer {
    width:100%; height:100%; max-height:none; aspect-ratio:auto; border:0;
}
#movieDetails .cinema-player:is(:fullscreen,:-webkit-full-screen) .player-controls {
    padding-bottom:max(16px,env(safe-area-inset-bottom)); padding-left:max(18px,env(safe-area-inset-left)); padding-right:max(18px,env(safe-area-inset-right));
}
@media(max-width:700px) {
    #movieDetails .player-controls { padding:19px 9px 8px; gap:4px; }
    .player-control-row { gap:3px 7px; }
    .player-control-group { gap:3px; }
    #movieDetails .player-controls button { min-height:34px; padding:6px 7px; font-size:12px; }
    #movieDetails #playButton { min-width:60px; }
    #movieDetails #volumeControl { width:56px; }
    #videoTime { font-size:11px; }
    #movieDetails #speedControl { min-height:33px; font-size:12px; padding:4px; }
}
@media(max-width:480px) {
    /* Below the picture on small screens, instead of obscuring the picture. */
    #movieDetails .direct-video-stage { aspect-ratio:auto; max-height:none; display:flex; flex-direction:column; min-height:0; }
    #movieDetails .video-surface { position:relative; inset:auto; width:100%; aspect-ratio:16/9; max-height:65vh; }
    #movieDetails .player-controls { position:relative; width:100%; background:#0c1420; padding:8px; }
    #movieDetails .cinema-player:is(:fullscreen,:-webkit-full-screen) .video-surface { flex:1; min-height:0; aspect-ratio:auto; max-height:none; }

}
@media(prefers-reduced-motion:reduce) {
    #movieDetails .player-controls { transition:none; }
    #playerLoading span::before { animation:none; }
}
.details-recommendations { padding:14px 7% 54px; max-width:1550px; margin:auto; }
.similar-heading { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:14px; }
.similar-heading h2 { font-size:clamp(21px,2.5vw,28px); margin:0; letter-spacing:-.5px; }
.similar-rail { display:grid; grid-auto-flow:column; grid-auto-columns:clamp(152px,15.5vw,210px); overflow-x:auto;
    padding:5px 2px 15px; gap:14px; scroll-snap-type:x proximity; scrollbar-width:thin; scrollbar-color:#405575 #101825; }
.similar-card { padding:9px; border:1px solid #2a394c; background:#141e2d; color:#edf2fa;
    display:flex; flex-direction:column; text-align:left; border-radius:12px; gap:8px; scroll-snap-align:start; min-width:0; font:inherit; }
.similar-card:hover { background:#1e2e43; border-color:#6f8aa8; transform:translateY(-2px); }
.similar-card .similar-poster { position:relative; display:flex; align-items:center; justify-content:center; width:100%; aspect-ratio:2/3;
    border-radius:7px; overflow:hidden; background:#26364c; font-size:12px; color:#d3dfed; }
.similar-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.similar-card strong { overflow-wrap:anywhere; font-size:14px; line-height:1.35; }
.similar-card small { text-transform:capitalize; font-size:12px; color:#a3b8d0; margin-top:auto; }
#movieDetails button:focus-visible, #movieDetails a:focus-visible, #movieDetails input:focus-visible, #movieDetails select:focus-visible, #similarMovies:focus-visible {
    outline:2px solid #a1ceff; outline-offset:2px;
}
@media(max-width:700px) {
    #movieDetails .details-nav { padding:12px 5%; }
    #detailsBack { font-size:12px; padding:10px; }
    .details-brand { font-size:15px; }
    .details-hero-inner { grid-template-columns:1fr; gap:24px; padding:30px 5%; }
    #movieDetails .details-hero { min-height:0; }
    .details-poster { grid-row:1; width:min(47%,190px); justify-self:start; }
    #detailsTitle { font-size:clamp(32px,8.5vw,46px); }
    #movieDetails .details-hero::after { background:linear-gradient(0deg,#0b111b 3%,rgba(11,17,27,.92) 60%,rgba(11,17,27,.25)); }
    #detailsSummary { margin-bottom:20px; }
    #detailsWatch,#detailsVideo,.details-watchlist { padding:13px 14px; font-size:13px; }
    .movie-metadata { gap:12px 15px; }
    #movieDetails .details-player, .details-recommendations { padding-left:5%; padding-right:5%; }
    .similar-rail { grid-auto-columns:clamp(140px,43vw,190px); }
}
@media(prefers-reduced-motion:reduce) {
    #movieDetails button { transition:none; }
    .similar-card:hover { transform:none; }
}
@media(prefers-reduced-motion:no-preference) {
    #movieDetails .details-hero-inner { animation:detailsEnter .28s ease both; }
    @keyframes detailsEnter { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:translateY(0); } }
}

/* Original animated MUCYO MOVIES splash, shown during homepage startup only. */
#siteSplash {
    display:none; position:fixed; inset:0; z-index:10000000;
    box-sizing:border-box; align-items:center; justify-content:center;
    color:#f4f7ff; background:#0b111b;
    background-image:radial-gradient(ellipse at 50% 62%,rgba(223,62,73,.16),transparent 58%),
        radial-gradient(ellipse at 79% 13%,#182538 0,transparent 50%);
    font-family:Arial,sans-serif; opacity:1; overflow:hidden;
    transition:opacity .23s ease;
}
html.mucyo-loading #siteSplash { display:grid; }
html.mucyo-loading:not(.mucyo-loaded) body { overflow:hidden; }
html.mucyo-loading.mucyo-loaded #siteSplash { opacity:0; pointer-events:none; }
.mucyo-splash-content {
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    width:min(92vw,900px); gap:16px; padding:18px 0; text-align:center;
}
.mucyo-splash-logo {
    background:#df3e49; color:#fff; display:grid; place-items:center;
    width:clamp(62px,11vw,90px); aspect-ratio:1; border-radius:22%;
    font-size:clamp(44px,7.6vw,66px); font-weight:900; line-height:1;
    letter-spacing:-4px; padding-right:4px; border:2px solid #f0666d;
    box-shadow:0 12px 54px rgba(223,62,73,.28);
    animation:mucyoSplashReveal .58s cubic-bezier(.2,.65,.2,1) both;
}
.mucyo-splash-wordmark {
    color:#f4f7ff; white-space:nowrap; font-size:clamp(24px,4.9vw,46px);
    font-weight:900; line-height:1.13; letter-spacing:clamp(0px,.15vw,1px);
    animation:mucyoSplashWord .48s .12s both;
}
.mucyo-splash-wordmark span { color:#f05258; }
.mucyo-splash-track {
    width:min(200px,70%); height:3px; background:#344257;
    overflow:hidden; border-radius:99px; margin-top:7px;
}
.mucyo-splash-line {
    width:100%; height:100%; background:#f05258; border-radius:99px;
    transform-origin:left; animation:mucyoSplashLoad 1.85s cubic-bezier(.15,.45,.45,1) both;
}
html.mucyo-loaded .mucyo-splash-line { animation:none; transform:scaleX(1); }
#mucyoSplashStatus { color:#aabacf; margin:0; font-size:12px; letter-spacing:.6px; }
@keyframes mucyoSplashReveal {
    from { opacity:0; transform:scale(.68) translateY(8px); }
    to { opacity:1; transform:scale(1) translateY(0); }
}
@keyframes mucyoSplashWord {
    from { opacity:0; transform:translateY(8px); }
    to { opacity:1; transform:translateY(0); }
}
@keyframes mucyoSplashLoad {
    0% { transform:scaleX(.025); }
    45% { transform:scaleX(.55); }
    85% { transform:scaleX(.82); }
    100% { transform:scaleX(.94); }
}
@media(max-width:380px) {
    .mucyo-splash-content { gap:13px; }
}
@media(prefers-reduced-motion:reduce) {
    #siteSplash,.mucyo-splash-logo,.mucyo-splash-wordmark,.mucyo-splash-line {
        animation:none; transition:none;
    }
    .mucyo-splash-line { transform:scaleX(.65); }
}
</style>
</head>

<body>

<div id="siteSplash" aria-label="MUCYO MOVIES loading screen">
    <div class="mucyo-splash-content">
        <div class="mucyo-splash-logo" aria-hidden="true">M</div>
        <div class="mucyo-splash-wordmark" aria-hidden="true">MUCYO <span>MOVIES</span></div>
        <div class="mucyo-splash-track" aria-hidden="true"><div class="mucyo-splash-line"></div></div>
        <p id="mucyoSplashStatus" role="status" aria-live="polite">Loading…</p>
    </div>
</div>

<header class="site-header">
    <a class="logo" href="/">MUCYO <span>MOVIES</span></a>
    <nav aria-label="Main navigation">
        <a href="/">Home</a>
        <a href="#browse">Movies</a>
        <a href="#trendingMovies">Trending</a>
        <a href="/profiles" class="profile-button">Profile</a>
    </nav>
</header>

<section id="featuredMovie" class="featured-movie">

<iframe
    id="featuredTrailerFrame"
    hidden
    title="Muted featured trailer preview"
    referrerpolicy="strict-origin-when-cross-origin"
    allow="autoplay; encrypted-media"
    frameborder="0">
</iframe>

    <div class="featured-overlay"></div>

    <div class="featured-content">
        <span class="featured-label">Featured movie</span>

        <h1 id="featuredTitle">Big Buck Bunny</h1>

        <p id="featuredDescription"></p>

        <div class="featured-actions">
            <button id="featuredWatch" class="watch-button">More info</button>
            <a class="featured-browse" href="#browse">Explore movies</a>
        </div>
    </div>
    <div class="featured-navigation" aria-label="Featured movies">
        <button type="button" id="featuredPrev" aria-label="Previous featured movie">‹</button>
        <button type="button" id="featuredPause" aria-pressed="false">Pause preview</button>
        <button type="button" id="featuredNext" aria-label="Next featured movie">›</button>
    </div>

</section>
<section id="watchlistSection">
    <h2>❤️ MY WATCHLIST</h2>
    <div class="movies" id="watchlistMovies"></div>
</section>
<section class="trending-section" id="continueWatching" aria-labelledby="continueHeading">
    <div class="trending-heading">
        <h2 id="continueHeading">Continue Watching</h2>
        <span class="trending-period">Saved on this browser</span>
    </div>
    <p class="trending-empty" id="continueEmpty">Play an available video to continue here. Trailers are not included.</p>
    <div class="trending-rail" id="continueRail" aria-label="Resume videos"></div>
</section>
<section class="trending-section" id="trendingMovies" aria-labelledby="trendingHeading">
    <div class="trending-heading">
        <h2 id="trendingHeading">Trending Movies</h2>
        <span class="trending-period">Trailer launches · last 7 days</span>
    </div>
    <p class="trending-empty" id="trendingEmpty">No trailer activity yet.</p>
    <div class="trending-rail" id="trendingRail" aria-label="Popular trailers"></div>
</section>
<section id="browse" aria-labelledby="browseHeading">
    <div class="browse-heading">
        <h2 id="browseHeading">Browse movies</h2>
        <div class="catalog-search">
            <input type="search" id="search" aria-label="Search movies by title" placeholder="Search movies..." oninput="searchMovies()">
            <button type="button" id="clearSearch" hidden>Clear</button>
        </div>
    </div>
    <div class="categories" aria-label="Filter movies by genre">
        <button type="button" data-genre="all" aria-pressed="true" onclick="filterCategory('all')">All</button>
        <button type="button" data-genre="action" aria-pressed="false" onclick="filterCategory('action')">Action</button>
        <button type="button" data-genre="comedy" aria-pressed="false" onclick="filterCategory('comedy')">Comedy</button>
        <button type="button" data-genre="adventure" aria-pressed="false" onclick="filterCategory('adventure')">Adventure</button>
        <button type="button" data-genre="animation" aria-pressed="false" onclick="filterCategory('animation')">Animation</button>
    </div>
    <p id="catalogEmpty" role="status" hidden>No movies match your search.</p>
    <div id="movies" class="catalog-rows"></div>
</section>


<div id="movieDetails" class="details-popup" role="dialog" aria-modal="true" aria-labelledby="detailsTitle">

    <nav class="details-nav" aria-label="Movie details navigation">
        <button type="button" id="detailsBack" onclick="closeMovieDetails()">← Back to movies</button>
        <span class="details-brand">MUCYO <span>MOVIES</span></span>
    </nav>

    <div class="details-hero">
        <div id="detailsBackdrop" class="details-backdrop" aria-hidden="true"></div>
        <div class="details-hero-inner">
            <div class="details-information">
                <span id="detailsGenre" class="details-genre"></span>
                <h1 id="detailsTitle"></h1>
                <div class="movie-metadata">
                    <span id="detailsDateGroup"><span class="metadata-label">Released</span> <strong id="detailsDate"></strong></span>
                    <span id="detailsDurationGroup"><span class="metadata-label">Runtime</span> <strong id="detailsDuration"></strong></span>
                    <span id="detailsLanguageGroup" hidden><span class="metadata-label">Language</span> <strong id="detailsLanguage"></strong></span>
                    <span id="detailsQualityGroup" hidden><span class="metadata-label">Quality</span> <strong id="detailsQuality"></strong></span>
                </div>
                <p id="detailsSummary"></p>
                <div class="details-actions">
                    <button type="button" id="detailsWatch" class="watch-button">▶ Watch trailer</button>
                    <button type="button" id="detailsVideo" class="watch-button" hidden>▶ Play video</button>
                    <form action="/watchlist/add" method="POST" id="detailsWatchlistForm">
                        <input type="hidden" name="movie_title" id="detailsWatchlistTitle">
                        <button type="submit" class="details-watchlist" title="Sign in to save to your watchlist">+ Watchlist</button>
                    </form>
                </div>
                <p id="detailsAvailability" class="details-availability" hidden></p>
            </div>
            <div class="details-poster">
                <span id="detailsPosterFallback">Poster unavailable</span>
                <img id="detailsPoster" alt="" hidden>
            </div>
        </div>
    </div>

    <section class="player-section details-player" id="player" aria-labelledby="playerHeading" hidden>
        <div class="details-player-heading">
            <div>
                <h2 id="playerHeading">Now playing</h2>
                <p id="playerMovieTitle"></p>
            </div>
            <div class="details-player-actions">
                <button type="button" id="trailerButton" class="watch-button" hidden>Watch trailer</button>
                <button type="button" id="cinemaButton" class="watch-button" aria-pressed="false">Theater mode</button>
                <button type="button" id="trailerFullscreen" hidden>Fullscreen</button>
                <button type="button" id="detailsStop" onclick="closeDetailsPlayer()">Close player</button>
            </div>
        </div>
        <div id="trailerContainer" style="display:none">
            <iframe id="trailerFrame" title="Movie trailer" allow="autoplay; encrypted-media" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
        </div>
        <div class="cinema-player" id="cinemaPlayer" tabindex="0" aria-label="Movie player">
            <p id="videoStatus" role="status" hidden></p>
            <iframe id="youtubeTrailerPlayer" title="Movie trailer" style="display:none; border:0;"
                referrerpolicy="strict-origin-when-cross-origin" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>
            <div id="directVideoStage" class="direct-video-stage" hidden>
                <div class="video-surface">
                <video id="videoPlayer" width="100%" playsinline preload="metadata">
                    <source id="videoSource" type="video/mp4">
                    Your browser does not support HTML5 video.
                </video>
                <button type="button" id="centerPlay" aria-label="Play video" title="Play video">▶</button>
                <div id="playerLoading" role="status" hidden><span>Loading video…</span></div>
                </div>
                <div class="player-controls" id="playerControls">
                    <div class="player-timeline">
                        <input type="range" id="progressBar" min="0" max="1" step="0.1" value="0" aria-label="Playback position" disabled>
                    </div>
                    <div class="player-control-row">
                        <div class="player-control-group">
                            <button type="button" id="playButton" aria-label="Play video" title="Play or pause (K or Space)">▶ Play</button>
                            <button type="button" id="skipBack" aria-label="Back 10 seconds" title="Back 10 seconds (J)">↶ 10</button>
                            <button type="button" id="skipForward" aria-label="Forward 10 seconds" title="Forward 10 seconds (L)">10 ↷</button>
                            <span id="videoTime">0:00 / 0:00</span>
                        </div>
                        <div class="player-control-group">
                            <button type="button" id="muteButton" aria-label="Mute" title="Mute or unmute (M)">Mute</button>
                            <input type="range" id="volumeControl" min="0" max="1" step="0.05" value="1" aria-label="Volume">
                            <select id="speedControl" aria-label="Playback speed" title="Playback speed">
                                <option value="0.5">0.5×</option>
                                <option value="0.75">0.75×</option>
                                <option value="1" selected>1×</option>
                                <option value="1.25">1.25×</option>
                                <option value="1.5">1.5×</option>
                                <option value="2">2×</option>
                            </select>
                            <button type="button" id="fullscreenButton" aria-label="Enter fullscreen" title="Fullscreen (F)">⛶ Fullscreen</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="details-recommendations" id="detailsRecommendations" aria-labelledby="similarHeading">
        <div class="similar-heading">
            <h2 id="similarHeading">You may also like</h2>
            <div class="rail-controls">
                <button type="button" id="similarPrev" aria-label="Scroll recommendations left">‹</button>
                <button type="button" id="similarNext" aria-label="Scroll recommendations right">›</button>
            </div>
        </div>
        <div id="similarMovies" class="similar-rail" tabindex="0" aria-label="Recommended movies"></div>
    </section>
</div>

<footer>
    © 2026 MUCYO MOVIES. All Rights Reserved.
</footer>

<script>

const player = document.getElementById("videoPlayer");
const playerContainerForControls = document.getElementById("cinemaPlayer");
const playerControls = document.getElementById("playerControls");
const directStage = document.getElementById("directVideoStage");
const progressBar = document.getElementById("progressBar");
let controlsHideTimer;
let currentDirectMovie = null;
let lastAudibleVolume = 1;
let theaterMode = false;
let directLoading = false;

function playerClock(seconds) {
    if (!Number.isFinite(seconds) || seconds < 0) return "0:00";
    const n = Math.floor(seconds), hours = Math.floor(n / 3600);
    const minutes = Math.floor(n / 60) % 60, rest = String(n % 60).padStart(2, "0");
    return hours ? hours + ":" + String(minutes).padStart(2, "0") + ":" + rest : minutes + ":" + rest;
}
function fullscreenElement() {
    return document.fullscreenElement || document.webkitFullscreenElement || null;
}
function keyboardFocusInControls() {
    const focused = document.activeElement;
    return Boolean(focused && playerControls.contains(focused)
        && (typeof focused.matches !== "function" || focused.matches(":focus-visible")));
}
function revealVideoControls() {
    playerContainerForControls.classList.remove("hide-controls");
    clearTimeout(controlsHideTimer);
    if (!currentDirectMovie || fullscreenElement() !== playerContainerForControls
        || player.paused || player.ended || directLoading
        || keyboardFocusInControls()
        || window.matchMedia("(max-width:480px)").matches) return;
    controlsHideTimer = setTimeout(() => {
        if (currentDirectMovie && fullscreenElement() === playerContainerForControls
            && !player.paused && !player.ended && !directLoading
            && !keyboardFocusInControls()) {
            playerContainerForControls.classList.add("hide-controls");
        }
    }, 3000);
}
function setPlayerLoading(value) {
    directLoading = Boolean(value && currentDirectMovie);
    document.getElementById("playerLoading").hidden = !directLoading;
    updatePlayControls();
    if (directLoading) revealVideoControls();
}
function updatePlayControls() {
    const playing = !player.paused && !player.ended;
    const button = document.getElementById("playButton");
    button.textContent = playing ? "Ⅱ Pause" : player.ended ? "↻ Replay" : "▶ Play";
    button.setAttribute("aria-label", playing ? "Pause video" : player.ended ? "Replay video" : "Play video");
    const center = document.getElementById("centerPlay");
    center.hidden = !currentDirectMovie || (playing && !directLoading) || directLoading;
    center.textContent = player.ended ? "↻" : "▶";
    center.setAttribute("aria-label", player.ended ? "Replay video" : "Play video");
}
function updateTimeline() {
    const valid = Boolean(currentDirectMovie && Number.isFinite(player.duration) && player.duration > 0);
    const duration = valid ? player.duration : 0;
    const current = valid ? Math.min(duration, Math.max(0, Number(player.currentTime) || 0)) : 0;
    const played = valid ? 100 * current / duration : 0;
    let buffered = played;
    // Show the buffer of the range containing the current playhead, not remote or disjoint ranges.
    if (valid && player.buffered) {
        for (let i=0; i<player.buffered.length; i++) {
            if (player.buffered.start(i) <= current && player.buffered.end(i) >= current) {
                buffered = Math.max(played, Math.min(100, 100 * player.buffered.end(i) / duration));
                break;
            }
        }
    }
    progressBar.disabled = !valid;
    progressBar.max = valid ? duration : 1;
    progressBar.value = current;
    progressBar.style.setProperty("--played", played + "%");
    progressBar.style.setProperty("--buffered", buffered + "%");
    progressBar.setAttribute("aria-valuetext", playerClock(current) + " of " + playerClock(duration));
    document.getElementById("videoTime").textContent = playerClock(current) + " / " + playerClock(duration);
    document.getElementById("skipBack").disabled = !valid || current <= 0;
    document.getElementById("skipForward").disabled = !valid || current >= duration;
}
function seekVideo(seconds) {
    if (!currentDirectMovie || !Number.isFinite(player.duration) || player.duration <= 0 || !Number.isFinite(seconds)) return;
    player.currentTime = Math.max(0, Math.min(player.duration, seconds));
    updateTimeline();
    revealVideoControls();
}
function skipVideo(seconds) { seekVideo(player.currentTime + seconds); }

function syncVolume() {
    const actualVolume = Number.isFinite(player.volume) ? player.volume : 1;
    if (actualVolume > 0) lastAudibleVolume = actualVolume;
    const muted = player.muted || actualVolume === 0;
    const control = document.getElementById("volumeControl");
    control.value = muted ? 0 : actualVolume;
    const button = document.getElementById("muteButton");
    button.textContent = muted ? "Unmute" : "Mute";
    button.setAttribute("aria-label", muted ? "Unmute video" : "Mute video");
    button.setAttribute("aria-pressed", String(muted));
}
function changeVolume(value) {
    if (!Number.isFinite(value)) return;
    player.volume = Math.max(0, Math.min(1, value));
    player.muted = false;
    syncVolume();
    revealVideoControls();
}
function toggleMute() {
    if (!currentDirectMovie) return;
    if (player.muted || player.volume === 0) {
        if (player.volume === 0) player.volume = lastAudibleVolume || 1;
        player.muted = false;
    } else {
        player.muted = true;
    }
    syncVolume();
    revealVideoControls();
}
function togglePlay() {
    if (!currentDirectMovie) return;
    if (player.paused || player.ended) {
        if (player.ended && Number.isFinite(player.duration)) {
            player.currentTime = 0;
            activeVideoMovie = currentDirectMovie;
            lastResumeSave = 0;
        }
        const token = videoLoadToken;
        player.play().catch(error => {
            if (token === videoLoadToken && error.name !== "AbortError") {
                setPlayerLoading(false);
                showVideoStatus("This video is not ready to play. Please try again.");
                revealVideoControls();
            }
        });
    } else {
        player.pause();
    }
    updatePlayControls();
    revealVideoControls();
}
function updateFullscreenButtons() {
    const full = fullscreenElement() === playerContainerForControls;
    const directButton = document.getElementById("fullscreenButton");
    const trailerButton = document.getElementById("trailerFullscreen");
    directButton.textContent = full ? "⛶ Exit fullscreen" : "⛶ Fullscreen";
    directButton.setAttribute("aria-label", full ? "Exit fullscreen" : "Enter fullscreen");
    trailerButton.textContent = full ? "Exit fullscreen" : "Fullscreen";
    revealVideoControls();
}
async function toggleFullscreen() {
    const container = playerContainerForControls;
    try {
        if (fullscreenElement()) {
            if (document.exitFullscreen) await document.exitFullscreen();
            else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
        } else if (container.requestFullscreen) {
            await container.requestFullscreen();
        } else if (container.webkitRequestFullscreen) {
            container.webkitRequestFullscreen();
        } else if (currentDirectMovie && player.webkitEnterFullscreen) {
            player.webkitEnterFullscreen();
        } else {
            showVideoStatus("Fullscreen is not available here. Try theater mode or the trailer's own fullscreen button.");
        }
    } catch (error) {
        showVideoStatus("Fullscreen could not be opened. You can still use theater mode.");
    }
    updateFullscreenButtons();
}
function syncTheaterMode() {
    const panel = document.getElementById("player");
    const button = document.getElementById("cinemaButton");
    if (theaterMode) panel.classList.add("theater-mode");
    else panel.classList.remove("theater-mode");
    button.textContent = theaterMode ? "Exit theater mode" : "Theater mode";
    button.setAttribute("aria-pressed", String(theaterMode));
}
function toggleCinema() {
    theaterMode = !theaterMode;
    syncTheaterMode();
}
playerContainerForControls.addEventListener("pointermove", revealVideoControls);
playerContainerForControls.addEventListener("pointerdown", revealVideoControls);
playerContainerForControls.addEventListener("focusin", revealVideoControls);
playerContainerForControls.addEventListener("focusout", () => setTimeout(revealVideoControls, 0));
document.addEventListener("fullscreenchange", updateFullscreenButtons);
document.addEventListener("webkitfullscreenchange", updateFullscreenButtons);

document.getElementById("playButton").addEventListener("click", togglePlay);
document.getElementById("centerPlay").addEventListener("click", togglePlay);
document.getElementById("skipBack").addEventListener("click", () => skipVideo(-10));
document.getElementById("skipForward").addEventListener("click", () => skipVideo(10));
document.getElementById("muteButton").addEventListener("click", toggleMute);
document.getElementById("fullscreenButton").addEventListener("click", toggleFullscreen);
document.getElementById("trailerFullscreen").addEventListener("click", toggleFullscreen);
document.getElementById("cinemaButton").addEventListener("click", toggleCinema);
progressBar.addEventListener("input", event => seekVideo(Number(event.target.value)));
document.getElementById("volumeControl").addEventListener("input", event => changeVolume(Number(event.target.value)));
document.getElementById("speedControl").addEventListener("change", event => {
    const speed = Number(event.target.value);
    if ([0.5,0.75,1,1.25,1.5,2].includes(speed)) player.playbackRate = speed;
    revealVideoControls();
});
player.addEventListener("ratechange", () => {
    document.getElementById("speedControl").value = String(player.playbackRate);
});
player.addEventListener("volumechange", syncVolume);
for (const event of ["timeupdate","durationchange","loadedmetadata","progress","seeked","ended","emptied"]) {
    player.addEventListener(event, updateTimeline);
}
player.addEventListener("play", () => {
    if (currentDirectMovie && !activeVideoMovie && player.readyState >= 1) {
        activeVideoMovie = currentDirectMovie;
        lastResumeSave = 0;
    }
    showVideoStatus("");
    updatePlayControls();
    revealVideoControls();
});
player.addEventListener("pause", () => {
    setPlayerLoading(false);
    updatePlayControls();
    revealVideoControls();
});
for (const event of ["playing","canplay","seeked","ended","error"]) {
    player.addEventListener(event, () => { setPlayerLoading(false); updatePlayControls(); revealVideoControls(); });
}
player.addEventListener("waiting", () => {
    if (currentDirectMovie && !player.paused) setPlayerLoading(true);
});
player.addEventListener("seeking", () => {
    if (currentDirectMovie && !player.paused && player.readyState < 2) setPlayerLoading(true);
});
player.addEventListener("click", togglePlay);
playerContainerForControls.addEventListener("keydown", event => {
    if (!currentDirectMovie || event.altKey || event.ctrlKey || event.metaKey || event.repeat
        || (event.target !== playerContainerForControls && event.target !== player)) return;
    const key = event.key.toLowerCase();
    if (key === " " || key === "k") togglePlay();
    else if (key === "j") skipVideo(-10);
    else if (key === "l") skipVideo(10);
    else if (key === "arrowleft") skipVideo(-5);
    else if (key === "arrowright") skipVideo(5);
    else if (key === "m") toggleMute();
    else if (key === "f") toggleFullscreen();
    else return;
    event.preventDefault();
});
syncVolume();
updateTimeline();
updatePlayControls();
syncTheaterMode();

let selectedGenre = "all";
function filterCategory(category) {
    selectedGenre = category;
    document.querySelectorAll(".categories button").forEach(button => {
        button.setAttribute("aria-pressed", String(button.dataset.genre === category));
    });
    searchMovies();
}
function searchMovies() {
    const search = document.getElementById("search");
    const value = search.value.trim().toLowerCase();
    let total = 0;
    for (const [genre, row] of movieRails) {
        let count = 0;
        row.rail.querySelectorAll(".movie").forEach(card => {
            const matches = (selectedGenre === "all" || selectedGenre === genre)
                && card.querySelector("h3").textContent.toLowerCase().includes(value);
            card.hidden = !matches;
            if (matches) count++;
        });
        row.section.hidden = count === 0;
        if (count) {
            row.rail.scrollLeft = 0;
            requestAnimationFrame(() => updateRailControls(row));
        }
        total += count;
    }
    document.getElementById("catalogEmpty").hidden = total !== 0;
    document.getElementById("clearSearch").hidden = search.value === "";
}
const catalog = __MUCYO_CATALOG_JSON__;
const extraMovies = catalog.map(movie => [movie.title, movie.genre, movie.video]);
const catalogByTitle = new Map(catalog.map(movie => [movie.title, movie]));
function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function watchLabel(title, video) {
    const movie = catalogByTitle.get(title);
    return movie?.trailer ? "WATCH TRAILER" : movie?.video_available ? "PLAY VIDEO" : "MORE INFO";
}
let watchlist = JSON.parse(
    localStorage.getItem("mucyoWatchlist") || "[]"
);
const movieContainer = document.getElementById("movies");
const moviePosters = new Map();
const movieRails = new Map();
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
function updateRailControls(row) {
    row.previous.disabled = row.rail.scrollLeft < 2;
    row.next.disabled = row.rail.scrollLeft + row.rail.clientWidth >= row.rail.scrollWidth - 2;
}
function createMovieRail(genre) {
    if (movieRails.has(genre)) return movieRails.get(genre);
    const label = genre.charAt(0).toUpperCase() + genre.slice(1);
    const section = document.createElement("section");
    section.className = "category-row";
    const heading = document.createElement("div");
    heading.className = "category-heading";
    const title = document.createElement("h3");
    title.textContent = label;
    title.id = "category-title-" + genre;
    section.setAttribute("aria-labelledby", title.id);
    const controls = document.createElement("div");
    controls.className = "rail-controls";
    const previous = document.createElement("button");
    const next = document.createElement("button");
    previous.type = next.type = "button";
    previous.textContent = "‹";
    next.textContent = "›";
    previous.setAttribute("aria-label", "Scroll " + label + " left");
    next.setAttribute("aria-label", "Scroll " + label + " right");
    const rail = document.createElement("div");
    rail.className = "category-rail";
    rail.tabIndex = 0;
    rail.setAttribute("aria-label", label + " movies");
    const row = {section, rail, previous, next};
    const scroll = direction => rail.scrollBy({
        left: direction * Math.max(rail.clientWidth * .85, 180),
        behavior: reduceMotion.matches ? "instant" : "smooth"
    });
    previous.addEventListener("click", () => scroll(-1));
    next.addEventListener("click", () => scroll(1));
    rail.addEventListener("scroll", () => updateRailControls(row), {passive:true});
    controls.append(previous, next);
    heading.append(title, controls);
    section.append(heading, rail);
    movieContainer.appendChild(section);
    movieRails.set(genre, row);
    return row;
}
for (const genre of ["animation", "adventure", "comedy", "action"]) createMovieRail(genre);
document.getElementById("clearSearch").addEventListener("click", () => {
    document.getElementById("search").value = "";
    searchMovies();
    document.getElementById("search").focus();
});
window.addEventListener("resize", () => {
    for (const row of movieRails.values()) updateRailControls(row);
});

extraMovies.forEach(movie => {
    const card = document.createElement("div");
    card.className = "movie";
    card.dataset.category = movie[1];

card.innerHTML = `
    <img class="poster" loading="lazy" decoding="async" alt="${escapeHtml(movie[0])} poster">
    <h3>${escapeHtml(movie[0])}</h3>
    <p class="description"></p>
`;

const poster = card.querySelector(".poster");
moviePosters.set(movie[0], poster);
card.querySelector(".description").textContent = catalogByTitle.get(movie[0]).summary || "No synopsis available.";
const customPoster = catalogByTitle.get(movie[0]).poster;
if (customPoster) {
    poster.src = customPoster;
} else {
    fetch(`https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(movie[0])}`)
    .then(response => response.json())
    .then(data => {
        poster.src = data.thumbnail
            ? data.thumbnail.source
            : "https://placehold.co/220x300/171717/ffffff?text=No+Poster";
    })
    .catch(() => {
        poster.src = "https://placehold.co/220x300/171717/ffffff?text=No+Poster";
    });
}const watchButton = document.createElement("button");
watchButton.textContent = watchLabel(movie[0], movie[2]);
watchButton.className = "watch-button";

watchButton.addEventListener("click", (event) => {
    event.stopPropagation();
    openMovieDetails(movie[0], movie[2], movie[1]);
});
card.appendChild(watchButton);

const watchlistForm = document.createElement("form");
watchlistForm.method = "POST";
watchlistForm.action = "/watchlist/add";

const movieInput = document.createElement("input");
movieInput.type = "hidden";
movieInput.name = "movie_title";
movieInput.value = movie[0];

const watchlistButton = document.createElement("button");
watchlistButton.type = "submit";
watchlistButton.textContent = "+ Watchlist";
watchlistButton.setAttribute("aria-label", "Add " + movie[0] + " to watchlist");
watchlistForm.addEventListener("click", event => event.stopPropagation());
watchlistButton.className = "watch-button watchlist-button";

watchlistForm.appendChild(movieInput);
watchlistForm.appendChild(watchlistButton);
card.appendChild(watchlistForm);

card.addEventListener("click", () => {
   
    openMovieDetails(movie[0], movie[2], movie[1]);
});

createMovieRail(movie[1]).rail.appendChild(card);
});
searchMovies();

function renderTrending() {
    const rail = document.getElementById("trendingRail");
    const empty = document.getElementById("trendingEmpty");
    rail.innerHTML = "";
    const ranked = catalog.filter(movie => movie.trailer && movie.launches_7d > 0)
        .sort((a,b) => b.launches_7d - a.launches_7d || a.title.localeCompare(b.title))
        .slice(0,10);
    empty.hidden = ranked.length > 0;
    rail.hidden = ranked.length === 0;
    for (const movie of ranked) {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "trending-card";
        const poster = document.createElement("img");
        poster.alt = movie.title + " poster";
        poster.loading = "lazy";
        const mainPoster = moviePosters.get(movie.title);
        if (mainPoster) {
            const updatePoster = () => {
                if (mainPoster.getAttribute("src")) poster.src = mainPoster.src;
            };
            updatePoster();
            // Reuse the catalog's poster, including asynchronously loaded posters.
            mainPoster.addEventListener("load", updatePoster, {once:true});
        }
        const title = document.createElement("strong");
        title.textContent = movie.title;
        const count = document.createElement("small");
        count.textContent = movie.launches_7d + (movie.launches_7d === 1 ? " trailer launch" : " trailer launches");
        card.appendChild(poster);
        card.appendChild(title);
        card.appendChild(count);
        card.addEventListener("click", () => openMovieDetails(movie.title, movie.video, movie.genre));
        rail.appendChild(card);
    }
}

const launchCooldownMs = 30 * 60 * 1000;
const recentLaunches = new Map();
const pendingLaunches = new Set();

async function recordTrailerLaunch(title) {
    const movie = catalogByTitle.get(title);
    if (!movie?.trailer || pendingLaunches.has(movie.id)) return;
    const key = "mucyoLaunch_" + movie.id;
    let previous = recentLaunches.get(movie.id) || 0;
    try {
        previous = Math.max(previous, Number(sessionStorage.getItem(key)) || 0);
    } catch (_) { /* Private browser settings may block storage. */ }
    if (Date.now() - previous < launchCooldownMs) return;
    pendingLaunches.add(movie.id);
    try {
        const response = await fetch("/api/trailer-launch", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({movie_id: movie.id}),
            keepalive: true
        });
        if (response.status === 204) {
            const now = Date.now();
            recentLaunches.set(movie.id, now);
            try { sessionStorage.setItem(key, String(now)); } catch (_) {}
            movie.launches_7d = Number(movie.launches_7d || 0) + 1;
            renderTrending();
        }
    } catch (_) {
        // Analytics must never interrupt trailer playback.
    } finally {
        pendingLaunches.delete(movie.id);
    }
}

renderTrending();

const resumeStorageKey = "mucyoContinueWatchingV1";
let resumeHistory = {};
try {
    const parsed = JSON.parse(localStorage.getItem(resumeStorageKey) || "{}");
    if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) resumeHistory = parsed;
} catch (_) {}
let activeVideoMovie = null;
let videoLoadToken = 0;
let lastResumeSave = 0;

function persistResumeHistory() {
    try { localStorage.setItem(resumeStorageKey, JSON.stringify(resumeHistory)); } catch (_) {}
}
function resumeEntry(movie) {
    if (!movie?.video_available) return null;
    const entry = resumeHistory[String(movie.id)];
    if (!entry || entry.video !== movie.video || !Number.isFinite(entry.seconds) || !Number.isFinite(entry.duration) ||
        !Number.isFinite(entry.updated) || entry.seconds < 1 || entry.seconds >= entry.duration - 0.25) return null;
    return entry;
}
function displayClock(seconds) {
    const n = Math.max(0, Math.floor(seconds));
    return Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0");
}
function clearLegacyProgress(movie) {
    try {
        localStorage.removeItem("progress_" + movie.video);
        localStorage.removeItem("progress_" + new URL(movie.video, document.baseURI).href);
    } catch (_) {}
}
function removeResume(movie) {
    delete resumeHistory[String(movie.id)];
    clearLegacyProgress(movie);
    persistResumeHistory();
}
function getOldProgress(movie) {
    try {
        const direct = localStorage.getItem("progress_" + movie.video);
        const absolute = localStorage.getItem("progress_" + new URL(movie.video, document.baseURI).href);
        const value = Number(direct ?? absolute);
        return Number.isFinite(value) ? value : 0;
    } catch (_) { return 0; }
}
function saveActiveVideoProgress(force=false) {
    const movie = activeVideoMovie;
    if (!movie) return;
    const now = Date.now();
    if (!force && now - lastResumeSave < 5000) return;
    const duration = player.duration;
    const seconds = player.currentTime;
    if (!Number.isFinite(duration) || duration <= 0 || !Number.isFinite(seconds) || seconds < 0) return;
    if (player.ended || seconds >= duration - 0.25) {
        removeResume(movie);
    } else if (seconds < 1 && resumeHistory[String(movie.id)]) {
        removeResume(movie);
    } else if (seconds >= 1) {
        resumeHistory[String(movie.id)] = {video: movie.video, seconds, duration, updated: now};
        // Keep just the 50 most recent entries on this browser.
        const keys = Object.keys(resumeHistory).sort((a,b) => (resumeHistory[b]?.updated || 0) - (resumeHistory[a]?.updated || 0));
        keys.slice(50).forEach(key => delete resumeHistory[key]);
        persistResumeHistory();
    }
    lastResumeSave = now;
    renderContinueWatching();
}
function createResumePoster(movie) {
    const poster = document.createElement("img");
    poster.alt = movie.title + " poster";
    poster.loading = "lazy";
    const mainPoster = moviePosters.get(movie.title);
    if (mainPoster) {
        const refresh = () => { if (mainPoster.getAttribute("src")) poster.src = mainPoster.src; };
        refresh();
        mainPoster.addEventListener("load", refresh, {once:true});
    }
    return poster;
}
function renderContinueWatching() {
    const rail = document.getElementById("continueRail");
    const empty = document.getElementById("continueEmpty");
    rail.innerHTML = "";
    const resumable = catalog.map(movie => [movie, resumeEntry(movie)]).filter(pair => pair[1])
        .sort((a,b) => b[1].updated - a[1].updated).slice(0,10);
    empty.hidden = resumable.length > 0;
    rail.hidden = resumable.length === 0;
    for (const [movie, entry] of resumable) {
        const card = document.createElement("article");
        card.className = "resume-card";
        const title = document.createElement("strong");
        title.textContent = movie.title;
        const progress = document.createElement("progress");
        progress.max = entry.duration;
        progress.value = entry.seconds;
        progress.setAttribute("aria-label", movie.title + " viewing progress");
        const time = document.createElement("small");
        time.textContent = displayClock(entry.seconds) + " watched · " + displayClock(entry.duration - entry.seconds) + " left";
        const resume = document.createElement("button");
        resume.type = "button";
        resume.className = "resume-action";
        resume.textContent = "▶ RESUME";
        resume.addEventListener("click", () => {
            openMovieDetails(movie.title, movie.video, movie.genre);
            startDirectPlayback(movie);
        });
        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "resume-remove";
        remove.textContent = "Remove";
        remove.addEventListener("click", () => {
            removeResume(movie);
            renderContinueWatching();
        });
        card.appendChild(createResumePoster(movie));
        card.appendChild(title);
        card.appendChild(progress);
        card.appendChild(time);
        card.appendChild(resume);
        card.appendChild(remove);
        rail.appendChild(card);
    }
}
function showVideoStatus(message) {
    const status = document.getElementById("videoStatus");
    status.textContent = message;
    status.hidden = !message;
}
function stopTrailers() {
    for (const id of ["youtubeTrailerPlayer","trailerFrame"]) {
        document.getElementById(id).removeAttribute("src");
    }
    document.getElementById("youtubeTrailerPlayer").style.display = "none";
    document.getElementById("trailerContainer").style.display = "none";
}
function stopDirectPlayback() {
    saveActiveVideoProgress(true);
    activeVideoMovie = null;
    currentDirectMovie = null;
    videoLoadToken++;
    player.onloadedmetadata = null;
    clearTimeout(controlsHideTimer);
    playerContainerForControls.classList.remove("hide-controls");
    setPlayerLoading(false);
    player.pause();
    document.getElementById("videoSource").removeAttribute("src");
    player.removeAttribute("src");
    player.load();
    directStage.hidden = true;
    updateTimeline();
    updatePlayControls();
}
function showDetailsPlayer(movie, kind) {
    document.getElementById("player").hidden = false;
    document.getElementById("playerHeading").textContent = kind === "trailer" ? "Trailer" : "Now playing";
    document.getElementById("playerMovieTitle").textContent = movie.title;
    document.getElementById("trailerButton").hidden = kind !== "video" || !movie.trailer;
    document.getElementById("trailerFullscreen").hidden = kind !== "trailer";
    syncTheaterMode();
    updateFullscreenButtons();
}
function closeDetailsPlayer() {
    stopDirectPlayback();
    stopTrailers();
    showVideoStatus("");
    document.getElementById("player").hidden = true;
    const movie = catalogByTitle.get(selectedDetailTitle);
    if (movie?.video_available) {
        const label = resumeEntry(movie) ? "▶ Resume video" : "▶ Play video";
        document.getElementById("detailsVideo").textContent = label;
        if (!movie.trailer) document.getElementById("detailsWatch").textContent = label;
    }
    document.getElementById("detailsWatch").focus({preventScroll:true});
    document.querySelector(".details-hero").scrollIntoView({behavior:reduceMotion.matches ? "instant" : "smooth"});
}
function startDirectPlayback(movie) {
    if (!movie?.video_available) {
        showVideoStatus("This video is not currently available.");
        return;
    }
    stopDirectPlayback();
    stopTrailers();
    showVideoStatus("");
    currentDirectMovie = movie;
    showDetailsPlayer(movie, "video");
    directStage.hidden = false;
    setPlayerLoading(true);
    updateTimeline();
    syncVolume();
    document.getElementById("speedControl").value = String(player.playbackRate || 1);
    const token = ++videoLoadToken;
    const source = document.getElementById("videoSource");
    const saved = resumeEntry(movie)?.seconds ?? getOldProgress(movie);
    player.onloadedmetadata = function() {
        if (token !== videoLoadToken) return;
        activeVideoMovie = movie;
        lastResumeSave = 0;
        if (Number.isFinite(saved) && saved >= 1 && saved < player.duration - 0.25) {
            player.currentTime = saved;
        }
        updateTimeline();
    };
    source.src = movie.video;
    player.load();
    // Invoke play from the user click, then restore on loadedmetadata.
    player.play().catch(error => {
        if (token === videoLoadToken && error.name !== "AbortError") {
            setPlayerLoading(false);
            showVideoStatus("Press the play button to start the video.");
        }
    });
    document.getElementById("player").scrollIntoView({behavior:reduceMotion.matches ? "instant" : "smooth", block:"start"});
    playerContainerForControls.focus({preventScroll:true});
}
function startTrailerPlayback(movie) {
    if (!movie?.trailer) return;
    stopDirectPlayback();
    stopTrailers();
    showVideoStatus("");
    showDetailsPlayer(movie, "trailer");
    const trailer = document.getElementById("youtubeTrailerPlayer");
    trailer.title = movie.title + " trailer";
    trailer.style.display = "block";
    trailer.src = "https://www.youtube-nocookie.com/embed/" + movie.trailer + "?autoplay=1&rel=0";
    document.getElementById("player").scrollIntoView({behavior:reduceMotion.matches ? "instant" : "smooth", block:"start"});
    recordTrailerLaunch(movie.title);
}
player.addEventListener("timeupdate", () => saveActiveVideoProgress());
player.addEventListener("pause", () => saveActiveVideoProgress(true));
player.addEventListener("seeked", () => saveActiveVideoProgress(true));
player.addEventListener("ended", () => {
    if (activeVideoMovie) {
        removeResume(activeVideoMovie);
        activeVideoMovie = null;
        renderContinueWatching();
    }
});
player.addEventListener("error", () => {
    if (currentDirectMovie && document.getElementById("videoSource").getAttribute("src")) {
        setPlayerLoading(false);
        showVideoStatus("This video could not be loaded. Please try again or choose a trailer.");
    }
});
window.addEventListener("pagehide", () => saveActiveVideoProgress(true));
document.addEventListener("visibilitychange", () => {
    if (document.hidden) saveActiveVideoProgress(true);
});
renderContinueWatching();


function renderWatchlist() {
    const container = document.getElementById("watchlistMovies");
    container.innerHTML = "";
    document.getElementById("watchlistSection").hidden = !watchlist.some(title => catalogByTitle.has(title));

    watchlist.forEach(title => {
        const movie = extraMovies.find(item => item[0] === title);
        if (!movie) return;

        const mainCard = [...document.querySelectorAll("#movies .movie")]
            .find(card =>
                card.querySelector("h3")?.textContent.trim() === title
            );

        const poster = mainCard?.querySelector("img")?.src || "";

        const card = document.createElement("div");
        card.className = "movie";

        card.innerHTML = `
            <img class="poster" src="${escapeHtml(poster)}" alt="${escapeHtml(title)} poster">
            <h3>${escapeHtml(title)}</h3>
            <button class="watch-button">${watchLabel(title, movie[2])}</button>
            <button class="watchlist-button">REMOVE ❤️</button>
        `;

        card.querySelector(".watch-button").onclick = () => {
            openMovieDetails(movie[0], movie[2], movie[1]);
        };

        card.querySelector(".watchlist-button").onclick = () => {
            watchlist = watchlist.filter(item => item !== title);
            localStorage.setItem("mucyoWatchlist", JSON.stringify(watchlist));
            renderWatchlist();
        };

        container.appendChild(card);
    });
}

renderWatchlist();

// Reuse the catalog's existing artwork; do not request any new movie assets.
let detailArtworkObservers = [];
let detailReturnFocus = null;
let detailBodyOverflow = "";
let detailBackgroundElements = [];
let selectedDetailTitle = "";
function clearDetailsArtwork() {
    for (const observer of detailArtworkObservers) observer.disconnect();
    detailArtworkObservers = [];
}
function useCatalogPoster(movie, callback) {
    const mainPoster = moviePosters.get(movie.title);
    const refresh = () => callback(movie.poster || mainPoster?.getAttribute("src") || "");
    refresh();
    if (!movie.poster && mainPoster && typeof MutationObserver !== "undefined") {
        const observer = new MutationObserver(refresh);
        observer.observe(mainPoster, {attributes:true, attributeFilter:["src"]});
        detailArtworkObservers.push(observer);
    }
}
function fillDetailsMetadata(name, value) {
    document.getElementById("details" + name).textContent = value || "";
    document.getElementById("details" + name + "Group").hidden = !value;
}
const detailSimilarRail = document.getElementById("similarMovies");
const detailSimilarRow = {
    rail: detailSimilarRail,
    previous: document.getElementById("similarPrev"),
    next: document.getElementById("similarNext")
};
function scrollSimilar(direction) {
    detailSimilarRail.scrollBy({
        left: direction * Math.max(detailSimilarRail.clientWidth * .85, 150),
        behavior: reduceMotion.matches ? "instant" : "smooth"
    });
}
detailSimilarRow.previous.addEventListener("click", () => scrollSimilar(-1));
detailSimilarRow.next.addEventListener("click", () => scrollSimilar(1));
detailSimilarRail.addEventListener("scroll", () => updateRailControls(detailSimilarRow), {passive:true});
window.addEventListener("resize", () => updateRailControls(detailSimilarRow));

function openMovieDetails(title, videoUrl, genre) {
    const info = catalogByTitle.get(title);
    if (!info) return;
    const popup = document.getElementById("movieDetails");
    const alreadyOpen = popup.style.display === "block";
    if (!alreadyOpen) {
        detailReturnFocus = document.activeElement;
        detailBodyOverflow = document.body.style.overflow;
        document.body.style.overflow = "hidden";
        detailBackgroundElements = Array.from(document.body.children)
            .filter(element => element !== popup && !element.inert && element.tagName !== "SCRIPT");
        detailBackgroundElements.forEach(element => { element.inert = true; });
    }
    clearDetailsArtwork();
    stopDirectPlayback();
    stopTrailers();
    showVideoStatus("");
    document.getElementById("player").hidden = true;
    selectedDetailTitle = title;
    // Suspend the background preview so it does not keep loading behind the dialog.
    clearTimeout(featuredChangeTimer);
    heroFrame.removeAttribute("src");
    heroFrame.hidden = true;
    document.getElementById("featuredTitle").style.opacity = "1";
    document.getElementById("featuredDescription").style.opacity = "1";

    document.getElementById("detailsTitle").textContent = title;
    document.getElementById("detailsGenre").textContent = info.genre || "Movie";
    document.getElementById("detailsSummary").textContent = info.summary || "No synopsis available.";
    fillDetailsMetadata("Date", info.date);
    fillDetailsMetadata("Duration", info.duration);
    fillDetailsMetadata("Language", info.language);
    fillDetailsMetadata("Quality", info.quality);
    document.getElementById("detailsWatchlistTitle").value = title;
    const artwork = document.getElementById("detailsPoster");
    const fallback = document.getElementById("detailsPosterFallback");
    const backdrop = document.getElementById("detailsBackdrop");
    artwork.alt = title + " poster";
    artwork.hidden = true;
    fallback.hidden = false;
    backdrop.style.backgroundImage = "none";
    artwork.removeAttribute("src");
    artwork.onload = () => { artwork.hidden = false; fallback.hidden = true; };
    artwork.onerror = () => {
        artwork.hidden = true;
        fallback.hidden = false;
        backdrop.style.backgroundImage = "none";
    };
    useCatalogPoster(info, source => {
        if (selectedDetailTitle !== title || !source) return;
        backdrop.style.backgroundImage = "url(" + JSON.stringify(source) + ")";
        artwork.src = source;
    });

    const detailsWatch = document.getElementById("detailsWatch");
    const detailsVideo = document.getElementById("detailsVideo");
    const availability = document.getElementById("detailsAvailability");
    const hasTrailer = Boolean(info.trailer);
    const hasVideo = Boolean(info.video_available);
    const resumeLabel = resumeEntry(info) ? "▶ Resume video" : "▶ Play video";
    detailsWatch.textContent = hasTrailer ? "▶ Watch trailer" : hasVideo ? resumeLabel : "Not available";
    detailsWatch.disabled = !hasTrailer && !hasVideo;
    detailsVideo.hidden = !(hasTrailer && hasVideo);
    detailsVideo.textContent = resumeLabel;
    detailsVideo.onclick = () => startDirectPlayback(info);
    detailsWatch.onclick = () => {
        if (hasTrailer) startTrailerPlayback(info);
        else if (hasVideo) startDirectPlayback(info);
    };
    availability.hidden = hasVideo;
    availability.textContent = hasTrailer ? "Trailer available. Full video is not currently available." : "No trailer or video is available yet.";

    detailSimilarRail.innerHTML = "";
    const matchingMovies = catalog.filter(movie => movie.title !== title && movie.genre === info.genre);
    const otherMovies = catalog.filter(movie => movie.title !== title && movie.genre !== info.genre);
    const recommendations = [...matchingMovies, ...otherMovies].slice(0, 6);
    document.getElementById("detailsRecommendations").hidden = recommendations.length === 0;
    for (const movie of recommendations) {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "similar-card";
        const imageWrap = document.createElement("div");
        imageWrap.className = "similar-poster";
        const noPoster = document.createElement("span");
        noPoster.textContent = "Poster unavailable";
        const image = document.createElement("img");
        image.alt = movie.title + " poster";
        image.decoding = "async";
        image.hidden = true;
        image.onload = () => { image.hidden = false; noPoster.hidden = true; };
        image.onerror = () => { image.hidden = true; noPoster.hidden = false; };
        useCatalogPoster(movie, source => { if (source) image.src = source; });
        imageWrap.append(noPoster, image);
        const label = document.createElement("strong");
        label.textContent = movie.title;
        const category = document.createElement("small");
        category.textContent = movie.genre;
        card.append(imageWrap, label, category);
        card.addEventListener("click", () => openMovieDetails(movie.title, movie.video, movie.genre));
        detailSimilarRail.appendChild(card);
    }
    popup.style.display = "block";
    popup.scrollTop = 0;
    detailSimilarRail.scrollLeft = 0;
    requestAnimationFrame(() => updateRailControls(detailSimilarRow));
    document.getElementById("detailsBack").focus({preventScroll:true});
}
function closeMovieDetails() {
    const popup = document.getElementById("movieDetails");
    if (popup.style.display !== "block") return;
    clearDetailsArtwork();
    selectedDetailTitle = "";
    stopDirectPlayback();
    stopTrailers();
    showVideoStatus("");
    document.getElementById("player").hidden = true;
    popup.style.display = "none";
    document.body.style.overflow = detailBodyOverflow;
    detailBackgroundElements.forEach(element => { element.inert = false; });
    detailBackgroundElements = [];
    renderContinueWatching();
    if (detailReturnFocus?.isConnected) detailReturnFocus.focus({preventScroll:true});
    detailReturnFocus = null;
    showFeaturedMovie();
}
document.addEventListener("keydown", event => {
    const dialog = document.getElementById("movieDetails");
    if (dialog.style.display !== "block" || fullscreenElement()) return;
    if (event.key === "Escape") {
        event.preventDefault();
        closeMovieDetails();
    } else if (event.key === "Tab") {
        const elements = Array.from(dialog.querySelectorAll('button:not([disabled]), a[href], input:not([type="hidden"]), select, iframe, [tabindex="0"]'))
            .filter(element => element.getClientRects().length > 0);
        if (!elements.length) return;
        const first = elements[0], last = elements[elements.length - 1];
        if (event.shiftKey && document.activeElement === first) {
            event.preventDefault(); last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault(); first.focus();
        }
    }
});
const dailyFeaturedMovies = catalog.filter(movie => movie.featured_rank > 0)
    .sort((a,b) => a.featured_rank - b.featured_rank)
    .map(movie => ({title: movie.title, description: movie.summary, genre: movie.genre, video: movie.video, poster: movie.poster}));
if (!dailyFeaturedMovies.length && catalog.length) {
    const movie = catalog[0];
    dailyFeaturedMovies.push({title: movie.title, description: movie.summary, genre: movie.genre, video: movie.video, poster: movie.poster});
}
const today = new Date();
const dayNumber = Math.floor(
    Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()) /
    86400000
);

let featuredIndex = dailyFeaturedMovies.length ? dayNumber % dailyFeaturedMovies.length : 0;

let previewPaused = reduceMotion.matches;
let featuredChangeTimer;
const heroPanel = document.getElementById("featuredMovie");
const heroFrame = document.getElementById("featuredTrailerFrame");
const heroPause = document.getElementById("featuredPause");
function showFeaturedMovie() {
    const featured = dailyFeaturedMovies[featuredIndex];
    if (!featured) {
        heroPanel.hidden = true;
        return;
    }
    const title = document.getElementById("featuredTitle");
    const description = document.getElementById("featuredDescription");
    const watch = document.getElementById("featuredWatch");
    const update = () => {
        title.textContent = featured.title;
        description.textContent = featured.description || "";
        const fallback = "linear-gradient(115deg, #101d30, #152c45)";
        const poster = featured.poster || moviePosters.get(featured.title)?.getAttribute("src");
        // Poster URLs are already constrained by the catalog. Set the CSS string safely.
        heroPanel.style.backgroundImage = poster
            ? "linear-gradient(90deg, #08111f 7%, rgba(8,17,31,.18) 85%), url(" + JSON.stringify(poster) + ")"
            : fallback;
        watch.textContent = watchLabel(featured.title, featured.video) === "MORE INFO"
            ? "More info" : "▶ " + watchLabel(featured.title, featured.video);
        watch.onclick = () => openMovieDetails(featured.title, featured.video, featured.genre);
        const videoId = catalogByTitle.get(featured.title)?.trailer;
        if (!previewPaused && videoId && !document.hidden && document.getElementById("movieDetails").style.display !== "block") {
            const url = "https://www.youtube-nocookie.com/embed/" + videoId
                + "?autoplay=1&mute=1&loop=1&playlist=" + videoId + "&controls=0&playsinline=1";
            if (heroFrame.getAttribute("src") !== url) heroFrame.src = url;
            heroFrame.hidden = false;
        } else {
            heroFrame.removeAttribute("src");
            heroFrame.hidden = true;
        }
        title.style.opacity = description.style.opacity = "1";
    };
    clearTimeout(featuredChangeTimer);
    if (reduceMotion.matches || previewPaused) {
        update();
    } else {
        title.style.opacity = description.style.opacity = "0";
        featuredChangeTimer = setTimeout(update, 180);
    }
}
function moveFeatured(direction) {
    if (!dailyFeaturedMovies.length) return;
    featuredIndex = (featuredIndex + direction + dailyFeaturedMovies.length) % dailyFeaturedMovies.length;
    showFeaturedMovie();
}
function syncFeaturedControls() {
    heroPause.textContent = previewPaused ? "Play preview" : "Pause preview";
    heroPause.setAttribute("aria-pressed", String(previewPaused));
    document.getElementById("featuredPrev").disabled = dailyFeaturedMovies.length < 2;
    document.getElementById("featuredNext").disabled = dailyFeaturedMovies.length < 2;
}
document.getElementById("featuredPrev").addEventListener("click", () => moveFeatured(-1));
document.getElementById("featuredNext").addEventListener("click", () => moveFeatured(1));
heroPause.addEventListener("click", () => {
    previewPaused = !previewPaused;
    syncFeaturedControls();
    showFeaturedMovie();
});
document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
        clearTimeout(featuredChangeTimer);
        heroFrame.removeAttribute("src");
        heroFrame.hidden = true;
        document.getElementById("featuredTitle").style.opacity = "1";
        document.getElementById("featuredDescription").style.opacity = "1";
    } else {
        showFeaturedMovie();
    }
});
syncFeaturedControls();

const trailerButton = document.getElementById("trailerButton");
const trailerContainer = document.getElementById("trailerContainer");
const trailerFrame = document.getElementById("trailerFrame");

showFeaturedMovie();

setInterval(() => {
    if (!previewPaused && !document.hidden && dailyFeaturedMovies.length > 1
        && document.getElementById("movieDetails").style.display !== "block"
        && !heroPanel.contains(document.activeElement)) {
        moveFeatured(1);
    }
}, 8000);

trailerButton.addEventListener("click", function() {
    const title = document.getElementById("detailsTitle").textContent.trim();
    const movie = catalogByTitle.get(title);
    if (!movie?.trailer) {
        alert("A trailer has not been added for " + title + " yet.");
        return;
    }
    startTrailerPlayback(movie);
});
// Deep-link to the existing details screen when opening a saved movie.
const linkedTitle = new URLSearchParams(window.location.search).get("movie");
if (linkedTitle && catalogByTitle.has(linkedTitle)) {
    const linkedMovie = catalogByTitle.get(linkedTitle);
    openMovieDetails(linkedMovie.title, linkedMovie.video, linkedMovie.genre);
}

</script>

</body>
</html>
"""

class Website(BaseHTTPRequestHandler):
    def admin_send(self, title, content, status=200, cookie=None):
        page = admin_document(title, content).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(page)

    def admin_redirect(self, destination="/admin", cookie=None):
        self.send_response(303)
        self.send_header("Location", destination)
        self.send_header("Cache-Control", "no-store")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()

    def admin_cookie(self, token, max_age=28800):
        secure = "; Secure" if os.environ.get("RENDER") or os.environ.get("MUCYO_ADMIN_HTTPS") == "1" else ""
        return f"mucyo_admin={token}; Max-Age={max_age}; Path=/admin; HttpOnly; SameSite=Strict{secure}"

    def admin_session(self):
        now = time.monotonic()
        for token, record in list(admin_sessions.items()):
            if record["expires"] <= now:
                del admin_sessions[token]
        try:
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            item = cookies.get("mucyo_admin")
            token = item.value if item else ""
        except CookieError:
            token = ""
        return token, admin_sessions.get(token) if ADMIN_ENABLED else None

    def admin_login_page(self, message="", status=200):
        if not ADMIN_ENABLED:
            self.admin_send("Admin disabled", """<section class="panel compact"><h1>Admin is disabled</h1>
            <p>Set MUCYO_ADMIN_PASSWORD to a private password of at least 12 characters,
            then restart the server.</p><a href="/">Back to movies</a></section>""", 503)
            return
        notice = '<p class="notice error">' + html_escape(message) + '</p>' if message else ""
        self.admin_send("Admin sign in", """<section class="panel compact"><h1>Admin sign in</h1>
        <p class="muted">Use your separate administrator password.</p>""" + notice + """
        <form method="post" action="/admin/login">
        <label for="password">Password</label><input id="password" name="password" type="password" required maxlength="256" autocomplete="current-password">
        <div class="actions"><button type="submit">Sign in</button></div></form></section>""", status)

    def admin_form_page(self, session, movie=None, message="", status=200):
        movie = movie or {}
        is_edit = bool(movie.get("id"))
        title = "Edit movie" if is_edit else "Add movie"
        def field(key):
            return html_escape(str(movie.get(key, "")), quote=True)
        genres = "".join(f'<option value="{g}"' + (' selected' if movie.get("genre") == g else '') + f'>{g.title()}</option>' for g in ADMIN_GENRES)
        notice = '<p class="notice error">' + html_escape(message) + '</p>' if message else ""
        self.admin_send(title, f"""<a href="/admin">← Back to dashboard</a>
        <section class="panel"><h1>{title}</h1>{notice}
        <form method="post" action="/admin/save">
        <input type="hidden" name="csrf" value="{session['csrf']}">
        <input type="hidden" name="id" value="{field('id')}">
        <div class="fields"><div><label for="title">Movie title</label>
        <input id="title" name="title" required maxlength="160" value="{field('title')}"></div>
        <div><label for="genre">Category</label><select id="genre" name="genre">{genres}</select></div>
        <div><label for="date">Release year or date</label><input id="date" name="date" maxlength="40" value="{field('date')}"></div>
        <div><label for="duration">Duration</label><input id="duration" name="duration" maxlength="40" value="{field('duration')}"></div></div>
        <label for="summary">Description</label><textarea id="summary" name="summary" maxlength="1200">{field('summary')}</textarea>
        <label for="poster">Poster URL</label><input id="poster" name="poster" maxlength="1000" value="{field('poster')}" placeholder="https://… or /posters/your-poster.jpg">
        <small>Use a poster you have permission to display. Leave blank to use the existing automatic lookup.</small>
        <label for="trailer">YouTube trailer ID</label><input id="trailer" name="trailer" maxlength="11" value="{field('trailer')}" placeholder="11-character video ID">
        <small>Use an official trailer with embedding enabled. The dashboard does not verify video availability.</small>
        <div class="actions"><button type="submit">Save movie</button><a class="btn secondary" href="/admin">Cancel</a></div>
        </form></section>""", status)

    def admin_get(self):
        from urllib.parse import parse_qs
        parsed = urlparse(self.path)
        if not ADMIN_ENABLED:
            self.admin_login_page()
            return
        token, session = self.admin_session()
        if not session:
            self.admin_login_page()
            return
        if parsed.path == "/admin/new":
            self.admin_form_page(session)
            return
        if parsed.path in ("/admin/edit", "/admin/delete"):
            movie_id = parse_qs(parsed.query).get("id", [""])[0]
            movie = next((m for m in get_catalog() if str(m["id"]) == movie_id), None)
            if not movie:
                self.admin_send("Not found", '<p class="notice error">Movie not found.</p><a href="/admin">Back to dashboard</a>', 404)
                return
            if parsed.path == "/admin/edit":
                self.admin_form_page(session, movie)
            else:
                self.admin_send("Remove movie", f"""<a href="/admin">← Back to dashboard</a>
                <section class="panel compact"><h1>Remove movie?</h1><p>{html_escape(movie['title'])} will be removed from the public catalog.</p>
                <form method="post" action="/admin/delete">
                <input type="hidden" name="csrf" value="{session['csrf']}">
                <input type="hidden" name="id" value="{movie['id']}">
                <div class="actions"><button class="danger" type="submit">Remove movie</button><a class="btn secondary" href="/admin">Cancel</a></div>
                </form></section>""")
            return
        if parsed.path not in ("/admin", "/admin/"):
            self.admin_send("Not found", '<a href="/admin">Back to dashboard</a>', 404)
            return
        movies = get_catalog()
        rows = []
        for movie in movies:
            title = html_escape(movie["title"])
            genre = html_escape(movie["genre"].title())
            media = "Trailer" if movie["trailer"] else "Existing video" if movie["video"] else "Not added"
            rows.append(f'<tr><td>{title}</td><td>{genre}</td><td>{media}</td><td>{movie["launches_7d"]}</td><td><a href="/admin/edit?id={movie["id"]}">Edit</a> &nbsp; <a href="/admin/delete?id={movie["id"]}">Remove</a></td></tr>')
        message = {"saved": "Movie saved. Your public catalog has been updated.", "removed": "Movie removed."}.get(parse_qs(parsed.query).get("status", [""])[0], "")
        notice = '<p class="notice">' + message + '</p>' if message else ""
        self.admin_send("Dashboard", f"""<div class="toolbar"><div><h1>Movie dashboard</h1>
        <p class="muted"><span class="count">{len(movies)}</span> movies · {sum(bool(m['trailer']) for m in movies)} with trailers</p></div>
        <div class="actions"><a href="/admin/new" class="btn">+ Add movie</a>
        <form class="inline" method="post" action="/admin/logout"><input type="hidden" name="csrf" value="{session['csrf']}"><button class="secondary" type="submit">Sign out</button></form></div></div>
        {notice}<section class="panel"><h2>Movie catalog</h2>
        <label for="filter">Search movies</label><input id="filter" placeholder="Find a movie by title or category">
        <div class="table-wrap"><table><thead><tr><th>Title</th><th>Category</th><th>Media</th><th>Launches (7d)</th><th>Actions</th></tr></thead>
        <tbody id="movieRows">{''.join(rows)}</tbody></table></div>
        <p id="empty" hidden>No movies match your search.</p></section>
        <script>document.getElementById("filter").addEventListener("input", function() {{
            const value = this.value.toLowerCase(); let count = 0;
            for (const row of document.querySelectorAll("#movieRows tr")) {{
                row.hidden = !row.textContent.toLowerCase().includes(value);
                if (!row.hidden) count++;
            }}
            document.getElementById("empty").hidden = count > 0;
        }});</script>""")

    def admin_post(self):
        from urllib.parse import parse_qs
        path = urlparse(self.path).path
        if not ADMIN_ENABLED:
            self.admin_login_page()
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError("Invalid form size")
            form = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True, max_num_fields=16)
        except (ValueError, UnicodeError):
            self.admin_send("Invalid form", '<p>Invalid form. Please try again.</p><a href="/admin">Back</a>', 400)
            return
        def val(key):
            return form.get(key, [""])[0].strip()
        if path == "/admin/login":
            now = time.monotonic()
            admin_attempts[:] = [attempt for attempt in admin_attempts if now - attempt < 60]
            if len(admin_attempts) >= 5:
                self.admin_login_page("Too many attempts. Wait one minute and try again.", 429)
                return
            candidate = form.get("password", [""])[0]
            if len(candidate) > 256 or not secrets.compare_digest(candidate.encode("utf-8"), ADMIN_PASSWORD.encode("utf-8")):
                admin_attempts.append(now)
                self.admin_login_page("Incorrect password.", 401)
                return
            admin_attempts.clear()
            old_token, _ = self.admin_session()
            admin_sessions.pop(old_token, None)
            token = secrets.token_urlsafe(32)
            admin_sessions[token] = {"csrf": secrets.token_urlsafe(32), "expires": now + 28800}
            self.admin_redirect(cookie=self.admin_cookie(token))
            return
        token, session = self.admin_session()
        if not session:
            self.admin_login_page("Please sign in first.", 401)
            return
        if not secrets.compare_digest(val("csrf").encode("utf-8"), session["csrf"].encode("utf-8")):
            self.admin_send("Invalid request", '<p>Invalid request. Refresh the dashboard and try again.</p><a href="/admin">Back</a>', 403)
            return
        if path == "/admin/logout":
            admin_sessions.pop(token, None)
            self.admin_redirect(cookie=self.admin_cookie("", 0))
            return
        if path not in ("/admin/save", "/admin/delete"):
            self.admin_send("Not found", '<a href="/admin">Back to dashboard</a>', 404)
            return
        movie_id = val("id")
        original = next((m for m in get_catalog() if str(m["id"]) == movie_id), None) if movie_id else None
        if movie_id and original is None or path == "/admin/delete" and original is None:
            self.admin_send("Not found", '<p>Movie not found.</p><a href="/admin">Back to dashboard</a>', 404)
            return
        if path == "/admin/delete":
            with get_database() as db:
                db.execute("DELETE FROM trailer_launch_daily WHERE movie_id=?", (original["id"],))
                db.execute("DELETE FROM admin_catalog WHERE id=?", (original["id"],))
            self.admin_redirect("/admin?status=removed")
            return
        movie = {key: val(key) for key in ("title", "genre", "summary", "poster", "trailer", "date", "duration")}
        movie["id"] = original["id"] if original else ""
        if not 1 <= len(movie["title"]) <= 160 or movie["genre"] not in ADMIN_GENRES or len(movie["summary"]) > 1200 or len(movie["poster"]) > 1000 or len(movie["date"]) > 40 or len(movie["duration"]) > 40 or not valid_poster(movie["poster"]) or (movie["trailer"] and not re.fullmatch(r"[A-Za-z0-9_-]{11}", movie["trailer"])):
            self.admin_form_page(session, movie, "Please check the title, category, field lengths, poster URL and trailer ID.", 400)
            return
        values = tuple(movie[key] for key in ("title", "genre", "summary", "poster", "trailer", "date", "duration"))
        try:
            with get_database() as db:
                if original:
                    db.execute("UPDATE admin_catalog SET title=?,genre=?,summary=?,poster=?,trailer=?,date=?,duration=? WHERE id=?", values + (original["id"],))
                    if original["title"] != movie["title"]:
                        db.execute("""UPDATE watchlist SET movie_title=? WHERE movie_title=?
                            AND NOT EXISTS (SELECT 1 FROM watchlist AS existing
                                WHERE existing.username=watchlist.username AND existing.movie_title=?)""",
                            (movie["title"], original["title"], movie["title"]))
                        db.execute("DELETE FROM watchlist WHERE movie_title=?", (original["title"],))
                else:
                    db.execute("INSERT INTO admin_catalog (title,genre,summary,poster,trailer,date,duration) VALUES (?,?,?,?,?,?,?)", values)
        except INTEGRITY_ERRORS:
            self.admin_form_page(session, movie, "A movie with that title already exists.", 409)
            return
        self.admin_redirect("/admin?status=saved")


    def login_page(self):
        html = """        <html>
        <head>
            <title>MUCYO MOVIES - Login</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico?v=mucyo1">
            <style>
                body {
                    background: #111;
                    color: white;
                    font-family: Arial;
                    text-align: center;
                    padding-top: 100px;
                }
                .login {
                    background: #222;
                    padding: 35px;
                    width: 300px;
                    margin: auto;
                    border-radius: 15px;
                }
                input, button {
                    padding: 12px;
                    margin: 10px;
                    width: 85%;
                }
                button {
                    background: red;
                    color: white;
                    border: none;
                    cursor: pointer;
                }
.watch-button {
    background: #e50914;
    color: white;
    border: none;
    padding: 17px 30px;
    border-radius: 8px;
    font-size: 18px;
    font-weight: bold;
    cursor: pointer;
    margin-top: 20px;
    width: 250px;
    transition: 0.3s;
}

.watchlist-button {
    display: inline-block;
    background: #e50914;
    color: white;
    border: none;
    padding: 10px 15px;
    margin: 8px 0;
    border-radius: 6px;
    cursor: pointer;
    font-weight: bold;
}

.watchlist-button:hover {
    background: #b20710;
}
.watch-button:hover {
    background: #ff1e2d;
    transform: scale(1.05);
    box-shadow: 0 0 15px #e50914;
}
.watch-button {
    transition: all 0.3s ease;
}

.watch-button:hover {
    background: #ff1e2d;
    transform: scale(1.05);
    box-shadow: 0 0 15px #e50914;
}

#movieDetails {
    display: none;
    position: fixed !important;
    inset: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    background: #101010 !important;
    z-index: 9999999 !important;
    overflow-y: auto !important;
    box-sizing: border-box !important;
}


.details-content {
    max-width: 1200px;
    margin: 30px auto;
}

.movie-details-layout {
    display: flex;
    align-items: flex-start;
    gap: 40px;
    width: 100%;
}

.details-poster-box {
    flex: 0 0 350px;
}

c

.details-information {
    flex: 1;
    color: white;
    padding: 15px;
}

.details-information h1 {
    font-size: 38px;
    color: white;
}

.details-information p {
    color: #ccc;
    line-height: 1.8;
}

.details-genres span {
    display: inline-block;
    background: #292929;
    padding: 10px 18px;
    border-radius: 20px;
    margin: 8px;
}

.details-extra {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    background: #202020;
    padding: 20px;
    border-radius: 12px;
}
.details-content {
    background: #222;
    color: white;
    max-width: 600px;
    margin: 30px auto;
    padding: 25px;
    border-radius: 15px;
}

.details-content img {
    width: 180px;
    max-width: 100%;
    border-radius: 10px;
}

.close-details {
    background: #e50914;
    color: white;
    padding: 10px;
    border: none;
    cursor: pointer;
    float: right;
}
.details-popup {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.9);
    z-index: 9999;
    overflow-y: auto;
    padding: 30px 15px;
}

.details-content {
    background: #222;
    color: white;
    max-width: 600px;
    margin: 30px auto;
    padding: 25px;
    border-radius: 15px;
}

.details-content img {
    width: 180px;
    max-width: 100%;
    border-radius: 10px;
}

.close-details {
    background: #e50914;
    color: white;
    padding: 10px;
    border: none;
    cursor: pointer;
    float: right;
}

.details-popup {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 999999;
    background: #101010;
    color: white;
    overflow-y: auto;
    padding: 30px;
    box-sizing: border-box;
}

.details-content {
    max-width: 1400px;
    margin: 20px auto;
    position: relative;
}

.movie-details-layout {
    display: flex !important;
    flex-direction: row !important;
    align-items: flex-start;
    gap: 45px;
    width: 100%;
}

.details-poster-box {
    flex: 0 0 440px;
    width: 440px;
}

.details-poster-box img {
    display: block;
    width: 100%;
    height: 620px;
    object-fit: cover;
    border-radius: 15px;
}

.details-information {
    flex: 1;
    min-width: 0;
    padding-top: 10px;
}
.details-poster-box img {
    width: 440px;
    max-width: 100%;
    border-radius: 15px;
}

.details-information {
    flex: 1;
    padding-top: 10px;
}

.details-information h1 {
    font-size: 42px;
    margin-bottom: 15px;
}

.details-information p {
    color: #ccc;
    line-height: 1.8;
}

.details-genres span {
    display: inline-block;
    background: #292929;
    padding: 10px 18px;
    border-radius: 25px;
    margin: 10px 5px 20px 0;
}

.close-details {
    float: right;
    background: #e50914;
    color: white;
    border: none;
    padding: 12px 20px;
    cursor: pointer;
    border-radius: 8px;
}

.download-button {
    display: inline-block;
    background: #292929;
    color: white;
    text-decoration: none;
    padding: 17px 25px;
    border: 1px solid #555;
    border-radius: 8px;
    margin-left: 10px;
    font-size: 16px;
    font-weight: bold;
    transition: 0.3s;
}

.download-button:hover {
    background: #444;
    border-color: #e50914;
}
.details-extra {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    background: #202020;
    margin-top: 30px;
    border-radius: 12px;
    padding: 15px;
    gap: 15px;
}

.details-extra small {
    color: #999;
}

@media (max-width: 750px) {
    .details-popup {
        padding: 15px 10px;
    }

    .movie-details-layout {
        flex-direction: column;
        gap: 20px;
    }

    .details-poster-box {
        width: 100%;
        flex: none;
    }

    .details-poster-box img {
        width: 100%;
        max-width: 300px;
        height: 420px;
    }

    .details-information {
        width: 100%;
        box-sizing: border-box;
        padding: 10px;
    }

    .details-information h1 {
        font-size: 28px;
    }

    .details-extra {
        grid-template-columns: repeat(2, 1fr);
    }

    .watch-button {
        width: 100%;
    }
}
  </style>         
  </head>
        <body>
<div class="login">
    <h1>MUCYO MOVIES</h1>
    <h3>Sign in to your account</h3>
    <form method="POST" action="/login">
        <input name="username" type="text" placeholder="Your username" autocomplete="username" required>
        <input name="password" type="password" autocomplete="current-password"
               placeholder="Your password" required>

        <button type="submit">ENTER MUCYO MOVIES</button>
    </form>

    <h3>Add a new profile</h3>

    <form method="POST" action="/register">
        <input name="profile_name" placeholder="Profile name" required>
<h3>Choose your avatar</h3>

<div class="avatar-options">
    <label><input type="radio" name="avatar" value="🎬" checked> 🎬</label>
    <label><input type="radio" name="avatar" value="🦁"> 🦁</label>
    <label><input type="radio" name="avatar" value="🐼"> 🐼</label>
    <label><input type="radio" name="avatar" value="🚀"> 🚀</label>
    <label><input type="radio" name="avatar" value="🦊"> 🦊</label>
    <label><input type="radio" name="avatar" value="⭐"> ⭐</label>
    <label><input type="radio" name="avatar" value="🍿"> 🍿</label>
</div>
        <input name="new_username" placeholder="Choose username" required>
        <input name="new_password" type="password"
               placeholder="Choose password (8+ characters)" required>
        <button type="submit">ADD PROFILE</button>
    </form>
    <p><a href="/" style="color:#b9cae1">Back to movies</a></p>
</div>
        </body>
        </html>
        """
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))
   
    def account_page(self, token, message="", view="profile"):
        username = sessions.get(token)
        if not username:
            self.login_page()
            return
        with get_database() as db:
            profile = db.execute(
                "SELECT profile_name, avatar FROM users WHERE username = ?", (username,)
            ).fetchone()
            if profile:
                count = db.execute(
                    "SELECT COUNT(*) FROM watchlist WHERE username = ?", (username,)
                ).fetchone()[0]
                saved = db.execute("""
                    SELECT w.movie_title, m.id, m.genre, m.poster
                    FROM watchlist AS w LEFT JOIN admin_catalog AS m ON m.title = w.movie_title
                    WHERE w.username = ? ORDER BY w.id DESC
                """, (username,)).fetchall() if view == "watchlist" else []
        if not profile:
            sessions.pop(token, None)
            self.login_page()
            return

        safe_name = html_escape(profile[0], quote=True)
        safe_username = html_escape(username, quote=True)
        avatar = profile[1] if profile[1] in ACCOUNT_AVATARS else "🎬"
        safe_avatar = html_escape(avatar, quote=True)
        avatar_label = html_escape(ACCOUNT_AVATARS[avatar])
        profile_current = ' aria-current="page"' if view == "profile" else ""
        watchlist_current = ' aria-current="page"' if view == "watchlist" else ""
        count_label = f"{count} saved " + ("movie" if count == 1 else "movies")
        notice = f'<p class="mm-notice" role="status">{html_escape(message)}</p>' if message else ""
        title = "My Profile" if view == "profile" else "My Watchlist"
        if view == "profile":
            choices = []
            for value, label in ACCOUNT_AVATARS.items():
                checked = " checked" if value == avatar else ""
                choices.append(
                    f'<label class="mm-avatar-choice" title="{html_escape(label)}">'
                    f'<input type="radio" name="avatar" value="{html_escape(value)}" aria-label="{html_escape(label)}"{checked} required>'
                    f'<span aria-hidden="true">{html_escape(value)}</span></label>'
                )
            avatar_choices = "".join(choices)
            content = f"""
                <h1>My profile</h1>
                {notice}
                <section class="mm-profile-hero">
                    <div class="mm-avatar" aria-hidden="true">{safe_avatar}</div>
                    <div class="mm-identity"><h2>{safe_name}</h2><p>@{safe_username}</p></div>
                    <button type="button" class="mm-primary" id="profileEditToggle" aria-expanded="false" aria-controls="profileEditForm" hidden>Edit profile</button>
                </section>
                <section class="mm-panel">
                    <h2>Profile details</h2>
                    <div class="mm-info-grid" id="profileReadOnly">
                        <div><span class="mm-label">Profile name</span><strong>{safe_name}</strong></div>
                        <div><span class="mm-label">Username</span><strong>{safe_username}</strong></div>
                        <div><span class="mm-label">Profile avatar</span><strong>{safe_avatar} {avatar_label}</strong></div>
                    </div>
                    <form class="mm-form" id="profileEditForm" method="POST" action="/account/update-profile">
                        <label for="profile_name">Profile name</label>
                        <input id="profile_name" type="text" name="profile_name" value="{safe_name}" maxlength="40" required>
                        <fieldset><legend>Choose your avatar</legend><div class="mm-avatar-options">{avatar_choices}</div></fieldset>
                        <div class="mm-edit-actions">
                            <button type="submit" class="mm-primary">Save profile</button>
                            <button type="button" class="mm-secondary" id="profileCancel" hidden>Cancel</button>
                        </div>
                    </form>
                </section>
                <section class="mm-panel mm-saved-summary">
                    <div class="mm-bookmark" aria-hidden="true">▤</div>
                    <div><h2>My watchlist</h2><p>{count_label}</p></div>
                    <a href="/watchlist" class="mm-secondary">View watchlist →</a>
                </section>
                <details class="mm-panel mm-password">
                    <summary>Change password</summary>
                    <form class="mm-form" method="POST" action="/account/change-password">
                        <label for="current_password">Current password</label>
                        <input id="current_password" type="password" name="current_password" autocomplete="current-password" required>
                        <label for="new_password">New password (at least 8 characters)</label>
                        <input id="new_password" type="password" name="new_password" autocomplete="new-password" minlength="8" required>
                        <label for="confirm_password">Confirm new password</label>
                        <input id="confirm_password" type="password" name="confirm_password" autocomplete="new-password" minlength="8" required>
                        <div class="mm-edit-actions"><button class="mm-primary" type="submit">Update password</button></div>
                    </form>
                </details>
            """
            script = """
                <script>
                (function () {
                    const edit = document.getElementById("profileEditToggle");
                    const form = document.getElementById("profileEditForm");
                    const readonly = document.getElementById("profileReadOnly");
                    const cancel = document.getElementById("profileCancel");
                    function setEditing(active) {
                        form.hidden = !active;
                        readonly.hidden = active;
                        edit.hidden = active;
                        edit.setAttribute("aria-expanded", String(active));
                        if (active) document.getElementById("profile_name").focus();
                    }
                    cancel.hidden = false;
                    setEditing(false);
                    edit.addEventListener("click", function () { setEditing(true); });
                    cancel.addEventListener("click", function () { form.reset(); setEditing(false); edit.focus(); });
                })();
                </script>"""
        else:
            cards = []
            for movie_title, movie_id, genre, poster in saved:
                safe_title = html_escape(movie_title, quote=True)
                available = movie_id is not None
                if available:
                    poster_url = html_escape(poster, quote=True) if poster and valid_poster(poster) else ""
                    img_source = f' src="{poster_url}"' if poster_url else ""
                    image = f'<img alt="{safe_title} poster" loading="lazy" decoding="async" referrerpolicy="no-referrer" data-title="{safe_title}"{img_source}>'
                    movie_link = f'<a class="mm-primary" href="/?movie={quote(movie_title, safe="")}">View movie →</a>'
                    movie_genre = html_escape(genre or "Movie")
                else:
                    image = ""
                    movie_link = ""
                    movie_genre = "Not in the current catalog"
                cards.append(f"""
                    <article class="mm-movie">
                        <div class="mm-thumb"><span>{safe_title}</span>{image}</div>
                        <div class="mm-movie-body">
                            <h2>{safe_title}</h2><p>{movie_genre}</p>
                            <div class="mm-movie-actions">
                                {movie_link}
                                <form method="POST" action="/watchlist/remove">
                                    <input type="hidden" name="movie_title" value="{safe_title}">
                                    <button class="mm-remove" type="submit" aria-label="Remove {safe_title} from watchlist">Remove</button>
                                </form>
                            </div>
                        </div>
                    </article>
                """)
            movies = "".join(cards)
            body = f'<div class="mm-movie-grid">{movies}</div>' if movies else """
                <div class="mm-empty">
                    <div class="mm-empty-badge" aria-hidden="true">▤</div>
                    <h2>Your watchlist is empty</h2>
                    <p>Add movies to your watchlist while browsing the catalog.</p>
                    <a class="mm-primary" href="/">Browse movies</a>
                </div>"""
            removed = watchlist_removals.pop(token, None)
            undo = ""
            if removed and removed[1] >= time.time() - 300:
                removed_title = html_escape(removed[0], quote=True)
                undo_button = f'<form method="POST" action="/watchlist/add"><input type="hidden" name="movie_title" value="{removed_title}"><button type="submit" class="mm-secondary">Undo</button></form>' if removed[2] else ""
                undo = f'<div class="mm-notice mm-undo" role="status"><span>{removed_title} removed from your watchlist.</span>{undo_button}</div>'
            content = f'<div class="mm-title-row"><h1>My watchlist</h1><span>{count_label}</span></div>{notice}{undo}{body}'
            # Reuse the same Wikipedia thumbnail fallback the homepage already uses.
            # A missing or unavailable thumbnail leaves the readable title placeholder.
            script = """
                <script>
                (function () {
                    function loadPoster(img) {
                        if (img.getAttribute("src")) return;
                        fetch("https://en.wikipedia.org/api/rest_v1/page/summary/" + encodeURIComponent(img.dataset.title))
                            .then(function (response) { return response.ok ? response.json() : null; })
                            .then(function (data) {
                                const url = data && data.thumbnail && data.thumbnail.source;
                                if (typeof url === "string" && url.startsWith("https://")) img.src = url;
                            }).catch(function () {});
                    }
                    const missing = [];
                    document.querySelectorAll(".mm-thumb img").forEach(function (img) {
                        img.addEventListener("error", function () { img.removeAttribute("src"); });
                        if (img.getAttribute("src")) {
                            if (img.complete && img.naturalWidth === 0) img.removeAttribute("src");
                        } else {
                            missing.push(img);
                        }
                    });
                    if ("IntersectionObserver" in window) {
                        // The poster container is visible even when its image has no source.
                        const posterObserver = new IntersectionObserver(function (entries) {
                            entries.forEach(function (entry) {
                                if (!entry.isIntersecting) return;
                                posterObserver.unobserve(entry.target);
                                const img = entry.target.querySelector("img");
                                if (img) loadPoster(img);
                            });
                        }, {rootMargin:"250px"});
                        missing.forEach(function (img) { posterObserver.observe(img.parentElement); });
                    } else {
                        missing.forEach(loadPoster);
                    }
                })();
                </script>"""
        page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/x-icon" href="/favicon.ico?v=mucyo1">
<title>""" + title + """ · MUCYO MOVIES</title>
<style>
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:#0b111b;color:#edf2fa;font:15px/1.5 Arial,sans-serif}
a{color:inherit;text-decoration:none}
button,input,summary{font:inherit}
button{cursor:pointer}
.mm-header{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:15px 5%;background:#111b2a;border-bottom:1px solid #29374a}
.mm-brand{display:inline-flex;gap:10px;align-items:center;font-weight:900;letter-spacing:-.5px;font-size:22px;white-space:nowrap}
.mm-logo{width:34px;height:34px;display:grid;place-items:center;border-radius:8px;background:#df3e49;color:#fff;font-size:24px;font-weight:900}
.mm-brand b{color:#f05258}
.mm-header-links{display:flex;align-items:center;gap:15px;flex-wrap:wrap}
.mm-header-links a{color:#b9cbe1;font-size:14px}
.mm-header-links a:hover{color:#fff}
.mm-header-account{display:inline-flex;align-items:center;gap:6px;max-width:230px;overflow-wrap:anywhere;font-size:13px;padding:8px 12px;border:1px solid #3b4b62;border-radius:8px}
.mm-shell{display:grid;grid-template-columns:230px minmax(0,1fr);min-height:calc(100vh - 65px);max-width:1580px;margin:auto}
.mm-nav{padding:32px 18px;background:#101a28;border-right:1px solid #243248;display:flex;flex-direction:column;gap:8px;align-items:stretch}
.mm-nav-title{font-size:12px;font-weight:700;color:#a4b7cf;padding:0 12px 10px}
.mm-nav-link{display:flex;gap:10px;align-items:center;padding:12px 13px;border-radius:8px;background:transparent;border:1px solid transparent;color:#b9c9dd;font-size:14px;font-weight:600;min-height:44px;text-align:left}
.mm-nav-link[aria-current=page]{background:#22344c;color:#fff;border-color:#3c5370}
.mm-nav-link:hover{background:#22344c}
.mm-nav-count{margin-left:auto;color:#c2d7ef;font-size:12px}
.mm-nav form{margin:0}
.mm-sign-out{background:transparent;color:#b9c9dd;border:1px solid transparent;width:100%;text-align:left;padding:12px 13px;border-radius:8px;font-size:14px;font-weight:600;min-height:44px}
.mm-sign-out:hover{background:#302638;color:#ffd6d8}
.mm-main{min-width:0;padding:32px clamp(20px,4.5vw,65px) 52px}
h1{font-size:clamp(27px,3vw,37px);line-height:1.15;letter-spacing:-.8px;margin:0 0 24px}
h2{font-size:19px;line-height:1.35;margin:0}
p{margin:0;color:#adbed3}
.mm-profile-hero{display:flex;flex-wrap:wrap;align-items:center;gap:20px;padding:clamp(20px,3.5vw,32px);border-radius:15px;border:1px solid #31455f;background:radial-gradient(ellipse at 10% 30%,#314b6a 0%,#19283c 58%,#152235 100%)}
.mm-avatar{width:86px;aspect-ratio:1;flex-shrink:0;border:2px solid #6986a9;border-radius:50%;display:grid;place-items:center;background:#243a57;font-size:44px;box-shadow:0 8px 18px #0a1423}
.mm-identity{flex:1 1 190px;min-width:0;overflow-wrap:anywhere}
.mm-identity h2{font-size:clamp(24px,3vw,32px);margin-bottom:5px;letter-spacing:-.5px}
.mm-primary,.mm-secondary{display:inline-flex;gap:8px;align-items:center;justify-content:center;border:1px solid transparent;border-radius:8px;font-weight:700;font-size:14px;padding:11px 17px;min-height:44px;line-height:1.3}
.mm-primary{background:#df3e49;color:#fff}
.mm-primary:hover{background:#f05258}
.mm-secondary{background:#22344c;border-color:#435571;color:#e7effa}
.mm-secondary:hover{background:#314965}
.mm-panel{margin-top:16px;padding:22px;border:1px solid #2b3a50;border-radius:12px;background:#141f2e}
.mm-info-grid{margin-top:20px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.mm-info-grid>div{display:flex;flex-direction:column;gap:6px;min-width:0;overflow-wrap:anywhere}
.mm-label{font-size:13px;color:#a4b6cd}
.mm-info-grid strong{font-size:15px;font-weight:600;color:#eef4fc}
.mm-saved-summary{display:flex;align-items:center;gap:15px;flex-wrap:wrap}
.mm-saved-summary>div:nth-child(2){flex:1 1 150px;min-width:0}
.mm-saved-summary p{margin-top:4px;font-size:14px}
.mm-bookmark{display:grid;place-items:center;width:47px;height:47px;flex-shrink:0;background:#3b293b;color:#ff8b91;border-radius:10px;font-size:23px}
.mm-form{display:grid;gap:9px;margin:18px 0 0;max-width:540px}
.mm-form label,.mm-form legend{font-size:14px;color:#c0cde0;font-weight:600}
.mm-form input[type=text],.mm-form input[type=password]{height:44px;width:100%;padding:11px 13px;border:1px solid #405773;border-radius:8px;background:#0d1624;color:#eef3fa;font-size:16px}
.mm-form fieldset{border:0;margin:6px 0 0;padding:0}
.mm-avatar-options{display:flex;flex-wrap:wrap;gap:9px;margin:10px 0}
.mm-avatar-choice{position:relative;display:inline-flex;cursor:pointer}
.mm-avatar-choice input{position:absolute;opacity:0;inset:0;cursor:pointer;margin:0}
.mm-avatar-choice span{display:grid;place-items:center;width:47px;height:47px;background:#203248;border:1px solid #40546a;border-radius:9px;font-size:26px}
.mm-avatar-choice input:checked+span{border:2px solid #f05258;background:#3b293b}
.mm-avatar-choice input:focus-visible+span{outline:2px solid #a1ceff;outline-offset:3px}
.mm-edit-actions{display:flex;flex-wrap:wrap;gap:9px;margin-top:9px}
.mm-password summary{cursor:pointer;font-size:17px;font-weight:700;color:#eaf1fb}
.mm-password[open] summary{margin-bottom:13px}
.mm-notice{background:#193a38;border:1px solid #32625a;color:#c3f3db;border-radius:9px;padding:13px 16px;margin:0 0 18px}
.mm-undo{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;overflow-wrap:anywhere}
.mm-undo form{margin:0}
.mm-title-row{display:flex;align-items:baseline;justify-content:space-between;gap:13px;flex-wrap:wrap;margin-bottom:21px}
.mm-title-row h1{margin:0}
.mm-title-row span{color:#a9bad0;font-size:14px}
.mm-movie-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:17px}
.mm-movie{min-width:0;background:#141e2d;border:1px solid #2a394c;border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.mm-movie:hover{border-color:#496482}
.mm-thumb{position:relative;aspect-ratio:2/3;display:grid;place-items:center;isolation:isolate;background:linear-gradient(145deg,#344963,#18283c 70%);overflow:hidden;padding:16px;text-align:center;color:#d9e5f3}
.mm-thumb img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.mm-thumb img:not([src]){display:none}
.mm-thumb span{font-size:18px;font-weight:700;line-height:1.25;overflow-wrap:anywhere}
.mm-movie-body{display:flex;flex-direction:column;gap:6px;padding:13px;flex:1}
.mm-movie-body h2{font-size:16px;line-height:1.3;overflow-wrap:anywhere}
.mm-movie-body p{font-size:13px;text-transform:capitalize}
.mm-movie-actions{display:flex;flex-direction:column;gap:8px;margin-top:auto;padding-top:8px}
.mm-movie-actions .mm-primary{width:100%;font-size:13px;padding:10px}
.mm-movie-actions form{margin:0}
.mm-remove{width:100%;background:#1e2b3e;border:1px solid #34475f;color:#c5d5e8;border-radius:8px;font-size:13px;font-weight:600;padding:9px;min-height:42px}
.mm-remove:hover{color:#ffb5b9;border-color:#a65b68;background:#3b2434}
.mm-empty{padding:48px 20px;border-radius:12px;background:#141e2d;border:1px dashed #3c506b;display:flex;align-items:center;flex-direction:column;gap:13px;text-align:center}
.mm-empty h2{font-size:21px}
.mm-empty-badge{width:55px;height:55px;display:grid;place-items:center;border-radius:12px;background:#233650;color:#b6d1f1;font-size:28px}
:focus-visible{outline:2px solid #a1ceff;outline-offset:3px}
@media(max-width:810px){.mm-shell{grid-template-columns:1fr}.mm-nav{padding:12px 5%;flex-direction:row;flex-wrap:wrap;border-right:0;border-bottom:1px solid #2a394c}.mm-nav-title{display:none}.mm-nav-link{flex:1 1 130px}.mm-nav form{flex:0 0 auto}.mm-main{padding:25px 5% 45px}.mm-header{padding:13px 5%;flex-wrap:wrap}.mm-header-account{max-width:180px}}
@media(max-width:480px){.mm-brand{font-size:18px}.mm-header-links{gap:10px}.mm-profile-hero{padding:17px;gap:13px}.mm-avatar{width:62px;font-size:31px}.mm-panel{padding:17px}.mm-info-grid{gap:17px}.mm-movie-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}.mm-movie-body{padding:10px}.mm-nav-link{padding:10px;font-size:13px}.mm-nav form{width:100%}.mm-sign-out{width:auto;min-height:36px;padding:8px 12px}}
</style>
</head><body>
""" + f"""
<header class="mm-header">
    <a class="mm-brand" href="/"><span class="mm-logo" aria-hidden="true">M</span><span>MUCYO <b>MOVIES</b></span></a>
    <div class="mm-header-links"><a href="/">Browse movies</a><span class="mm-header-account">{safe_avatar} {safe_name}</span></div>
</header>
<div class="mm-shell">
    <nav class="mm-nav" aria-label="My account">
        <span class="mm-nav-title">My account</span>
        <a class="mm-nav-link" href="/profiles"{profile_current}>My profile</a>
        <a class="mm-nav-link" href="/watchlist"{watchlist_current}>My watchlist <span class="mm-nav-count">{count}</span></a>
        <form method="POST" action="/logout"><button class="mm-sign-out" type="submit">Sign out</button></form>
    </nav>
    <main class="mm-main">{content}</main>
</div>
{script}
</body></html>"""
        encoded = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def logout_page(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            if "session" in cookie:
                sessions.pop(cookie["session"].value, None)
                watchlist_removals.pop(cookie["session"].value, None)
        except CookieError:
            pass
        self.send_response(303)
        self.send_header("Set-Cookie", "session=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict" + ("; Secure" if os.environ.get("RENDER") or os.environ.get("MUCYO_ADMIN_HTTPS") == "1" else ""))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Location", "/")
        self.end_headers()


    def trailer_launch_post(self):
        def reply(status):
            self.send_response(status)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
        if self.headers.get("Sec-Fetch-Site", "") not in ("", "same-origin", "none"):
            reply(403)
            return
        if self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            reply(415)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 128:
                raise ValueError("Invalid size")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict) or set(payload) != {"movie_id"}:
                raise ValueError("Invalid payload")
            movie_id = payload["movie_id"]
            if type(movie_id) is not int or not 0 < movie_id <= 9223372036854775807:
                raise ValueError("Invalid ID")
        except (ValueError, UnicodeError, RecursionError):
            reply(400)
            return
        try:
            reply(record_trailer_launch(movie_id))
        except Exception:
            # Counting is optional. No connection URLs or raw DB errors are returned.
            reply(503)

    def do_POST(self):
        if urlparse(self.path).path == "/api/trailer-launch":
            self.trailer_launch_post()
            return
        if urlparse(self.path).path.startswith("/admin"):
            self.admin_post()
            return
        from urllib.parse import parse_qs

        # Account and watchlist writes must come from the site's own forms.
        if self.path in ("/watchlist/add", "/watchlist/remove", "/account/update-profile", "/account/change-password", "/logout") and self.headers.get("Sec-Fetch-Site", "") not in ("", "same-origin", "none"):
            self.send_error(403, "Cross-site account request rejected.")
            return
        if self.path == "/logout":
            self.logout_page()
            return

        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode()
        form = parse_qs(data)
        if self.path == "/watchlist/add":
            cookie = self.headers.get("Cookie", "")
            token = ""

            for item in cookie.split(";"):
                if item.strip().startswith("session="):
                    token = item.strip().split("=", 1)[1]

            if token not in sessions:
                self.send_response(303)
                self.send_header("Location", "/profiles")
                self.end_headers()
                return

            username = sessions[token]
            movie_title = form.get("movie_title", [""])[0].strip()

            if not movie_title or len(movie_title) > 200:
                self.send_error(400, "Invalid movie title.")
                return

            connection = get_database()
            cursor = connection.cursor()

            item = cursor.execute("SELECT title FROM admin_catalog WHERE title = ?", (movie_title,)).fetchone()
            if not item:
                connection.close()
                self.send_error(404, "Movie not in the catalog.")
                return
            cursor.execute(
                "INSERT INTO watchlist (username, movie_title) VALUES (?, ?) ON CONFLICT (username, movie_title) DO NOTHING",
                (username, item[0])
            )

            connection.commit()
            connection.close()
            watchlist_removals.pop(token, None)

            self.send_response(303)
            self.send_header("Location", "/watchlist")
            self.end_headers()
            return

        if self.path == "/watchlist/remove":
            cookie = self.headers.get("Cookie", "")
            token = ""

            for item in cookie.split(";"):
                if item.strip().startswith("session="):
                    token = item.strip().split("=", 1)[1]

            if token not in sessions:
                self.send_error(401, "Please log in first.")
                return

            username = sessions[token]
            movie_title = form.get("movie_title", [""])[0].strip()

            connection = get_database()
            cursor = connection.cursor()

            removed = cursor.execute("SELECT movie_title FROM watchlist WHERE username = ? AND movie_title = ?", (username, movie_title)).fetchone()
            still_available = bool(cursor.execute("SELECT 1 FROM admin_catalog WHERE title = ?", (movie_title,)).fetchone())
            cursor.execute(
                "DELETE FROM watchlist WHERE username = ? AND movie_title = ?",
                (username, movie_title)
            )
            connection.commit()
            connection.close()
            if removed:
                now = time.time()
                for old_token, entry in list(watchlist_removals.items()):
                    if entry[1] < now - 300:
                        watchlist_removals.pop(old_token, None)
                watchlist_removals[token] = (movie_title, now, still_available)

            self.send_response(303)
            self.send_header("Location", "/watchlist")
            self.end_headers()
            return
        if self.path == "/register":
            profile_name = form.get("profile_name", [""])[0].strip()
            avatar = form.get("avatar", ["🎬"])[0]
            username = form.get("new_username", [""])[0].strip()
            password = form.get("new_password", [""])[0]

            if not profile_name or not username or len(password) < 8 or avatar not in ACCOUNT_AVATARS:
                self.send_error(400, "Complete all fields. Password must be at least 8 characters.")
                return

            salt = secrets.token_hex(16)
            password_hash = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), salt.encode(), 200000
            ).hex()

            connection = get_database()
            cursor = connection.cursor()

            avatar = form.get("avatar", ["🎬"])[0]

            try:
                cursor.execute(
                    "INSERT INTO users (profile_name, username, password_hash, salt, avatar) VALUES (?, ?, ?, ?, ?)",
                    (profile_name, username, password_hash, salt, avatar)
                )
                connection.commit()
            except INTEGRITY_ERRORS:
                connection.close()
                self.send_error(409, "Username already exists.")
                return
            connection.close()
            self.send_response(303)
            self.send_header("Location", "/profiles")
            self.end_headers()
            return

        if self.path == "/login":
            username = form.get("username", [""])[0].strip()
            password = form.get("password", [""])[0]

            connection = get_database()
            cursor = connection.cursor()
            cursor.execute(
                "SELECT profile_name, password_hash, salt FROM users WHERE username = ?",
                (username,)
            )
            user = cursor.fetchone()
            connection.close()

            if user:
                expected_hash = hashlib.pbkdf2_hmac(
                    "sha256", password.encode(), user[2].encode(), 200000
                ).hex()

                if secrets.compare_digest(expected_hash, user[1]):
                    token = secrets.token_urlsafe(32)
                    sessions[token] = username

                    self.send_response(303)
                    self.send_header(
                        "Set-Cookie",
                        f"session={token}; HttpOnly; SameSite=Strict; Path=/" + ("; Secure" if os.environ.get("RENDER") or os.environ.get("MUCYO_ADMIN_HTTPS") == "1" else "")
                    )
                    self.send_header("Location", "/")
                    self.end_headers()
                    return

            self.send_error(401, "Wrong username or password.")
            return

        # Account settings require an active login session.
        cookie = self.headers.get("Cookie", "")
        token = ""
        for item in cookie.split(";"):
            if item.strip().startswith("session="):
                token = item.strip().split("=", 1)[1]

        username = sessions.get(token)
        if self.path in ("/account/update-profile", "/account/change-password"):
            if not username:
                self.send_error(401, "Please log in first.")
                return

            connection = get_database()
            cursor = connection.cursor()

            if self.path == "/account/update-profile":
                profile_name = form.get("profile_name", [""])[0].strip()
                avatar = form.get("avatar", ["🎬"])[0]
                allowed_avatars = ACCOUNT_AVATARS

                if not profile_name or len(profile_name) > 40 or avatar not in allowed_avatars:
                    connection.close()
                    self.send_error(400, "Enter a profile name and choose a valid avatar.")
                    return

                cursor.execute(
                    "UPDATE users SET profile_name = ?, avatar = ? WHERE username = ?",
                    (profile_name, avatar, username)
                )
                connection.commit()
                connection.close()
                self.send_response(303)
                self.send_header("Location", "/profiles?updated=profile")
                self.end_headers()
                return

            if self.path == "/account/change-password":
                current_password = form.get("current_password", [""])[0]
                new_password = form.get("new_password", [""])[0]
                confirm_password = form.get("confirm_password", [""])[0]

                cursor.execute(
                    "SELECT password_hash, salt FROM users WHERE username = ?",
                    (username,)
                )
                credentials = cursor.fetchone()

                if not credentials:
                    connection.close()
                    self.send_error(404, "Account not found.")
                    return

                current_hash = hashlib.pbkdf2_hmac(
                    "sha256", current_password.encode(),
                    credentials[1].encode(), 200000
                ).hex()

                if not secrets.compare_digest(current_hash, credentials[0]):
                    connection.close()
                    self.send_error(403, "Current password is incorrect.")
                    return

                if len(new_password) < 8 or new_password != confirm_password:
                    connection.close()
                    self.send_error(400, "New passwords must match and contain at least 8 characters.")
                    return

                new_salt = secrets.token_hex(16)
                new_hash = hashlib.pbkdf2_hmac(
                    "sha256", new_password.encode(), new_salt.encode(), 200000
                ).hex()
                cursor.execute(
                    "UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
                    (new_hash, new_salt, username)
                )
                connection.commit()
                connection.close()
                self.send_response(303)
                self.send_header("Location", "/profiles?updated=password")
                self.end_headers()
                return

        self.send_error(404, "Page not found.")

    def send_favicon(self, head_only=False):
        self.send_response(200)
        self.send_header("Content-Type", "image/x-icon")
        self.send_header("Content-Length", str(len(FAVICON_ICO)))
        self.send_header("Cache-Control", "public, max-age=86400")
        self.end_headers()
        if not head_only:
            self.wfile.write(FAVICON_ICO)

    def do_HEAD(self):
        if urlparse(self.path).path == "/favicon.ico":
            self.send_favicon(head_only=True)
            return
        self.send_error(501, "Unsupported method ('HEAD')")

    def do_GET(self):
        if urlparse(self.path).path == "/favicon.ico":
            self.send_favicon()
            return
        if urlparse(self.path).path.startswith("/admin"):
            self.admin_get()
            return
        cookie = self.headers.get("Cookie", "")
        token = ""

        for item in cookie.split(";"):
            if item.strip().startswith("session="):
                token = item.strip().split("=", 1)[1]
        if urlparse(self.path).path == "/watchlist":
            if token not in sessions:
                self.login_page()
            else:
                self.account_page(token, view="watchlist")
            return
        if self.path == "/logout":
            self.logout_page()
            return

        if self.path.startswith("/profiles"):
            if token not in sessions:
                self.login_page()
            else:
                from urllib.parse import parse_qs
                query = parse_qs(urlparse(self.path).query)
                message = ""
                if query.get("updated") == ["profile"]:
                    message = "Your profile details have been updated."
                elif query.get("updated") == ["password"]:
                    message = "Your password has been changed."
                self.account_page(token, message)
            return            
        if self.path.startswith("/posters/"):
            filename = os.path.basename(self.path)
            filepath = os.path.join(
                os.path.dirname(__file__), "posters", filename
            )

            if not os.path.isfile(filepath):
                self.send_error(404, "Poster not found")
                return

            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.end_headers()

            with open(filepath, "rb") as poster:
                self.wfile.write(poster.read())

            return

        if self.path.startswith("/videos/"):
            requested_path = urlparse(self.path).path
            # Match an explicitly authorized catalog video, not arbitrary files.
            if not any(movie["video"] == requested_path and video_is_available(movie) for movie in get_catalog()):
                self.send_error(404, "Video not available")
                return
            filename = os.path.basename(requested_path)
            filepath = os.path.join(
                os.path.dirname(__file__), "videos", filename
            )
            print("VIDEO PATH:", filepath)
            if not os.path.isfile(filepath):
                self.send_error(404, "Video not found")
                return

            file_size = os.path.getsize(filepath)
            range_header = self.headers.get("Range")

            if range_header:
                start, end = range_header.replace("bytes=", "").split("-")
                start = int(start)
                end = int(end) if end else file_size - 1
                end = min(end, file_size - 1)

                self.send_response(206)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Accept-Ranges", "bytes")
                self.send_header(
                    "Content-Range",
                    f"bytes {start}-{end}/{file_size}"
                )
                self.send_header("Content-Length", str(end - start + 1))
                self.end_headers()

                with open(filepath, "rb") as video:
                    video.seek(start)
                    self.wfile.write(video.read(end - start + 1))
            else:
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(file_size))
                self.end_headers()

                with open(filepath, "rb") as video:
                    self.wfile.write(video.read())

            return

        
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(homepage_html().encode("utf-8"))

if __name__ == "__main__":
    try:
        create_database()
        initialize_catalog(seed=not MIGRATION_MODE)
        if MIGRATION_MODE:
            include_accounts = "--include-accounts" in sys.argv[1:]
            counts = migrate_local_to_cloud(SQLITE_PATH, include_accounts)
            print(f"Migration successful: {counts[0]} movies, {counts[1]} profiles, {counts[2]} watchlist entries.")
            print("Your local SQLite database was not changed.")
            raise SystemExit(0)
    except (ValueError, sqlite3.Error) as exc:
        # Migration's own ValueErrors contain no credentials; suppress detailed
        # DB exceptions because the connection configuration is private.
        print(str(exc) if isinstance(exc, ValueError) else "SQLite database operation failed.", file=sys.stderr)
        raise SystemExit(1)
    except Exception as exc:
        if USE_POSTGRES and isinstance(exc, psycopg.Error):
            print("PostgreSQL operation failed. Check your connection URL, encrypted connection, database permissions and database status. No SQLite fallback was used. (" + type(exc).__name__ + ")", file=sys.stderr)
            raise SystemExit(1)
        raise

    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), Website)
    print("Database:", "PostgreSQL" if USE_POSTGRES else "SQLite (local)")
    print("MUCYO MOVIES is running!")
    server.serve_forever()
