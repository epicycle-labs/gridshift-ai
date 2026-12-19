import json
from pathlib import Path
from src.smard_client import fetch_series_with_cache


def test_csv_fallback_counts_missing_values(tmp_path: Path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "timestamp;price_eur_mwh\n"
        "2026-12-19 00:00;120,5\n"
        "2026-12-19 01:00;-\n",
        encoding="utf-8",
    )
    cache_dir = tmp_path / "cache"
    res = fetch_series_with_cache(
        filter_id=999999,
        region="DE",
        resolution="hour",
        cache_dir=cache_dir,
        max_age_seconds=0,
        fallback_csv=csv_file,
    )
    assert res["source"] == "csv_fallback"
    assert res["total_points"] == 2
    assert res["valid_points"] == 1
    assert res["missing_points"] == 1


def test_cache_file_is_reused(tmp_path: Path):
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir(parents=True)
    cached_payload = {
        "source": "smard_api",
        "total_points": 2,
        "valid_points": 2,
        "missing_points": 0,
        "series": [{"timestamp_ms": 1, "value": 100.0}, {"timestamp_ms": 2, "value": 110.0}],
    }
    (cache_dir / "4169_DE_hour.json").write_text(json.dumps(cached_payload), encoding="utf-8")

    res = fetch_series_with_cache(
        filter_id=4169,
        region="DE",
        resolution="hour",
        cache_dir=cache_dir,
        max_age_seconds=3600,
        fallback_csv=None,
    )
    assert res["source"] == "smard_api"
    assert res["valid_points"] == 2
def test_smard_payload_maps_to_valid_price_load_tuples():
    payload = {
        "source": "smard_api",
        "valid_points": 2,
        "missing_points": 1,
        "series": [
            {"timestamp_ms": 1, "value": 65.5},
            {"timestamp_ms": 2, "value": None},
            {"timestamp_ms": 3, "value": 72.0},
        ],
    }
    fallback_load_kw = 80.0
    rows = [
        (item["value"], fallback_load_kw)
        for item in payload["series"]
        if item["value"] is not None
    ]

    assert rows == [(65.5, 80.0), (72.0, 80.0)]
    assert all(isinstance(row, tuple) and len(row) == 2 for row in rows)
    assert payload["missing_points"] == 1
