from pathlib import Path
import sqlite3
from contextlib import contextmanager

SCHEMA = '''
CREATE TABLE IF NOT EXISTS series (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, genre TEXT NOT NULL DEFAULT 'Dramă', synopsis TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS seasons (
 id INTEGER PRIMARY KEY, series_id INTEGER NOT NULL REFERENCES series(id), number INTEGER NOT NULL CHECK(number>0), title TEXT NOT NULL DEFAULT '', UNIQUE(series_id,number)
);
CREATE TABLE IF NOT EXISTS episodes (
 id INTEGER PRIMARY KEY, season_id INTEGER NOT NULL REFERENCES seasons(id), number INTEGER NOT NULL CHECK(number>0), title TEXT NOT NULL, script TEXT NOT NULL DEFAULT '', storyboard TEXT NOT NULL DEFAULT '', duration_seconds INTEGER NOT NULL DEFAULT 60 CHECK(duration_seconds>0), premium INTEGER NOT NULL DEFAULT 0 CHECK(premium IN(0,1)), status TEXT NOT NULL DEFAULT 'draft', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(season_id,number)
);
CREATE TABLE IF NOT EXISTS characters (
 id INTEGER PRIMARY KEY, series_id INTEGER NOT NULL REFERENCES series(id), name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', voice_notes TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS media (
 id INTEGER PRIMARY KEY, series_id INTEGER REFERENCES series(id), episode_id INTEGER REFERENCES episodes(id), character_id INTEGER REFERENCES characters(id), role TEXT NOT NULL DEFAULT 'asset', name TEXT NOT NULL, stored_name TEXT NOT NULL UNIQUE, mime TEXT NOT NULL, size INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS costs (
 id INTEGER PRIMARY KEY, series_id INTEGER REFERENCES series(id), episode_id INTEGER REFERENCES episodes(id), category TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>=0), notes TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS jobs (
 id INTEGER PRIMARY KEY, episode_id INTEGER NOT NULL REFERENCES episodes(id), engine TEXT NOT NULL, prompt TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'draft', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
'''

class Database:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys=ON')
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def rows(self, sql, args=()):
        with self.connect() as c:
            return [dict(r) for r in c.execute(sql,args).fetchall()]

    def one(self, sql, args=()):
        rows = self.rows(sql,args)
        return rows[0] if rows else None

    def insert(self, table, values):
        cols = ','.join(values)
        placeholders = ','.join('?' for _ in values)
        with self.connect() as c:
            row_id = c.execute(f'INSERT INTO {table} ({cols}) VALUES ({placeholders})', tuple(values.values())).lastrowid
            return dict(c.execute(f'SELECT * FROM {table} WHERE id=?',(row_id,)).fetchone())

    def update(self, table, row_id, values):
        with self.connect() as c:
            if values:
                c.execute(f'UPDATE {table} SET '+','.join(f'{k}=?' for k in values)+' WHERE id=?',(*values.values(),row_id))
            row = c.execute(f'SELECT * FROM {table} WHERE id=?',(row_id,)).fetchone()
            return dict(row) if row else None
