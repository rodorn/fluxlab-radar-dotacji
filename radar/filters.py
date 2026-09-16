"""Filtr specjalizacji doradcy: region + typ beneficjenta + tematyka (słowa-klucze)."""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import Nabor


@dataclass
class SpecFilter:
    """Specjalizacja jednego klienta-doradcy.

    Pusta lista danego wymiaru = brak ograniczenia w tym wymiarze.
    Dopasowanie = (region) AND (typ beneficjenta) AND (przynajmniej 1 słowo-klucz).
    """

    name: str = "domyślna"
    regions: list[str] = field(default_factory=list)
    beneficiary_types: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)

    def _region_ok(self, n: Nabor) -> bool:
        if not self.regions:
            return True
        reg = (n.region or "").lower()
        return any(r.lower() in reg for r in self.regions)

    def _beneficiary_ok(self, n: Nabor) -> bool:
        if not self.beneficiary_types:
            return True
        return n.beneficiary_type in self.beneficiary_types

    def _keyword_ok(self, n: Nabor) -> bool:
        if not self.keywords:
            return True
        hay = f"{n.program} {n.title}".lower()
        return any(k.lower() in hay for k in self.keywords)

    def matches(self, n: Nabor) -> bool:
        return self._region_ok(n) and self._beneficiary_ok(n) and self._keyword_ok(n)

    def apply(self, nabory: list[Nabor]) -> list[Nabor]:
        return [n for n in nabory if self.matches(n)]
