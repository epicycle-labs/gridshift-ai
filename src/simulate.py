import argparse
import csv
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="GridShift AI load-shifting simulation"
    )
    parser.add_argument(
        "--input",
        default="data/smard_sample.csv",
        help="Path to input CSV (default: data/smard_sample.csv)",
    )
    parser.add_argument(
        "--shift-kw",
        type=float,
        default=80.0,
        help="Load to shift in kW (default: 80.0)",
    )
    parser.add_argument(
        "--shift-hours",
        type=int,
        default=2,
        help="Number of peak/off-peak hours to shift (default: 2)",
    )
    return parser.parse_args()


def load_rows(csv_path: Path) -> list[tuple[float, float]]:
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows: list[tuple[float, float]] = []
        for row in reader:
            price = float(row["price_eur_mwh"])
            load_kw = float(row["baseline_load_kw"])
            rows.append((price, load_kw))
    return rows


def simulate(rows: list[tuple[float, float]], shift_kw: float, shift_hours: int) -> tuple[float, float]:
    n = len(rows)
    if n == 0:
        raise ValueError("CSV contains no data rows.")
    if shift_hours <= 0 or shift_kw <= 0:
        baseline_cost = sum(p * l / 1000.0 for p, l in rows)
        return baseline_cost, baseline_cost

    k = min(shift_hours, n // 2)
    indexed_prices = sorted(range(n), key=lambda i: rows[i][0])
    cheap_idx = set(indexed_prices[:k])
    expensive_idx = set(indexed_prices[-k:])

    baseline_cost = 0.0
    optimized_cost = 0.0

    for i, (price, load_kw) in enumerate(rows):
        opt_load = load_kw
        if i in expensive_idx:
            opt_load = max(0.0, load_kw - shift_kw)
        elif i in cheap_idx:
            opt_load = load_kw + shift_kw

        baseline_cost += price * (load_kw / 1000.0)
        optimized_cost += price * (opt_load / 1000.0)

    return baseline_cost, optimized_cost


 def main() -> None:
    args = parse_args()
    csv_path = Path(args.input)
    if not csv_path.exists():
        raise SystemExit(f"Fehler: Datei nicht gefunden: {csv_path}")
    if args.shift_kw < 0 or args.shift_hours < 0:
        raise SystemExit("Fehler: --shift-kw und --shift-hours dürfen nicht negativ sein.")
    rows = load_rows(csv_path)

    baseline_cost, optimized_cost = simulate(
        rows=rows,
        shift_kw=args.shift_kw,
        shift_hours=args.shift_hours,
    )
    savings = baseline_cost - optimized_cost
    savings_pct = (savings / baseline_cost * 100.0) if baseline_cost else 0.0

    print(f"Input:             {csv_path}")
    print(f"Shift-Profil:      {args.shift_kw:.1f} kW / {args.shift_hours} h")
    print(f"Baseline-Kosten:   {baseline_cost:.2f} EUR")
    print(f"Optimierte Kosten: {optimized_cost:.2f} EUR")
    print(f"Ersparnis:         {savings:.2f} EUR ({savings_pct:.2f}%)")


if __name__ == "__main__":
    main()
