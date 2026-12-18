# GridShift AI ⚡

**Smart energy load-shifting simulation for industrial SMEs.**
Built by [epicycle](https://github.com/epicycle-labs) | Munich, Germany

---

## Problem
Many industrial SMEs (e.g., cold storage, manufacturing, logistics) pay volatile spot-market electricity prices without shifting flexible loads to cheaper hours.

## Solution
**GridShift AI** simulates shifting flexible electrical loads (1–3 hour windows) based on dynamic hourly electricity market data (EPEX SPOT / Bundesnetzagentur SMARD).

- **Total energy stays identical** — only the timing changes.
- **Instant ROI proof** — outputs savings in EUR and % plus a before/after chart.

## Project Structure
```text
gridshift-ai/
├── data/          # Historical hourly electricity price data (SMARD / EPEX)
├── src/           # Simulation & optimization scripts
├── output/        # Generated charts & 1-page sample reports
└── README.md
```

## Quickstart
```bash
python3 src/simulate.py
```

## Roadmap
- [x] Project architecture & repository setup
- [ ] Baseline load-shifting simulation (`src/simulate.py`)
- [ ] Automated before/after chart generation (`output/example_chart.png`)
- [ ] AI forecasting layer for day-ahead / intraday price curves

---
*Contact:* `epicycle.labs@gmail.com`
