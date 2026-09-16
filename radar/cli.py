"""CLI Radaru naborów dotacyjnych.

Przykłady:
    python -m radar.cli --spec msp-innowacje --out out/radar
    python -m radar.cli --spec mazowsze-msp --email doradca@example.com
"""

from __future__ import annotations

import argparse
import datetime as _dt
from pathlib import Path

from . import digest
from .db import RadarDB
from .sources import collect_all
from .specs import PRESETS


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Radar naborów dotacyjnych - FluxLab")
    p.add_argument(
        "--spec",
        default="wszystkie",
        choices=list(PRESETS),
        help="specjalizacja (preset filtra)",
    )
    p.add_argument("--db", default="radar.sqlite", help="ścieżka bazy dedup SQLite")
    p.add_argument(
        "--out", default="out/radar", help="prefiks plików wyjściowych (.md/.csv)"
    )
    p.add_argument(
        "--soon-days", type=int, default=14, help="próg 'kończy się za X dni'"
    )
    p.add_argument("--email", help="adres e-mail do wysyłki digestu (SMTP z ENV)")
    p.add_argument(
        "--no-write", action="store_true", help="nie zapisuj plików (tylko stdout)"
    )
    return p


def run(args: argparse.Namespace) -> int:
    today = _dt.date.today()
    spec = PRESETS[args.spec]

    nabory, src_status = collect_all()
    print("Źródła:")
    for k, v in src_status.items():
        print(f"  - {k}: {v}")

    # Dedup + wykrycie nowych.
    with RadarDB(args.db) as db:
        fresh = db.ingest(nabory, today=today)
    new_keys = {n.dedup_key() for n in fresh}

    filtered = spec.apply(nabory)
    print(
        f"\nSpecjalizacja '{spec.name}': {len(filtered)}/{len(nabory)} naborów po filtrze, "
        f"{len(new_keys)} nowych w tym cyklu."
    )

    md = digest.to_markdown(
        filtered, new_keys, today=today, soon_days=args.soon_days, spec_name=spec.name
    )
    csv_text = digest.to_csv(filtered, new_keys, today=today, soon_days=args.soon_days)

    if not args.no_write:
        base = Path(args.out)
        base.parent.mkdir(parents=True, exist_ok=True)
        base.with_suffix(".md").write_text(md, encoding="utf-8")
        base.with_suffix(".csv").write_text(csv_text, encoding="utf-8")
        print(f"Zapisano: {base.with_suffix('.md')} , {base.with_suffix('.csv')}")

    if args.email:
        subject = f"Radar dotacji ({spec.name}) - {today.isoformat()}"
        digest.send_email(md, csv_text, subject, args.email)
        print(f"Wysłano digest na {args.email}")

    return 0


def main() -> int:
    return run(build_parser().parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
