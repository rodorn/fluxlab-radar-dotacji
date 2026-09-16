import datetime as dt

from radar.models import Nabor, parse_date, parse_date_range


def _n(end):
    return Nabor(source="X", program="P", title="T", region="r", link="l", end_date=end)


TODAY = dt.date(2026, 9, 16)


def test_days_left():
    assert _n(dt.date(2026, 9, 26)).days_left(TODAY) == 10
    assert _n(dt.date(2026, 9, 16)).days_left(TODAY) == 0
    assert _n(None).days_left(TODAY) is None


def test_status_soon():
    n = _n(dt.date(2026, 9, 25))  # 9 dni
    assert n.compute_status(today=TODAY, soon_days=14) == "kończy się za 9 dni"


def test_status_finished():
    n = _n(dt.date(2026, 9, 10))
    assert n.compute_status(today=TODAY) == "zakończony"


def test_status_new_when_far():
    n = _n(dt.date(2026, 12, 31))
    assert n.compute_status(today=TODAY, soon_days=14, is_new=True) == "nowy"
    assert n.compute_status(today=TODAY, soon_days=14, is_new=False) == "otwarty"


def test_soon_takes_priority_over_new():
    n = _n(dt.date(2026, 9, 20))  # 4 dni
    assert (
        n.compute_status(today=TODAY, soon_days=14, is_new=True)
        == "kończy się za 4 dni"
    )


def test_parse_date_formats():
    assert parse_date("2026-09-16") == dt.date(2026, 9, 16)
    assert parse_date("16.09.2026") == dt.date(2026, 9, 16)
    assert parse_date("brak daty") is None


def test_parse_date_range():
    s, e = parse_date_range("od 2026-01-10 do 2026-03-31")
    assert s == dt.date(2026, 1, 10)
    assert e == dt.date(2026, 3, 31)
