# GridShift AI — Lastverschiebungs-Simulator (Proof of Concept)

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU- und Industrieumfeld auf Basis von Marktpreis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`). Das Repository simuliert, wie sich Stromkosten verändern, wenn flexible Lasten — zum Beispiel **80 kW über 2 Stunden** — anhand realer SMARD-Großhandelspreise in günstigere Zeitfenster verschoben werden.

> **Status: Proof of Concept (PoC) / Referenz-Prototyp**  
> Dieses Repository dient als reproduzierbarer Technik- und Wertnachweis für Partner, Pilotkunden und Investoren. Es ist **kein Live-System**, **kein ERP-/EMS-Produkt** und nicht für den dauerhaften, unbeaufsichtigten Produktionsbetrieb auf GitHub gedacht.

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

In Gesprächen mit Unternehmern, Betriebsleiten und Investoren reicht eine Folie über „KI im Strommarkt“ selten aus. Entscheidend ist die Frage, ob eine Idee auf echten Preisdaten reproduzierbar rechnet, fehlende Werte sauber behandelt und mit Tests abgesichert ist.

* **Reproduzierbarkeit:** Gleiche Eingaben, nachvollziehbare CLI-Parameter und automatisierte Tests (`pytest`).
* **Saubere Trennung:** Datenimport (`src/importers.py`), Simulation (`src/simulate.py`) und Testsuite (`tests/`) sind voneinander getrennt.
* **Klare Einordnung:** Zeigt sowohl den rechnerischen Hebel als auch offen, was für einen echten Rollout noch fehlt.

## Für wen es gedacht ist

* **Unternehmer & KMU:** Macht den finanziellen Hebel schwankender Strompreise sichtbar, bevor Hardware, Steuerung oder Lieferantenverträge geändert werden.
* **Investoren & Advisors:** Belegt technische Umsetzungsstärke, Datenqualität-Denken und ein realistisches Verständnis für Energie-Edge-Cases.
* **Engineering- & Startup-Teams:** Bietet eine schlanke Ausgangsbasis zum Klonen, Erweitern und Testen eigener Importer oder Strategien.

## Projektstruktur

* `data/` — Eingabedaten (z. B. `data/smard_sample.csv`; große SMARD-Exporte sind über `.gitignore` ausgeschlossen)
* `src/` — Importer-, Simulations- und CLI-Logik (`src/importers.py`, `src/simulate.py`)
* `tests/` — Unit-Tests für Importer und Fehlerfälle (`pytest`)
* `output/` — Exportierte Artefakte wie Charts (`example_chart.png`), Zeitreihen (`timeseries.csv`) und Kennzahlen (`summary.json`)
* `requirements.txt` — Python-Abhängigkeiten (u. a. `matplotlib`)

## Validierter Beispiel-Lauf (SMARD-CSV)

Der aktuelle Referenzlauf basiert auf echten SMARD-Großhandelspreisen (Semikolon-Trennzeichen, europäisches Dezimalformat, Forward-Fill bei `-`-Lücken).

* **Szenario:** `80.0 kW / 2 h` Lastverschiebung
* **Grundlast-Modell:** Fallback-Last von `200.0 kW`, sofern kein eigenes Zählerprofil vorliegt
* **Baseline-Kosten:** `8.990,18 EUR`
* **Optimierte Kosten:** `8.966,32 EUR`
* **Ersparnis:** `23,86 EUR` (`0,27 %`)
* **Artefakte:** `output/example_chart.png`, `output/timeseries.csv`, `output/summary.json`

## In 60 Sekunden selbst testen

```bash
git clone https://github.com/epicycle-labs/gridshift-ai.git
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
## CLI-Optionen & eigene Szenarien

* `--format {auto,simple,smard,epex}` — Wählt das Eingabeformat oder nutzt die automatische Erkennung (Standard: `auto`).
* `--delimiter DELIM` — Legt das Trennzeichen fest (z. B. `;` für SMARD-Exporte oder `,`).
* `--fallback-load-kw KW` — Ersatz-Grundlast, wenn kein eigenes Lastprofil übergeben wird (Standard: `200.0`).
* `--allow-missing-price` — Erlaubt fehlende Marktpreise (z. B. `-`) mit Forward-Fill statt sofortigem Abbruch.
* Für die exakten Shift-, Export- und Chart-Flags im aktuellen Stand immer `python3 src/simulate.py --help` ausführen.

## Aktuelle Grenzen (ehrlicher PoC-Stand)

* **Keine Live-API:** Aktuell werden lokale CSV-Dateien verarbeitet; ein automatischer Live-Abruf über die SMARD-API ist noch nicht integriert.
* **Keine echte Zähler-Historie im Standardlauf:** Ohne Kunden-Lastprofil greift die Fallback-Last.
* **Keine 15-Minuten-Aggregation:** Viertelstündliche Werte werden noch nicht automatisch auf Stundenwerte verdichtet.
* **Keine DST-/Zeitzonen-Auflösung:** Sommer-/Winterzeit-Übergänge und Zeitzonen-Sonderfälle sind nicht ausmodelliert.
* **Keine Markt- & Anlagen-Vollständigkeit:** Ramp-Limits, Rebound-Effekte, Mindestlaufzeiten, Netzentgelte, Steuern, Umlagen und SLAs fehlen noch.

## Von GitHub zum Pilotkunden (Roadmap)

1. **Live-Marktdaten:** Direkter SMARD-API-Client mit Caching, Retry-Logik und CSV-Fallback.
2. **Reale Last- & Tarifmodelle:** Anbindung von Kunden-Zählerdaten sowie realistischeren Preisbestandteilen.
3. **Demo- & Reporting-Schicht:** Standardisierte Kundenreports und optionales Web-/Pitch-Frontend für Live-Demos.
4. **Produktivbetrieb:** Eigenes Deployment außerhalb von GitHub inkl. Auth, Monitoring, Audit-Logs und ERP-/EMS-Integration.
