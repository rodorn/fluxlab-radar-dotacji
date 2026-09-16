"""Wspólna baza dla źródeł naborów."""

from __future__ import annotations

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
TIMEOUT = 25


def get(url: str, **kw) -> requests.Response:
    headers = {"User-Agent": UA, "Accept-Language": "pl,en;q=0.8"}
    headers.update(kw.pop("headers", {}))
    return requests.get(url, headers=headers, timeout=TIMEOUT, **kw)
