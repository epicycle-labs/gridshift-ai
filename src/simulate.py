import argparse
import csv
import json
from pathlib import Path
try:
    from src.importers import load_market_records
except ModuleNotFoundError:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from src.importers import load_market_records
    from src.smard_client import fetch_series_with_cache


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
    parser.add_argument(
        "--export-json",
        default=None,
        help="Optional path to export summary JSON (e.g. output/summary.json)",
    )
    parser.add_argument(
        "--export-csv",
        default=None,
        help="Optional path to export hourly CSV (e.g. output/timeseries.csv)",
    )
    parser.add_argument(
        "--chart",
        default=None,
        help="Optional path to save load-profile PNG chart (e.g. output/example_chart.png)",
    )
    parser.add_argument("--format", default="auto", choices=["auto", "simple", "smard", "epex"], help="Eingabeformat der CSV-Datei")
    parser.add_argument("--delimiter", default=None, help="Optionales CSV-Trennzeichen (z. B. ; oder ,)")
    parser.add_argument("--fallback-load-kw", type=float, default=200.0, help="Ersatzwert für Last (kW), falls Spalte fehlt")
    parser.add_argument("--allow-missing-price", action="store_true", help="Fehlende Preise durch Vorwert ersetzen")
    parser.add_argument("--smard-filter-id", type=int, default=None, help="Optional SMARD filter ID (z.B. 4169)")
    parser.add_argument("--cache-ttl-seconds", type=int, default=3600, help="Cache-Gültigkeit in Sekunden")
    return parser.parse_args()


def load_rows(
    csv_path: Path,
    fmt: str = "auto",
    delimiter: str | None = None,
    fallback_load_kw: float = 200.0,
    allow_missing_price: bool = False,
) -> tuple[list[tuple[float, float]], str]:
    records, detected_fmt = load_market_records(
        csv_path=csv_path,
        fmt=fmt,
        delimiter=delimiter,
        fallback_load_kw=fallback_load_kw,
        allow_missing_price=allow_missing_price,
    )
    rows = [(rec.price_eur_mwh, rec.baseline_load_kw) for rec in records]
    return rows, detected_fmt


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


