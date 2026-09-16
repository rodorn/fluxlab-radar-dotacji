"""Generator digestu: Markdown + CSV, oraz wysyłka mailem (SMTP z ENV)."""

from __future__ import annotations

import csv
import datetime as _dt
import io
import os
import smtplib
from email.message import EmailMessage

from .models import Nabor

CSV_FIELDS = [
    "source",
    "program",
    "title",
    "beneficiary_type",
    "region",
    "budget",
    "start_date",
    "end_date",
    "status",
    "days_left",
    "link",
    "is_example",
]


def _enrich(
    nabory: list[Nabor], new_keys: set[str], today: _dt.date, soon_days: int
) -> list[dict]:
    rows = []
    for n in nabory:
        is_new = n.dedup_key() in new_keys
        rows.append(
            {
                "nabor": n,
                "status": n.compute_status(
                    today=today, soon_days=soon_days, is_new=is_new
                ),
                "days_left": n.days_left(today),
                "is_new": is_new,
            }
        )
    # Sort: kończące się najbliżej pierwsze, potem bez daty na końcu.
    rows.sort(
        key=lambda r: (
            r["days_left"] is None,
            r["days_left"] if r["days_left"] is not None else 9999,
        )
    )
    return rows


def to_csv(
    nabory: list[Nabor],
    new_keys: set[str] | None = None,
    today: _dt.date | None = None,
    soon_days: int = 14,
) -> str:
    today = today or _dt.date.today()
    new_keys = new_keys or set()
    rows = _enrich(nabory, new_keys, today, soon_days)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_FIELDS)
    w.writeheader()
    for r in rows:
        n = r["nabor"]
        w.writerow(
            {
                "source": n.source,
                "program": n.program,
                "title": n.title,
                "beneficiary_type": n.beneficiary_type,
                "region": n.region,
                "budget": n.budget,
                "start_date": n.start_date.isoformat() if n.start_date else "",
                "end_date": n.end_date.isoformat() if n.end_date else "",
                "status": r["status"],
                "days_left": r["days_left"] if r["days_left"] is not None else "",
                "link": n.link,
                "is_example": "TAK" if n.is_example else "",
            }
        )
    return buf.getvalue()


def to_markdown(
    nabory: list[Nabor],
    new_keys: set[str] | None = None,
    today: _dt.date | None = None,
    soon_days: int = 14,
    spec_name: str = "domyślna",
) -> str:
    today = today or _dt.date.today()
    new_keys = new_keys or set()
    rows = _enrich(nabory, new_keys, today, soon_days)
    n_new = sum(1 for r in rows if r["is_new"])
    n_soon = sum(
        1
        for r in rows
        if r["days_left"] is not None and 0 <= r["days_left"] <= soon_days
    )

    lines = [
        f"# Radar naborów dotacyjnych - {spec_name}",
        "",
        f"Data raportu: {today.isoformat()} | Naborów w zestawieniu: {len(rows)} | "
        f"Nowych: {n_new} | Kończy się w {soon_days} dni: {n_soon}",
        "",
        "| Status | Program / działanie | Beneficjent | Region | Budżet | Nabór | Koniec | Dni | Link |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        n = r["nabor"]
        flag = " (PRZYKLAD)" if n.is_example else ""
        okres = ""
        if n.start_date or n.end_date:
            okres = f"{n.start_date or '?'} - {n.end_date or '?'}"
        dni = r["days_left"] if r["days_left"] is not None else "-"
        title = (n.title[:70] + "...") if len(n.title) > 73 else n.title
        lines.append(
            f"| {r['status']} | {n.program}{flag} - {title} | {n.beneficiary_type} | "
            f"{n.region} | {n.budget or '-'} | {okres or '-'} | "
            f"{n.end_date or '-'} | {dni} | [link]({n.link}) |"
        )
    lines += [
        "",
        "---",
        "Radar dotacji - FluxLab (fluxlab.pl). Dane z publicznych portali FE/krajowych.",
        "Wpisy oznaczone (PRZYKLAD) pochodzą z zapisu demonstracyjnego (źródło blokuje scraping).",
    ]
    return "\n".join(lines) + "\n"


def send_email(markdown: str, csv_text: str, subject: str, to_addr: str) -> None:
    """Wysyła digest mailem. Konfiguracja WYŁĄCZNIE z ENV (żadnych sekretów w kodzie).

    Wymagane ENV: SMTP_HOST, SMTP_USER, SMTP_PASS. Opcjonalne: SMTP_PORT (587), SMTP_FROM.
    """
    host = os.environ["SMTP_HOST"]
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASS"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    sender = os.environ.get("SMTP_FROM", user)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_addr
    msg.set_content(markdown)
    msg.add_attachment(
        csv_text.encode("utf-8"),
        maintype="text",
        subtype="csv",
        filename="radar_dotacji.csv",
    )

    with smtplib.SMTP(host, port) as s:
        s.starttls()
        s.login(user, password)
        s.send_message(msg)
