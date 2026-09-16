"""Źródło krajowe: funduszeeuropejskie.gov.pl (wyszukiwarka naborów).

Listing na portalu ładowany jest dynamicznie (JS/AJAX), więc scraping requests+bs4
zwykle nie zwraca rekordów. Próbujemy na żywo; przy 0 wynikach lub blokadzie
przełączamy się na zapis PRZYKLAD (oznaczony w źródle).
"""

from __future__ import annotations

from ..models import Nabor
from . import _fixture
from .base import get

NAME = "FE krajowe"
LIST_URL = "https://www.funduszeeuropejskie.gov.pl/nabory/"


def fetch() -> tuple[list[Nabor], bool]:
    """Zwraca (nabory, live). live=False oznacza fallback na PRZYKLAD."""
    try:
        resp = get(LIST_URL)
        resp.raise_for_status()
        # Portal jest SPA - brak serwerowego listingu naborów do sparsowania.
        # (Miejsce na parser, gdyby portal udostępnił statyczny/API listing.)
        live = _parse_live(resp.text)
        if live:
            return live, True
    except Exception:
        pass
    return _fixture.load("funduszeeuropejskie_sample.json", NAME), False


def _parse_live(html: str) -> list[Nabor]:
    # Portal renderuje wyniki po stronie klienta - brak trwałych węzłów listingu.
    return []
