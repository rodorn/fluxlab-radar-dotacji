"""Wczytywanie zapisów PRZYKLAD z JSON (fallback gdy źródło blokuje scraping)."""

from __future__ import annotations

import json
from pathlib import Path

from ..models import Nabor, parse_date

FIXTURES = Path(__file__).resolve().parent.parent.parent / "fixtures"


def load(filename: str, source: str) -> list[Nabor]:
    data = json.loads((FIXTURES / filename).read_text(encoding="utf-8"))
    out = []
    for r in data:
        out.append(
            Nabor(
                source=f"{source} [PRZYKLAD]",
                program=r.get("program", ""),
                title=r.get("title", ""),
                region=r.get("region", ""),
                link=r.get("link", ""),
                beneficiary_type=r.get("beneficiary_type", "inne"),
                budget=r.get("budget", ""),
                start_date=parse_date(r.get("start_date")),
                end_date=parse_date(r.get("end_date")),
                status_source=r.get("status_source", ""),
                is_example=True,
            )
        )
    return out
