
# GridShift AI

**Load-shifting simulation for industrial SMEs on dynamic spot-market electricity prices.**  
Built by [epicycle](https://github.com/epicycle-labs) | Munich, Germany

> **Status:** Early proof-of-concept / offline simulation. Results are currently based on a static 24-hour sample dataset (`data/smard_sample.csv`), not live market feeds.

---

## Problem
Industrial SMEs (e.g., cold storage, manufacturing, logistics) often face volatile hourly electricity prices without quantifying how much shifting flexible loads can save.

## What It Does
`src/simulate.py` reads an hourly price-and-load CSV, simulates shifting a fixed load (default: `80 kW` over `2` peak/off-peak windows while keeping total energy constant), and prints baseline vs. optimized costs.

## Project Structure
```text
gridshift-ai/
├── data/
│   └── smard_sample.csv   # Static 24h sample price & baseline load data
├── src/
│   └── simulate.py        # Baseline load-shifting simulation (Python stdlib)
├── output/                # Optional generated charts / exports
└── README.md