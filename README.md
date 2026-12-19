# GridShift AI

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU-Umfeld auf Basis von Preis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`).

## Projektstruktur

- `data/` – Eingabedaten (z. B. `data/smard_sample.csv`)
- `src/` – Simulations- und CLI-Logik (`src/simulate.py`)
- `output/` – Ausgaben und Reports (aktuell noch ungenutzt)

## Nutzung (CLI)

```bash
python3 src/simulate.py
python3 src/simulate.py --input data/smard_sample.csv --shift-kw 150 --shift-hours 3