import csv
from pathlib import Path

DATA_PATH = Path("data/smard_sample.csv")
OUTPUT_DIR = Path("output")


def load_series(path: Path) -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append({
                "hour": float(row["hour"]),
                "price_eur_mwh": float(row["price_eur_mwh"]),
                "load_kw": float(row["baseline_load_kw"]),
            })
    return rows


def simulate_shift(
    rows: list[dict[str, float]],
    shift_hours: int = 2,
    shift_kw: float = 80.0,
) -> dict[str, float]:
    baseline_cost = sum(r["load_kw"] * (r["price_eur_mwh"] / 1000.0) for r in rows)

    indexed = list(enumerate(rows))
    expensive_idx = [
        idx for idx, _ in sorted(indexed, key=lambda item: item[1]["price_eur_mwh"], reverse=True)[:shift_hours]
    ]
    cheap_idx = [
        idx for idx, _ in sorted(indexed, key=lambda item: item[1]["price_eur_mwh"])[:shift_hours]
    ]

    shifted_loads = [r["load_kw"] for r in rows]
    for idx in expensive_idx:
        shifted_loads[idx] = max(0.0, shifted_loads[idx] - shift_kw)
    for idx in cheap_idx:
        shifted_loads[idx] += shift_kw

    optimized_cost = sum(
        shifted_loads[i] * (rows[i]["price_eur_mwh"] / 1000.0) for i in range(len(rows))
    )
    savings_eur = baseline_cost - optimized_cost
    savings_pct = (savings_eur / baseline_cost * 100.0) if baseline_cost else 0.0

    return {
        "baseline_cost_eur": baseline_cost,
        "optimized_cost_eur": optimized_cost,
        "savings_eur": savings_eur,
        "savings_pct": savings_pct,
    }


def maybe_plot(rows: list[dict[str, float]]) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("Hinweis: matplotlib nicht installiert – überspringe Chart.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    hours = [r["hour"] for r in rows]
    prices = [r["price_eur_mwh"] for r in rows]

    plt.figure(figsize=(10, 4))
    plt.plot(hours, prices, marker="o", linewidth=2)
    plt.title("GridShift AI — Spot Price Curve (Sample)")
    plt.xlabel("Hour of Day")
    plt.ylabel("EUR / MWh")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out_file = OUTPUT_DIR / "example_chart.png"
    plt.savefig(out_file, dpi=150)
    print(f"Chart gespeichert unter: {out_file}")


def main() -> None:
    rows = load_series(DATA_PATH)
    result = simulate_shift(rows, shift_hours=2, shift_kw=80.0)
    print(f"Baseline-Kosten:   {result['baseline_cost_eur']:.2f} EUR")
    print(f"Optimierte Kosten: {result['optimized_cost_eur']:.2f} EUR")
    print(f"Ersparnis:         {result['savings_eur']:.2f} EUR ({result['savings_pct']:.2f}%)")
    maybe_plot(rows)


if __name__ == "__main__":
    main()
