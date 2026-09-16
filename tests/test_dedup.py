import datetime as dt

from radar.db import RadarDB
from radar.models import Nabor


def _n(link="l1", source="FE"):
    return Nabor(source=source, program="P", title="T", region="r", link=link)


def test_new_then_known(tmp_path):
    db = RadarDB(tmp_path / "t.sqlite")
    assert db.upsert(_n()) is True  # pierwszy raz -> nowy
    assert db.upsert(_n()) is False  # ten sam -> znany
    db.close()


def test_ingest_returns_only_fresh(tmp_path):
    db = RadarDB(tmp_path / "t.sqlite")
    batch1 = [_n("a"), _n("b")]
    assert len(db.ingest(batch1)) == 2
    batch2 = [_n("a"), _n("b"), _n("c")]  # tylko c nowe
    fresh = db.ingest(batch2)
    assert len(fresh) == 1
    assert fresh[0].link == "c"
    db.close()


def test_dedup_key_differs_by_source_and_link():
    assert _n("a", "FE").dedup_key() != _n("b", "FE").dedup_key()
    assert _n("a", "FE").dedup_key() != _n("a", "PARP").dedup_key()
    assert _n("a", "FE").dedup_key() == _n("a", "FE").dedup_key()


def test_all_open_filters_by_end_date(tmp_path):
    db = RadarDB(tmp_path / "t.sqlite")
    today = dt.date(2026, 9, 16)
    open_n = Nabor(
        source="FE",
        program="P",
        title="open",
        region="r",
        link="o",
        end_date=dt.date(2026, 12, 1),
    )
    closed_n = Nabor(
        source="FE",
        program="P",
        title="closed",
        region="r",
        link="c",
        end_date=dt.date(2026, 1, 1),
    )
    db.ingest([open_n, closed_n], today=today)
    rows = db.all_open(today=today)
    links = {r["link"] for r in rows}
    assert "o" in links and "c" not in links
    db.close()
