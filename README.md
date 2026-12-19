# GridShift AI — Lastverschiebungs-Simulator (Proof of Concept)

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU- und Industrieumfeld auf Basis von Marktpreis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`). Das Repository simuliert, wie sich Stromkosten verändern, wenn flexible Lasten — zum Beispiel **80 kW über 2 Stunden** (Kühlung, Wärmepumpen, Speicher, Ladeinfrastruktur) — anhand realer SMARD-Großhandelspreise in günstigere Zeitfenster verschoben werden.

> **Status: Proof of Concept (PoC)** — Reproduzierbarer Technik- und Wertnachweis für Partner, Pilotkunden und Investoren. Kein Live-System, kein EMS/ERP-Produkt und keine Freigabe für den unbeaufsichtigten Anlagenbetrieb.

## Inhaltsverzeichnis

1. [Warum dieses Repo existiert](#warum-dieses-repo-existiert)
2. [Für wen es gedacht ist](#für-wen-es-gedacht-ist)
3. [Projektstruktur](#projektstruktur)
4. [Validierter Beispiel-Lauf (SMARD-CSV)](#validierter-beispiel-lauf-smard-csv)
5. [In 60 Sekunden selbst testen](#in-60-sekunden-selbst-testen)

## Warum dieses Repo existiert

Dieses Repository belegt den technischen Kern unserer These: Ob Lastverschiebung auf echten Großhandelspreisen reproduzierbar rechnet, fehlende Werte sauber abfängt und mit Tests abgesichert ist, bevor wir in Live-Anbindungen, Tarifmodelle und Hardware-Integration investieren.

* Reproduzierbarkeit: Nachvollziehbare CLI-Läufe und automatisierte Tests (`pytest`)
* Saubere Trennung: Import (`src/importers.py`), Simulation (`src/simulate.py`) und Tests (`tests/`)
* Datenfluss: `CSV / SMARD-Export` → `Importer` → `Load-Shift-Simulator` → `summary.json / timeseries.csv / Chart`

## Für wen es gedacht ist

* Investoren & Advisors: Prüfen technische Umsetzungsstärke, Datenqualität und den Weg vom CSV-Wedge zur Mehrtages- und Tarifoptimierung
* Unternehmer & Betriebsleiter: Bewerten den finanziellen Hebel vor Hardware- oder Vertragsänderungen (Ziel: 14-Tage-Shadow-Check mit anonymisiertem Lastgang)
* Engineering-Teams: Schlanke Ausgangsbasis für eigene Importer, Strategien und Reports

## Projektstruktur

* `data/` — Eingabedaten (z. B. `data/smard_sample.csv`; große Exporte via `.gitignore` ausgeschlossen)
* `src/` — Importer-, Simulations- und CLI-Logik (`src/importers.py`, `src/simulate.py`)
* `tests/` — Unit-Tests für Importer und Fehlerfälle (`pytest`)
* `output/` — Artefakte wie `example_chart.png`, `timeseries.csv` und `summary.json`
* `requirements.txt` — Python-Abhängigkeiten (u. a. `matplotlib`)

## Validierter Beispiel-Lauf (SMARD-CSV)

Referenzlauf auf echten SMARD-Großhandelspreisen (Semikolon, europäisches Dezimalformat, Forward-Fill bei `-`-Lücken). **Einordnung:** PoC-Referenzwert für das jeweilige Zeitfenster — kein Jahres-ROI oder Garantiewert.

| Kennzahl | Wert | Einordnung |
| :--- | :--- | :--- |
| Szenario | `80.0 kW / 2 h` | Flexible Last im Zeitfenster |
| Grundlast-Modell | `200.0 kW` Fallback | Aktiv ohne Kunden-Zählerprofil |
| Baseline-Kosten | `8.990,18 EUR` | Ausgangskosten im Lauf |
| Optimierte Kosten | `8.966,32 EUR` | Nach Verschiebung |
| Ersparnis | `23,86 EUR` (`0,27 %`) | Hängt stark von Spread & Horizont ab |

Zeitraum & Spread: 09.12.2026 00:00–20.12.2026 00:00 (240 gültige Stundenwerte, SMARD-Export mit `-`-Lücken am Ende) · Preis-Spread: 105,96–256,98 EUR/MWh (Ø 173,73 EUR/MWh)

![Beispiel-Lauf GridShift AI](output/example_chart.png)
## In 60 Sekunden selbst testen

```bash

cd gridshift-ai
python3 -m pip install -r requirements.txt
PYTHONPATH=. python3 -m pytest -v

PYTHONPATH=. python3 src/simulate.py \
  --input data/smard_sample.csv \
  --format auto \
  --delimiter ";" \
  --fallback-load-kw 200.0 \
  --allow-missing-price \
  --chart output/example_chart.png

```
  Kontakt & Pilotanfragen: epicycle.labs@gmail.com · LinkedIn: in Prüfung (Verifizierung läuft) 
## Demo & CLI-Nutzung

GridShift AI simuliert Lastverschiebungen (aktuell modelliert mit 80 kW / 2 h) gegen Marktpreisdaten aus der SMARD-API (inkl. Cache in `.cache/`) oder über einen lokalen CSV-Fallback.

### Ein-Befehl-Demo
- **CSV-Fallback (reproduzierbar / Offline):**
  `PYTHONPATH=. python3 src/simulate.py --input data/smard_sample.csv --fallback-load-kw 80.0`
- **Live-SMARD mit Cache:**
  `PYTHONPATH=. python3 src/simulate.py --input data/smard_sample.csv --smard-filter-id 4169 --fallback-load-kw 80.0`

### Wichtige Optionen & Verhalten
- `--smard-filter-id`: Aktiviert den SMARD-Abruf (z. B. `4169`).
- `--cache-ttl-seconds`: Steuert die Gültigkeit der Cache-Dateien in `.cache/`.
- `--fallback-load-kw`: Standardlast (`load_kw`), wenn kein eigenes Lastprofil vorliegt.
- **Datenlücken (`missing_points`)**: Aktueller Default ist **Drop** – fehlende Werte werden gezählt und herausgefiltert, statt Preise zu interpolieren (im SMARD-Sample traten 24 Lücken auf). Ein umschaltbares Flag (`--missing-strategy`) liegt auf der Roadmap.

### Outputs & Tests
- Artefakte unter `output/`: `summary.json`, `timeseries.csv` und `example_chart.png`.
- Tests ausführen: `PYTHONPATH=. python3 -m pytest -v`
