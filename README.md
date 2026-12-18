# Radar naborów dotacyjnych

Push-feed nowych naborów UE/krajowych dla firm doradztwa dotacyjnego. Zamiast kolejnej
darmowej wyszukiwarki dla firm szukających dotacji, to **kuratorowany monitoring pod
specjalizację doradcy** (region + typ beneficjenta + tematyka) z **trackingiem deadline'ów**.

Ból, który rozwiązuje: przeoczony nabór = utracony klient. Kancelarie i firmy doradztwa
dotacyjnego żyją z success-fee (3-10% dotacji rzędu 100 tys.-2 mln zł), a nabory są
rozproszone po kilkunastu portalach FE/krajowych/regionalnych, część tylko w PDF.

Projekt FluxLab ([fluxlab.pl/nabory-dotacji-oze](https://fluxlab.pl/nabory-dotacji-oze)).

## Co robi

- Scrapuje publiczne źródła naborów i sprowadza je do jednego rekordu:
  program/działanie, typ beneficjenta (MŚP / duże / JST / B+R / NGO), region, budżet,
  data startu i **KOŃCA** naboru, link, status (nowy / kończy się za X dni / zakończony).
- Filtruje pod specjalizację klienta (region + typ beneficjenta + słowa-klucze tematyki).
- Generuje jednostronicowy digest: **Markdown + CSV**, opcjonalnie wysyłka **e-mailem**.
- Deduplikuje między cyklami (SQLite) i wykrywa, które nabory są **nowe** w danym cyklu.

## Źródła

| Źródło                       | Zakres                                 | Status                                    |
| ---------------------------- | -------------------------------------- | ----------------------------------------- |
| `funduszeuedlamazowsza.eu`   | FE dla Mazowsza 2021-2027 (regionalny) | **live** (listing serwerowy)              |
| `funduszeeuropejskie.gov.pl` | nabory krajowe (FENG/FEnIKS…)          | listing SPA/JS - **fallback PRZYKLAD**    |
| `parp.gov.pl`                | granty PARP                            | ochrona Incapsula - **fallback PRZYKLAD** |

Rekordy z fallbacku są **jawnie oznaczone `[PRZYKLAD]`** w źródle i kolumnie `is_example`.
Fallback nie udaje danych na żywo; służy jako format-placeholder do czasu dołożenia obejścia
(np. headless browser / oficjalne API) dla portali blokujących prosty scraping. Ogłoszenia
w PDF obsługuje `radar/pdf.py` (pdfminer.six); gdy PDF jest nieczytelny, rekord da się pominąć.

## Instalacja

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Użycie

```bash
# pełny radar (wszystkie źródła, wszystkie nabory) -> out/sample_radar.md + .csv
.venv/bin/python -m radar.cli --spec wszystkie --out out/sample_radar

# specjalizacja regionalna (Mazowsze, MŚP/B+R)
.venv/bin/python -m radar.cli --spec mazowsze-msp --out out/radar_mazowsze

# innowacje/B+R, próg "kończy się za" ustawiony na 30 dni
.venv/bin/python -m radar.cli --spec msp-innowacje --soon-days 30

# wysyłka digestu mailem (konfiguracja SMTP z ENV, patrz niżej)
.venv/bin/python -m radar.cli --spec mazowsze-msp --email doradca@example.com
```

Presety specjalizacji: `radar/specs.py` (`wszystkie`, `mazowsze-msp`, `msp-innowacje`,
`energia-oze`). Nowe specjalizacje = jeden wpis `SpecFilter(regions=…, beneficiary_types=…, keywords=…)`.

Dobowe uruchomienie: cron/systemd timer na VPS (ten sam wzorzec co inne scrapery FluxLab),
baza `radar.sqlite` niesie pamięć między cyklami, więc digest pokazuje realnie _nowe_ pozycje.

## Sekrety

Żadnych sekretów w kodzie. Wysyłka maila czyta wyłącznie ze zmiennych środowiskowych:

```bash
export SMTP_HOST=smtp.example.com
export SMTP_USER=login
export SMTP_PASS=haslo_lub_token
export SMTP_PORT=587          # opcjonalnie
export SMTP_FROM=radar@twojafirma.pl   # opcjonalnie
```

## Testy

```bash
.venv/bin/python -m pytest -q
```

Pokrycie: filtr specjalizacji, tracking deadline (dni do końca + status), deduplikacja SQLite.

## Cennik (propozycja)

| Pakiet                                           | Cena               |
| ------------------------------------------------ | ------------------ |
| Abonament, 1 specjalizacja (region+typ+tematyka) | **199-499 zł/mc**  |
| Multi-region / multi-specjalizacja               | **700-1500 zł/mc** |
| Jednorazowy raport ("Radar na 30 dni" pod niszę) | **300-600 zł**     |

Koszt krańcowy obsługi kolejnego klienta ~0. Cel: 5-8 klientów = 1,5-6 tys. zł/mc.

## Ograniczenia

- Dane pochodzą z publicznych portali; wiążące są zawsze oryginalne ogłoszenia (link w rekordzie).
- Część źródeł wymaga dołożenia obejścia (SPA/Incapsula) lub parsera PDF pod konkretny portal.
- To narzędzie monitoringu, nie porada dotacyjna.
