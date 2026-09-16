"""Model rekordu naboru dotacyjnego i pomocnicze funkcje normalizacji."""

from __future__ import annotations

import datetime as _dt
import hashlib
import re
from dataclasses import asdict, dataclass, field
from typing import Optional

BENEFICIARY_TYPES = ("MŚP", "duże", "JST", "B+R", "NGO", "inne")

# Słowa-klucze do zgadywania typu beneficjenta z opisu naboru.
_BENEFICIARY_HINTS = {
    "MŚP": [
        "msp",
        "mśp",
        "małe i średnie",
        "mikroprzedsi",
        "przedsiębiorc",
        "przedsiębiorstw",
    ],
    "JST": ["jst", "jednostki samorz", "gmina", "powiat", "województw", "samorząd"],
    "B+R": ["b+r", "badawczo-rozwoj", "badawczo rozwoj", "prace b+r", "innowacj"],
    "NGO": ["ngo", "organizacj", "stowarzyszen", "fundacj", "pozarząd"],
    "duże": ["duże przedsiębiorstw", "dużych przedsiębiorstw"],
}

_DATE_RE = re.compile(
    r"(\d{4})[-.](\d{2})[-.](\d{2})|(\d{2})[.\-/](\d{2})[.\-/](\d{4})"
)


def parse_date(text: Optional[str]) -> Optional[_dt.date]:
    """Wyciąga pierwszą datę z tekstu w formacie YYYY-MM-DD lub DD.MM.YYYY."""
    if not text:
        return None
    m = _DATE_RE.search(text)
    if not m:
        return None
    if m.group(1):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        d, mo, y = int(m.group(4)), int(m.group(5)), int(m.group(6))
    try:
        return _dt.date(y, mo, d)
    except ValueError:
        return None


def parse_date_range(
    text: Optional[str],
) -> tuple[Optional[_dt.date], Optional[_dt.date]]:
    """Z 'od 2026-01-10 do 2026-03-31' zwraca (start, koniec)."""
    if not text:
        return None, None
    dates = []
    for m in _DATE_RE.finditer(text):
        if m.group(1):
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        else:
            d, mo, y = int(m.group(4)), int(m.group(5)), int(m.group(6))
        try:
            dates.append(_dt.date(y, mo, d))
        except ValueError:
            pass
    start = dates[0] if dates else None
    end = dates[1] if len(dates) > 1 else None
    return start, end


def guess_beneficiary(text: str) -> str:
    """Heurystycznie dobiera typ beneficjenta z tekstu (tytuł/opis)."""
    low = (text or "").lower()
    for btype, hints in _BENEFICIARY_HINTS.items():
        if any(h in low for h in hints):
            return btype
    return "inne"


@dataclass
class Nabor:
    """Pojedynczy rekord naboru dotacyjnego."""

    source: str
    program: str
    title: str
    region: str
    link: str
    beneficiary_type: str = "inne"
    budget: str = ""
    start_date: Optional[_dt.date] = None
    end_date: Optional[_dt.date] = None
    status_source: str = ""
    is_example: bool = False
    fetched_at: _dt.date = field(default_factory=_dt.date.today)

    def dedup_key(self) -> str:
        """Stabilny klucz deduplikacji: źródło + link (albo tytuł, gdy brak linku)."""
        base = f"{self.source}|{self.link or self.program + self.title}".strip().lower()
        return hashlib.sha1(base.encode("utf-8")).hexdigest()

    def days_left(self, today: Optional[_dt.date] = None) -> Optional[int]:
        """Ile dni do końca naboru (None gdy brak daty końca)."""
        if not self.end_date:
            return None
        today = today or _dt.date.today()
        return (self.end_date - today).days

    def compute_status(
        self,
        today: Optional[_dt.date] = None,
        soon_days: int = 14,
        is_new: bool = False,
    ) -> str:
        """Status prezentacyjny: nowy / kończy się za X dni / zakończony / otwarty."""
        today = today or _dt.date.today()
        dl = self.days_left(today)
        if dl is not None and dl < 0:
            return "zakończony"
        if dl is not None and dl <= soon_days:
            return f"kończy się za {dl} dni"
        if is_new:
            return "nowy"
        return "otwarty"

    def to_row(self) -> dict:
        d = asdict(self)
        d["start_date"] = self.start_date.isoformat() if self.start_date else ""
        d["end_date"] = self.end_date.isoformat() if self.end_date else ""
        d["fetched_at"] = self.fetched_at.isoformat()
        return d
