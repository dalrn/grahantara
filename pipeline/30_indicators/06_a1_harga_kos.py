#!/usr/bin/env python3
"""A1: kos rent, reported only near surveyed kos.

    python pipeline/30_indicators/06_a1_harga_kos.py [--force]

Rent is not modelled in this pipeline. With 29 prices, every model did worse than
guessing the mean (leave-one-out):

    mean                R2  0.000   MAE Rp 259,067
    Ridge, 9 features   R2 -0.386   MAE Rp 297,467
    RandomForest        R2 -0.152   MAE Rp 284,665

The 500 m radius is the 75th percentile of surveyed kos-to-stop distances. The
published data fills the remaining hexagons with estimates made outside this
pipeline; see docs/METHODOLOGY.md.

Output: data/interim/a1.parquet
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import h3
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S, CRS_WGS84, hex_centroids
from pipeline.common.paths import ROOT, hex_index

RADIUS_M = 500
KOORDINAT = ROOT / "kos_koordinat_untuk_dicek.csv"


def main(force: bool = False) -> int:
    out_path = interim("a1.parquet")
    if cached(out_path, force):
        return 0

    kos = pd.read_parquet(interim("survei_kos.parquet"))[
        ["ID", "Kawasan", "Harga median (Rp)"]
    ]
    koord = pd.read_csv(KOORDINAT, encoding="utf-8-sig")[
        ["ID", "lat", "lon", "presisi"]
    ]
    df = kos.merge(koord, on="ID", how="left")

    berharga = df[df["Harga median (Rp)"].notna() & df.lat.notna()].copy()
    print(f"  kos berharga dan berkoordinat: {len(berharga)} dari {len(df)}")
    print(f"    presisi: {dict(berharga.presisi.value_counts())}")

    cells = hex_index()
    kos_cell = [
        h3.latlng_to_cell(la, lo, 9)
        for la, lo in zip(berharga.lat, berharga.lon)
    ]
    berharga["h3"] = kos_cell
    luar = ~berharga.h3.isin(set(cells))
    if luar.any():
        # Kos outside the study area are excluded, not moved to a nearby hexagon.
        print(
            f"    di luar wilayah studi, dikeluarkan: {list(berharga.loc[luar, 'ID'])}"
        )
        berharga = berharga[~luar]

    pts = gpd.GeoDataFrame(
        berharga,
        geometry=gpd.points_from_xy(berharga.lon, berharga.lat),
        crs=CRS_WGS84,
    ).to_crs(CRS_UTM49S)

    zona = hex_centroids(cells, metric=True)
    zona["geometry"] = zona.geometry.buffer(RADIUS_M)

    hit = gpd.sjoin(
        zona,
        pts[["geometry", "Harga median (Rp)", "ID"]],
        how="inner",
        predicate="intersects",
    )
    agg = hit.groupby("h3_index").agg(
        a1_harga=("Harga median (Rp)", "median"), a1_n_kos=("ID", "count")
    )

    out = pd.DataFrame({"h3_index": cells})
    out["a1_harga_rp"] = out.h3_index.map(agg["a1_harga"])
    out["a1_n_kos"] = out.h3_index.map(agg["a1_n_kos"]).fillna(0).astype(int)
    # Cheaper is better, so the price is negated.
    out["A1_nilai"] = -out["a1_harga_rp"]

    out.to_parquet(out_path)

    ada = out.a1_harga_rp.notna()
    print(f"  radius {RADIUS_M} m")
    print(
        f"  heksagon dengan harga terukur: {int(ada.sum())} "
        f"({100 * ada.mean():.1f}%)"
    )
    print(f"  tidak_tersedia: {int((~ada).sum())}")
    if ada.any():
        s = out.loc[ada, "a1_harga_rp"]
        print(
            f"  harga: min Rp{s.min():,.0f}  median Rp{s.median():,.0f}  "
            f"maks Rp{s.max():,.0f}"
        )
        print(
            f"  kos per heksagon: median {out.loc[ada, 'a1_n_kos'].median():.0f}, "
            f"maks {out.a1_n_kos.max()}"
        )
    print(f"  -> {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
