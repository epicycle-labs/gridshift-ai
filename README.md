# GridShift AI — Lastverschiebungs-Simulator (Proof of Concept)

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU- und Industrieumfeld auf Basis von Marktpreis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`). Er zeigt, wie sich Stromkosten verändern, wenn flexible Lasten — z. B. **80 kW über 2 Stunden** (Kühlung, Wärmepumpen, Speicher, Ladeinfrastruktur) — anhand realer SMARD-Großhandelspreise in günstigere Zeitfenster verschoben werden.

> **Status: Proof of Concept (PoC)** — Reproduzierbarer Technik- und Wertnachweis für Partner, Pilotkunden und Investoren. Kein Live-System, kein EMS/ERP-Produkt und keine Freigabe für den unbeaufsichtigten Anlagenbetrieb.

## Inhaltsverzeichnis

1. [Warum dieses Repo existiert](#warum-dieses-repo-existiert)
2. [Für wen es gedacht ist](#für-wen-es-gedacht-ist)
3. [Projektstruktur](#projektstruktur)
4. [Validierter Beispiel-Lauf (SMARD-CSV)](#validierter-beispiel-lauf-smard-csv)
5. [In 60 Sekunden selbst testen](#in-60-sekunden-selbst-testen)
6. [CLI-Optionen & eigene Szenarien](#cli-optionen--eigene-szenarien)
7. [Aktuelle Grenzen (ehrlicher PoC-Stand)](#aktuelle-grenzen-ehrlicher-poc-stand)
8. [Von GitHub zum Pilotkunden (Roadmap)](#von-github-zum-pilotkunden-roadmap)

## Warum dieses Repo existiert

In Gesprächen mit Investoren und Geschäftsführern reicht eine Folie zu „KI im Strommarkt“ nicht aus. Entscheidend ist der Einstieg (Wedge): Belegt der Prototyp auf echten Preisdaten, dass Lastverschiebung messbar rechnet, Lücken sauber abfängt und auf komplexere Markt-/Tariflogik (Netzentgelte, Prognosen, Restriktionen) skalieren kann?

* Reproduzierbarkeit: Identische CLI-Läufe und automatisierte Tests (`pytest` für Parsing, Fehlerfälle und Kostenlogik)
* Saubere Trennung: Import (`src/importers.py`), Simulation (`src/simulate.py`) und Tests (`tests/`)
* Datenfluss: `CSV / SMARD-Export` → `Importer` → `Load-Shift-Simulator` → `summary.json / timeseries.csv / Chart`

## Für wen es gedacht ist

* Unternehmer & Betriebsleiter: Bewerten den finanziellen Hebel vor Hardware- oder Vertragsänderungen; Einstieg über einen 14-Tage-Shadow-Check mit anonymisiertem Lastgang
* Investoren & Advisors: Prüfen technische Umsetzungsstärke, Datenqualität und den Weg vom CSV-Wedge zum Moat (Mehrtages-Optimierung, Tarif-/Anlagenmodelle)
* Engineering- & Startup-Teams: Schlanke Basis für eigene Importer, Strategien und Kundenreports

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

Artefakte: `output/example_chart.png`, `output/timeseries.csv`, `output/summary.json` (bei Bedarf per Markdown-Bild einbetten, sobald im Repo getrackt).

## In 60 Sekunden selbst testen

```bash
git clone [https://github.com/epicycle-labs/gridshift-ai.git](https://github.com/epicycle-labs/gridshift-ai.git)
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