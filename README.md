python3 - <<'EOF'
from pathlib import Path

content = """# GridShift AI

CLI-Prototyp für Lastverschiebungs-Analysen (Load-Shifting) im KMU-Umfeld auf Basis von Preis- und Lastprofilen (`price_eur_mwh`, `baseline_load_kw`).

## Projektstruktur

- `data/` – Eingabedaten (z. B. `data/smard_sample.csv`)
- `src/` – Simulations- und CLI-Logik (`src/simulate.py`)
- `output/` – Exportierte Reports, Zeitreihen und Charts
- `requirements.txt` – Python-Abhängigkeiten (u. a. `matplotlib`)

## Installation

```bash
python3 -m pip install -r requirements.txt