def simulate_series(
    rows: list[tuple[float, float]], shift_kw: float, shift_hours: int
) -> tuple[float, float, list[tuple[float, float, float]]]:
    n = len(rows)
    if n == 0:
        raise ValueError("CSV contains no data rows.")
    if shift_hours <= 0 or shift_kw <= 0:
        baseline_cost = sum(p * l / 1000.0 for p, l in rows)
        series = [(p, l, l) for p, l in rows]
        return baseline_cost, baseline_cost, series

    k = min(shift_hours, n // 2)
    indexed_prices = sorted(range(n), key=lambda i: rows[i][0])
    cheap_idx = set(indexed_prices[:k])
    expensive_idx = set(indexed_prices[-k:])

    baseline_cost = 0.0
    optimized_cost = 0.0
    series: list[tuple[float, float, float]] = []

    for i, (price, load_kw) in enumerate(rows):
        opt_load = load_kw
        if i in expensive_idx:
            opt_load = max(0.0, load_kw - shift_kw)
        elif i in cheap_idx:
            opt_load = load_kw + shift_kw

        baseline_cost += price * (load_kw / 1000.0)
        optimized_cost += price * (opt_load / 1000.0)
        series.append((price, load_kw, opt_load))

    return baseline_cost, optimized_cost, series



   
def main() -> None:
    try:
        from src.smard_client import fetch_series_with_cache
    except ImportError:
        from smard_client import fetch_series_with_cache
    args = parse_args()
    source_label = str(args.input)
    missing_points = 0
    valid_points = 0

    if args.smard_filter_id is not None:
        payload = fetch_series_with_cache(
            filter_id=args.smard_filter_id,
            region="DE",
            resolution="hour",
            max_age_seconds=args.cache_ttl_seconds,
            fallback_csv=Path(args.input) if args.input else None,
        )
        source_label = payload["source"]
        missing_points = payload["missing_points"]
        valid_points = payload["valid_points"]
        rows = [
            (item["timestamp_ms"], item["value"], args.fallback_load_kw)
            for item in payload["series"]
            if item["value"] is not None
        ]
    else:
        csv_path = Path(args.input)
        if not csv_path.exists():
            raise SystemExit(f"Fehler: Datei nicht gefunden: {csv_path}")
        rows, _detected_fmt = load_rows(
            csv_path,
            fmt=args.format,
            delimiter=args.delimiter,
            fallback_load_kw=args.fallback_load_kw,
            allow_missing_price=args.allow_missing_price,
        )
        valid_points = len(rows)
    baseline_cost, optimized_cost = simulate(
        rows=rows,
        shift_kw=args.shift_kw,
        shift_hours=args.shift_hours,
    )
    savings = baseline_cost - optimized_cost
    savings_pct = (savings / baseline_cost * 100.0) if baseline_cost else 0.0
    print(f"Quelle: {source_label} (gültig: {valid_points}, Lücken: {missing_points})")
    print(f"Input:            {source_label}")
    print(f"Shift-Profil:     {args.shift_kw:.1f} kW / {args.shift_hours} h")
    print(f"Baseline-Kosten:  {baseline_cost:.2f} EUR")
    print(f"Optimierte Kosten:{optimized_cost:.2f} EUR")
    print(f"Ersparnis:        {savings:.2f} EUR ({savings_pct:.2f}%)")

    if args.export_json:
        json_path = Path(args.export_json)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "input": strstr(source_label),
            "shift_kw": args.shift_kw,
            "shift_hours": args.shift_hours,
            "baseline_cost_eur": round(baseline_cost, 4),
            "optimized_cost_eur": round(optimized_cost, 4),
            "savings_eur": round(savings, 4),
            "savings_pct": round(savings_pct, 4),
        }
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"JSON-Export:      {json_path}")

    if args.export_csv:
        _, _, series = simulate_series(
            rows=rows,
            shift_kw=args.shift_kw,
            shift_hours=args.shift_hours,
        )
        csv_out = Path(args.export_csv)
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        with csv_out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["hour", "price_eur_mwh", "baseline_load_kw", "optimized_load_kw"])
            for hour, (price, base_kw, opt_kw) in enumerate(series):
                writer.writerow([hour, price, base_kw, opt_kw])
        print(f"CSV-Export:       {csv_out}")

    if args.chart:
        try:
            import matplotlib.pyplot as plt
        except ModuleNotFoundError as exc:
            raise SystemExit(
                "Fehler: matplotlib ist nicht installiert. Bitte mit 'python3 -m pip install matplotlib' nachinstallieren."
            ) from exc

        _, _, series = simulate_series(
            rows=rows,
            shift_kw=args.shift_kw,
            shift_hours=args.shift_hours,
        )
        hours = list(range(len(series)))
        prices = [s[0] for s in series]
        base_kw = [s[1] for s in series]
        opt_kw = [s[2] for s in series]

        fig, (ax_load, ax_price) = plt.subplots(
            2, 1, sharex=True, figsize=(10, 6), gridspec_kw={"height_ratios": [2, 1]}
        )
        ax_load.plot(hours, base_kw, label="Baseline (kW)", linewidth=2)
        ax_load.plot(hours, opt_kw, label="Optimiert (kW)", linewidth=2, linestyle="--")
        ax_load.set_ylabel("Last (kW)")
        ax_load.set_title("GridShift AI – Lastverschiebung & Spotpreis")
        ax_load.legend(loc="best")
        ax_load.grid(True, alpha=0.3)

        ax_price.plot(hours, prices, color="tab:orange", label="Preis (EUR/MWh)", linewidth=1.8)
        ax_price.set_xlabel("Stunde")
        ax_price.set_ylabel("EUR/MWh")
        ax_price.legend(loc="best")
        ax_price.grid(True, alpha=0.3)

        chart_path = Path(args.chart)
        chart_path.parent.mkdir(parents=True, exist_ok=True)
        fig.tight_layout()
        fig.savefig(chart_path, dpi=150)
        plt.close(fig)
        print(f"Chart-Export:     {chart_path}")

if __name__ == "__main__":
    main()
