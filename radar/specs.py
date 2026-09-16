"""Predefiniowane specjalizacje doradców (przykładowe presety filtrów)."""

from __future__ import annotations

from .filters import SpecFilter

PRESETS: dict[str, SpecFilter] = {
    "msp-innowacje": SpecFilter(
        name="MŚP - innowacje i B+R",
        beneficiary_types=["MŚP", "B+R"],
        keywords=["innowac", "badawczo", "b+r", "smart", "wdrożen", "rozwój"],
    ),
    "mazowsze-msp": SpecFilter(
        name="Mazowsze - MŚP",
        regions=["mazowieckie"],
        beneficiary_types=["MŚP", "B+R", "inne"],
    ),
    "energia-oze": SpecFilter(
        name="Efektywność energetyczna / OZE",
        keywords=["energ", "oze", "ekolog", "efektywność", "fotowolt", "emisyj"],
    ),
    "wszystkie": SpecFilter(name="wszystkie nabory"),
}
