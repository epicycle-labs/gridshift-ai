from pathlib import Path
import pytest

from src.importers import load_market_records


def test_load_simple_sample():
    rows, fmt = load_market_records(Path("data/smard_sample.csv"))
    assert fmt == "simple"
    assert len(rows) == 24
    assert rows[0].price_eur_mwh == 62.0


def test_load_smard_semicolon_and_missing_price(tmp_path: Path):
    csv_file = tmp_path / "smard.csv"
    csv_file.write_text(
        "Datum von;Deutschland/Luxemburg [€/MWh];Gesamt (Netzlast) [MWh]\n"
        "01.12.2026 00:00;72,40;42,5\n"
        "01.12.2026 01:00;-;41,0\n"
        "01.12.2026 02:00;65,10;39,8\n",
        encoding="utf-8",
    )
    rows, fmt = load_market_records(csv_file, fmt="auto", allow_missing_price=True)
    assert fmt == "smard"
    assert [r.price_eur_mwh for r in rows] == [72.4, 72.4, 65.1]
    assert [r.baseline_load_kw for r in rows] == [42500.0, 41000.0, 39800.0]


def test_missing_price_raises_without_flag(tmp_path: Path):
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text(
        "Datum von;Deutschland/Luxemburg [€/MWh]\n"
        "01.12.2026 00:00;N/A\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Fehlender Preis"):
        load_market_records(csv_file, allow_missing_price=False)
