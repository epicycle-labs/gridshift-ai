from __future__ import annotations

import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SMARD_BASE = "https://www.smard.de/app/chart_data"


def _fetch_json(url: str, timeout: float = 15.0, retries: int = 3) -> dict[str, Any]:
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "EpicycleLabs-GridShiftAI/0.1 (+https://github.com/epicycle-labs/gridshift-ai)"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            time.sleep(0.6 * (attempt + 1))
    raise RuntimeError(f"SMARD request failed after {retries} retries: {url}") from last_err


def fetch_series_with_cache(
    filter_id: int,
    region: str = "DE",
    resolution: str = "hour",
    cache_dir: Path = Path(".cache/smard"),
    max_age_seconds: int = 3600,
    fallback_csv: Path | None = Path("data/smard_sample.csv"),
) -> dict[str, Any]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{filter_id}_{region}_{resolution}.json"

    if cache_file.exists():
        age = time.time() - cache_file.stat().st_mtime
        if age <= max_age_seconds:
            return json.loads(cache_file.read_text(encoding="utf-8"))

    index_url = f"{SMARD_BASE}/{filter_id}/{region}/index_{resolution}.json"
    try:
        index_data = _fetch_json(index_url)
        timestamps = index_data.get("timestamps", [])
        if not timestamps:
            raise ValueError("Empty timestamps list from SMARD")

        # Letzte 2 Blöcke laden, um aktuelle Day-Ahead-Werte und Randlücken abzudecken
        series_rows: list[tuple[int, float | None]] = []
        for ts in timestamps[-2:]:
            data_url = f"{SMARD_BASE}/{filter_id}/{region}/{filter_id}_{region}_{resolution}_{ts}.json"
            payload = _fetch_json(data_url)
            for point in payload.get("series", []):
                if isinstance(point, list) and len(point) >= 2:
                    ts_ms, val = point[0], point[1]
                    series_rows.append((int(ts_ms), None if val is None else float(val)))

        # Deduplizieren und sortieren
        merged = {ts_ms: val for ts_ms, val in series_rows}
        ordered = [{"timestamp_ms": k, "value": merged[k]} for k in sorted(merged)]
        valid_count = sum(1 for item in ordered if item["value"] is not None)

        result = {
            "source": "smard_api",
            "filter_id": filter_id,
            "region": region,
            "resolution": resolution,
            "total_points": len(ordered),
            "valid_points": valid_count,
            "missing_points": len(ordered) - valid_count,
            "series": ordered,
        }
        cache_file.write_text(json.dumps(result), encoding="utf-8")
        return result

    except Exception as exc:
        if cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            cached["source"] = "smard_cache_stale"
            cached["warning"] = str(exc)
            return cached

        if fallback_csv and fallback_csv.exists():
            rows = []
            with fallback_csv.open(encoding="utf-8-sig") as f:
                reader = csv.DictReader(f, delimiter=";")
                for idx, row in enumerate(reader):
                    raw = (row.get("price_eur_mwh") or "").replace(",", ".").strip()
                    val = float(raw) if raw and raw != "-" else None
                    rows.append({"timestamp_ms": idx, "value": val})
            valid_count = sum(1 for item in rows if item["value"] is not None)
            return {
                "source": "csv_fallback",
                "fallback_file": str(fallback_csv),
                "total_points": len(rows),
                "valid_points": valid_count,
                "missing_points": len(rows) - valid_count,
                "series": rows,
                "warning": str(exc),
            }
        raise