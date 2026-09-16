"""Deduplikacja i persystencja naborów w SQLite."""

from __future__ import annotations

import datetime as _dt
import sqlite3
from pathlib import Path
from typing import Iterable

from .models import Nabor

_SCHEMA = """
CREATE TABLE IF NOT EXISTS nabory (
    dedup_key       TEXT PRIMARY KEY,
    source          TEXT NOT NULL,
    program         TEXT,
    title           TEXT,
    region          TEXT,
    link            TEXT,
    beneficiary_type TEXT,
    budget          TEXT,
    start_date      TEXT,
    end_date        TEXT,
    status_source   TEXT,
    is_example      INTEGER DEFAULT 0,
    first_seen      TEXT NOT NULL,
    last_seen       TEXT NOT NULL
);
"""


class RadarDB:
    def __init__(self, path: str | Path = "radar.sqlite"):
        self.path = str(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "RadarDB":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def is_known(self, key: str) -> bool:
        cur = self.conn.execute("SELECT 1 FROM nabory WHERE dedup_key = ?", (key,))
        return cur.fetchone() is not None

    def upsert(self, nabor: Nabor, today: _dt.date | None = None) -> bool:
        """Zapisuje nabór. Zwraca True gdy to NOWY rekord (nie widziany wcześniej)."""
        today = (today or _dt.date.today()).isoformat()
        key = nabor.dedup_key()
        new = not self.is_known(key)
        if new:
            self.conn.execute(
                """INSERT INTO nabory (dedup_key, source, program, title, region, link,
                       beneficiary_type, budget, start_date, end_date, status_source,
                       is_example, first_seen, last_seen)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    key,
                    nabor.source,
                    nabor.program,
                    nabor.title,
                    nabor.region,
                    nabor.link,
                    nabor.beneficiary_type,
                    nabor.budget,
                    nabor.start_date.isoformat() if nabor.start_date else "",
                    nabor.end_date.isoformat() if nabor.end_date else "",
                    nabor.status_source,
                    int(nabor.is_example),
                    today,
                    today,
                ),
            )
        else:
            self.conn.execute(
                "UPDATE nabory SET last_seen = ? WHERE dedup_key = ?", (today, key)
            )
        self.conn.commit()
        return new

    def ingest(
        self, nabory: Iterable[Nabor], today: _dt.date | None = None
    ) -> list[Nabor]:
        """Zapisuje partię. Zwraca listę tylko NOWYCH naborów (do digestu 'nowy')."""
        fresh = []
        for n in nabory:
            if self.upsert(n, today=today):
                fresh.append(n)
        return fresh

    def all_open(self, today: _dt.date | None = None) -> list[sqlite3.Row]:
        """Wszystkie nabory, których koniec jest w przyszłości lub bez daty końca."""
        today = (today or _dt.date.today()).isoformat()
        cur = self.conn.execute(
            "SELECT * FROM nabory WHERE end_date = '' OR end_date >= ? ORDER BY end_date",
            (today,),
        )
        return cur.fetchall()
