"""Obsługa ogłoszeń w PDF (część naborów publikowana jest jako PDF).

Używa pdfminer.six. Gdy biblioteki brak lub PDF jest nieczytelny, zwraca ("", False)
- caller może wtedy pominąć rekord z flagą lub oznaczyć do ręcznej weryfikacji.
"""

from __future__ import annotations

import io

from .models import parse_date_range
from .sources.base import get


def extract_text(source: str | bytes) -> tuple[str, bool]:
    """Zwraca (tekst, ok). source = URL, ścieżka pliku lub bajty PDF."""
    try:
        from pdfminer.high_level import extract_text as _pm
    except ImportError:
        return "", False

    try:
        if isinstance(source, bytes):
            data = source
        elif source.startswith("http"):
            data = get(source).content
        else:
            with open(source, "rb") as fh:
                data = fh.read()
        text = _pm(io.BytesIO(data))
        return text or "", bool(text and text.strip())
    except Exception:
        return "", False


def dates_from_pdf(source: str | bytes):
    """Skrót: wyciąga (start, koniec) z PDF, gdy da się przeczytać."""
    text, ok = extract_text(source)
    if not ok:
        return None, None
    return parse_date_range(text)
