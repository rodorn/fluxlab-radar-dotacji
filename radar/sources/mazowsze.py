"""Regionalne źródło FE: Fundusze Europejskie dla Mazowsza 2021-2027.

Portal funduszeuedlamazowsza.eu renderuje listę naborów po stronie serwera
(bloki .recruitment-wrapper), więc parsujemy na żywo requests+bs4.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from ..models import Nabor, guess_beneficiary, parse_date
from .base import get

NAME = "FE Mazowsze"
REGION = "mazowieckie"
PROGRAM = "FEM 2021-2027"
LIST_URL = "https://funduszeuedlamazowsza.eu/nabory/"


def parse(html: str) -> list[Nabor]:
    soup = BeautifulSoup(html, "html.parser")
    out: list[Nabor] = []
    for block in soup.find_all(class_="recruitment-wrapper"):
        h3 = block.find("h3")
        a = block.find("a", href=True)
        if not h3 or not a:
            continue
        title = h3.get_text(" ", strip=True)
        link = a["href"]
        dates = [
            d.get_text(" ", strip=True)
            for d in block.select(".recruitment-wrapper__dateBar_date")
        ]
        start = parse_date(dates[0]) if len(dates) > 0 else None
        end = parse_date(dates[1]) if len(dates) > 1 else None
        budget_el = block.select_one(".recruitment-wrapper__financeBar__info__text-big")
        budget = budget_el.get_text(" ", strip=True).rstrip(".") if budget_el else ""
        left = block.select_one(".recruitment-wrapper__main__left")
        status_txt = ""
        if left:
            status_txt = left.get_text(" ", strip=True).split("  ")[0][:40]
        out.append(
            Nabor(
                source=NAME,
                program=PROGRAM,
                title=title,
                region=REGION,
                link=link,
                beneficiary_type=guess_beneficiary(title),
                budget=budget,
                start_date=start,
                end_date=end,
                status_source=status_txt or "Trwa nabór",
                is_example=False,
            )
        )
    return out


def fetch() -> list[Nabor]:
    """Pobiera nabory na żywo. Rzuca wyjątek przy błędzie sieci (caller łapie)."""
    resp = get(LIST_URL)
    resp.raise_for_status()
    return parse(resp.text)
