"""Źródło krajowe: PARP (parp.gov.pl, komponent grants).

Portal chroniony jest przez Incapsula (bot protection) - requests dostaje stronę
challenge zamiast listingu. Próbujemy na żywo; przy blokadzie fallback na PRZYKLAD.
"""

from __future__ import annotations

from ..models import Nabor
from . import _fixture
from .base import get

NAME = "PARP"
LIST_URL = "https://www.parp.gov.pl/component/grants/grants/grants"


def fetch() -> tuple[list[Nabor], bool]:
    """Zwraca (nabory, live). live=False oznacza fallback na PRZYKLAD."""
    try:
        resp = get(LIST_URL)
        # Incapsula zwraca 200 z JS-challenge albo blokuje - wykrywamy po treści.
        if resp.status_code == 200 and "_Incapsula_Resource" not in resp.text:
            live = _parse_live(resp.text)
            if live:
                return live, True
    except Exception:
        pass
    return _fixture.load("parp_sample.json", NAME), False


def _parse_live(html: str) -> list[Nabor]:
    # Bez obejścia Incapsuli portal nie oddaje listingu; placeholder na parser.
    return []
