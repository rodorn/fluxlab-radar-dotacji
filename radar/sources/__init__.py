"""Rejestr źródeł naborów."""

from __future__ import annotations

from ..models import Nabor
from . import funduszeeuropejskie, mazowsze, parp


def collect_all() -> tuple[list[Nabor], dict[str, str]]:
    """Zbiera nabory ze wszystkich źródeł.

    Zwraca (lista naborów, mapa źródło->'live'/'fallback (PRZYKLAD)').
    """
    nabory: list[Nabor] = []
    status: dict[str, str] = {}

    # Mazowsze - listing serwerowy, live.
    try:
        maz = mazowsze.fetch()
        nabory += maz
        status[mazowsze.NAME] = f"live ({len(maz)})"
    except Exception as e:
        maz = []
        status[mazowsze.NAME] = f"błąd: {e}"

    # FE krajowe - live-attempt + fallback.
    fe, fe_live = funduszeeuropejskie.fetch()
    nabory += fe
    status[funduszeeuropejskie.NAME] = (
        f"live ({len(fe)})" if fe_live else f"fallback PRZYKLAD ({len(fe)})"
    )

    # PARP - live-attempt + fallback (Incapsula).
    pp, pp_live = parp.fetch()
    nabory += pp
    status[parp.NAME] = (
        f"live ({len(pp)})" if pp_live else f"fallback PRZYKLAD ({len(pp)})"
    )

    return nabory, status
