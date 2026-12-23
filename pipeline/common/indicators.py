"""Indicator records, percentile ranking and score aggregation."""

from typing import Any

import numpy as np
import pandas as pd

# Must match contracts/hexagon.schema.json. `mapid` covers polygon layers,
# `mapid_poi` point layers; `viirs` and `inarisk` appear only in older files.
SUMBER = {
    "survei",
    "mapid_poi",
    "mapid",
    "osm",
    "sentinel2",
    "viirs",
    "inarisk",
    "krl",
    "model",
    "tidak_tersedia",
}

EPS = 0.01


def ecdf_percentile(values: pd.Series) -> pd.Series:
    """Percentile rank in [0, 1] over non-null values. Ties share the average."""
    return values.rank(method="average", pct=True, na_option="keep")


def indikator(
    nilai: Any, satuan: str | None, persentil: float | None, sumber: str
) -> dict:
    """Build one indicator record that conforms to the schema.

    Raises ValueError if `tidak_tersedia` carries a value, or if any other source
    lacks a percentile.
    """
    if sumber not in SUMBER:
        raise ValueError(f"sumber tidak dikenal: {sumber!r}")

    if sumber == "tidak_tersedia":
        if nilai is not None or persentil is not None:
            raise ValueError(
                "tidak_tersedia harus punya nilai dan persentil None"
            )
        return {
            "nilai": None,
            "satuan": satuan,
            "persentil": None,
            "sumber": sumber,
        }

    if persentil is None or not 0 <= persentil <= 1:
        raise ValueError(f"persentil harus 0..1, dapat {persentil!r}")

    if isinstance(nilai, (np.floating, np.integer)):
        nilai = nilai.item()
    if isinstance(nilai, float):
        nilai = round(nilai, 4)

    return {
        "nilai": nilai,
        "satuan": satuan,
        "persentil": round(float(persentil), 4),
        "sumber": sumber,
    }


def tidak_tersedia(satuan: str | None = None) -> dict:
    """Record for an indicator without data."""
    return indikator(None, satuan, None, "tidak_tersedia")


def subskor(
    indikator_dimensi: dict[str, dict], bobot: dict[str, float]
) -> float | None:
    """Weighted mean of indicator percentiles, 0-100.

    Missing indicators are dropped and the remaining weights renormalised.
    Returns None if every indicator is missing.
    """
    total_bobot = 0.0
    total = 0.0
    for kunci, rec in indikator_dimensi.items():
        if rec["sumber"] == "tidak_tersedia":
            continue
        w = bobot[kunci]
        total += w * rec["persentil"]
        total_bobot += w

    if total_bobot == 0:
        return None
    return round(100.0 * total / total_bobot, 2)


def skor_akhir(
    sub: dict[str, float | None],
    bobot_dimensi: dict[str, float],
    eps: float = EPS,
) -> float:
    """Weighted geometric mean of the subscores, 0-100.

    Dimensions whose value is None are excluded and the remaining weights are
    renormalised. web/src/lib/mesinSkor.js repeats this calculation, so change
    both together.
    """
    ada = {d: v for d, v in sub.items() if v is not None}
    if not ada:
        return 0.0
    total = sum(bobot_dimensi[d] for d in ada)
    if total <= 0:
        return 0.0
    log_sum = 0.0
    for dim, nilai in ada.items():
        w = bobot_dimensi[dim] / total
        log_sum += w * np.log(nilai / 100.0 + eps)
    return round(float(np.clip(100.0 * np.exp(log_sum), 0.0, 100.0)), 2)
