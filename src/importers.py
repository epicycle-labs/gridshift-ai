from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


MISSING_TOKENS = {"", "-", "–", "—", "na", "n/a", "nan", "none", "null"}

PRICE_HEADER_CANDIDATES = (
    "price_eur_mwh",
    "deutschland/luxemburg [€/mwh]",
    "deutschland/luxemburg [eur/mwh]",
    "day ahead auction (de-lu)",
    "day-ahead price (eur/mwh)",
    "price",
)

LOAD_HEADER_CANDIDATES = (
    "baseline_load_kw",
    "load_kw",
    "netzlast [mwh]",
    "gesamt (netzlast) [mwh]",
)

TIME_HEADER_CANDIDATES = (
    "timestamp",
    "datum von",
    "start",
    "datetime",
    "mtu (cet/cest)",
    "mtu (utc)",
)


@dataclass
class MarketRecord:
    hour: int
    timestamp: str | None
    price_eur_mwh: float
    baseline_load_kw: float | None


def _detect_delimiter(sample_text: str, explicit: str | None = None) -> str:
    if explicit:
        return explicit
    first_line = next((line for line in sample_text.splitlines() if line.strip()), "")
    if ";" in first_line and "," not in first_line:
        return ";"
    if first_line.count(";") > first_line.count(","):
        return ";"
    try:
        dialect = csv.Sniffer().sniff(sample_text[:2048], delimiters=";,\t,")
        return dialect.delimiter
    except csv.Error:
        return ","


def _parse_number(raw: str | None, field_name: str, row_num: int) -> float | None:
    if raw is None:
        return None
    cleaned = raw.strip().strip('"').strip("'")
    if cleaned.lower() in MISSING_TOKENS:
        return None

    # EU-Format: 1.234,56 -> 1234.56 | US-Format: 1,234.56 -> 1234.56
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")

    try:
        return float(cleaned)
    except ValueError as exc:
        raise ValueError(
            f"Ungültiger Zahlenwert '{raw}' in Spalte '{field_name}' (Zeile {row_num})."
        ) from exc


def _normalize_headers(headers: Iterable[str]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for h in headers:
        norm = " ".join(h.replace("\ufeff", "").strip().lower().split())
        if norm and norm not in mapping:
            mapping[norm] = h
    return mapping


def _find_column(normalized: dict[str, str], candidates: tuple[str, ...]) -> str | None:
    for cand in candidates:
        if cand in normalized:
            return normalized[cand]
    for norm, original in normalized.items():
        for cand in candidates:
            if cand in norm:
                return original
    return None


def _detect_format(normalized: dict[str, str], requested: str) -> str:
    fmt = requested.lower().strip()
    if fmt != "auto":
        return fmt
    if "price_eur_mwh" in normalized and "baseline_load_kw" in normalized:
        return "simple"
    if any("deutschland/luxemburg" in k or "datum von" in k for k in normalized):
        return "smard"
    if any("day ahead" in k or "mtu" in k or "auction" in k for k in normalized):
        return "epex"
    return "simple"


def load_market_records(
    csv_path: Path,
    fmt: str = "auto",
    delimiter: str | None = None,
    fallback_load_kw: float = 200.0,
    allow_missing_price: bool = False,
) -> tuple[list[MarketRecord], str]:
    """Liest simple-, SMARD- oder EPEX-CSVs ein und normalisiert sie."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV-Datei nicht gefunden: {csv_path}")

    raw_text = csv_path.read_text(encoding="utf-8-sig")
    sep = _detect_delimiter(raw_text, delimiter)

    reader = csv.DictReader(io.StringIO(raw_text), delimiter=sep)
    if not reader.fieldnames:
        raise ValueError(f"Keine Kopfzeile in CSV-Datei gefunden: {csv_path}")

    normalized = _normalize_headers(reader.fieldnames)
    resolved_fmt = _detect_format(normalized, fmt)

    price_col = _find_column(normalized, PRICE_HEADER_CANDIDATES)
    if not price_col:
        raise ValueError(
            f"Keine Preisspalte erkannt (Format: {resolved_fmt}). "
            f"Gefundene Spalten: {list(reader.fieldnames)}"
        )

    load_col = _find_column(normalized, LOAD_HEADER_CANDIDATES)
    time_col = _find_column(normalized, TIME_HEADER_CANDIDATES)

    records: list[MarketRecord] = []
    for idx, row in enumerate(reader, start=2):
        if not any((v or "").strip() for v in row.values()):
            continue

        price = _parse_number(row.get(price_col), price_col, idx)
        if price is None:
            if not allow_missing_price:
                raise ValueError(
                    f"Fehlender Preis in Zeile {idx} ({price_col}). "
                    "Nutze --allow-missing-price für Interpolation."
                )
            price = records[-1].price_eur_mwh if records else 0.0

        load = _parse_number(row.get(load_col), load_col, idx) if load_col else None
        # SMARD-Netzlast liegt oft in MWh/h vor -> bei Bedarf in kW umrechnen
        if load is not None and resolved_fmt == "smard" and load_col and "[mwh]" in load_col.lower():
            load = load * 1000.0

        ts = (row.get(time_col) or "").strip() or None if time_col else None
        records.append(
            MarketRecord(
                hour=len(records),
                timestamp=ts,
                price_eur_mwh=price,
                baseline_load_kw=load if load is not None else fallback_load_kw,
            )
        )

    if not records:
        raise ValueError(f"Keine gültigen Datenzeilen in CSV-Datei gefunden: {csv_path}")

    return records, resolved_fmt
