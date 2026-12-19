# GridShift AI

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU-Umfeld auf Basis von Preis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`).

## Projektstruktur

- `data/` – Eingabedaten (z. B. `data/smard_sample.csv`)
- `src/` – Simulations- und CLI-Logik (`src/simulate.py`)
- `output/` – Exportierte Reports, Zeitreihen und Charts
- `requirements.txt` – Python-Abhängigkeiten (u. a. `matplotlib`)

## Installation

```bash
python3 -m pip install -r requirements.txt
## CSV-Import & CLI-Optionen

- `--format {auto,simple,smard,epex}` (Standard: `auto`)
- `--delimiter DELIM` (z. B. `;` oder `,`)
- `--fallback-load-kw KW` (Standard: `200.0`)
- `--allow-missing-price` (Vorwert bei fehlenden Preisen)

### Aktuelle Grenzen
- Keine automatische 15-Minuten-Aggregation auf Stundenwerte
- Keine DST-/Zeitzonen-Auflösung
- Keine Zeitfenster, Ramp-Limits oder Rebound-Effekte im Modell

### Tests
`PYTHONPATH=. python3 -m pytest -v`