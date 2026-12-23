#!/usr/bin/env python3
"""M1, M2 and M4: eating places and daily services from MAPID POI.

    python pipeline/30_indicators/01_amenity.py [--force]

    M1 = 1 - exp(-n / 5)
    M2 = normalised Shannon entropy over food categories
    M4 = share of pharmacy, minimarket and grocery stall present

MAPID layers overlap: APOTEK lies inside KESEHATAN, and MINIMARKET already
holds every brand, so only the most specific layers are used. M3 is not
computed here.

Output: data/interim/amenity.parquet
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import h3
import numpy as np
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S, CRS_WGS84, hex_centroids
from pipeline.common.paths import hex_index, masukan

LAYANAN_RADIUS_M = 800
MAKAN_RADIUS_M = 800
M1_SKALA = 5.0


def _load(name: str) -> gpd.GeoDataFrame:
    gdf = gpd.read_file(masukan(name))
    if gdf.crs is None:
        gdf = gdf.set_crs(CRS_WGS84)
    gdf = gdf.to_crs(CRS_WGS84)
    gdf = gdf[gdf.geometry.notna()].copy()
    # A few layers ship MultiPoint.
    gdf["geometry"] = gdf.geometry.apply(
        lambda g: g if g.geom_type == "Point" else g.centroid
    )
    gdf["h3_index"] = [h3.latlng_to_cell(p.y, p.x, 9) for p in gdf.geometry]
    return gdf


def _shannon(series: pd.Series) -> float:
    """Shannon entropy over category counts, normalised to [0, 1].

    One category scores 0; no eating place at all returns NaN.
    """
    counts = series.value_counts()
    if len(counts) == 0:
        return np.nan
    if len(counts) == 1:
        return 0.0
    p = counts / counts.sum()
    return float(-(p * np.log(p)).sum() / np.log(len(counts)))


def main(force: bool = False) -> int:
    out_path = interim("amenity.parquet")
    if cached(out_path, force):
        return 0

    cells = hex_index()
    df = pd.DataFrame({"h3_index": cells})

    # Count within a walking radius of the centre, not inside the 380 m cell.
    makan = _load("makanan_minuman_2025.geojson")
    in_area = makan[makan.h3_index.isin(set(cells))]
    print(
        f"  tempat makan {len(makan):5d} total, "
        f"{len(in_area):5d} di wilayah studi"
    )
    print(f"    kategori TIPE_2: {dict(in_area['TIPE_2'].value_counts())}")

    pusat = hex_centroids(cells, metric=True).set_index("h3_index")
    zona = pusat.copy()
    zona["geometry"] = zona.geometry.buffer(MAKAN_RADIUS_M)
    zona = zona.reset_index()

    makan_m = makan.to_crs(CRS_UTM49S)[["geometry", "TIPE_2"]]
    dekat = gpd.sjoin(zona, makan_m, how="inner", predicate="intersects")

    m1 = dekat.groupby("h3_index").size()
    df["m1_n"] = df.h3_index.map(m1).fillna(0).astype(int)
    df["M1_nilai"] = 1.0 - np.exp(-df.m1_n / M1_SKALA)

    m2 = dekat.groupby("h3_index")["TIPE_2"].apply(_shannon)
    df["M2_nilai"] = df.h3_index.map(m2)
    # Nothing within reach means variety is unknown, not zero.
    df.loc[df.m1_n == 0, "M2_nilai"] = np.nan

    kategori = {
        "apotek": _load("apotek_2025.geojson"),
        "minimarket": _load("minimarket_2025.geojson"),
        "warung": _load("toko_kelontong_2025.geojson"),
    }
    for nama, gdf in kategori.items():
        print(
            f"  {nama:11s} {len(gdf):5d} total, "
            f"{len(gdf[gdf.h3_index.isin(set(cells))]):5d} di wilayah studi"
        )

    # Categories present, not a count of shops.
    hadir = pd.DataFrame({"h3_index": cells}).set_index("h3_index")
    for nama, gdf in kategori.items():
        pts = gdf.to_crs(CRS_UTM49S)[["geometry"]].copy()
        hit = gpd.sjoin(zona, pts, how="inner", predicate="intersects")
        punya = set(hit["h3_index"])
        hadir[nama] = [c in punya for c in hadir.index]
        print(
            f"    heksagon dengan {nama:11s} <= {LAYANAN_RADIUS_M} m: "
            f"{len(punya):5d}"
        )

    df["m4_k"] = hadir[list(kategori)].sum(axis=1).values
    df["M4_nilai"] = df.m4_k / 3.0

    df.to_parquet(out_path)

    print()
    print(
        f"  M1 tempat makan/heksagon: median {df.m1_n.median():.0f}, "
        f"maks {df.m1_n.max()}, nol di {int((df.m1_n == 0).sum())} heksagon"
    )
    print(
        f"  M2 keragaman: terisi {int(df.M2_nilai.notna().sum())}, "
        f"kosong {int(df.M2_nilai.isna().sum())} (tidak ada tempat makan)"
    )
    print(f"  M4 kategori hadir: {dict(df.m4_k.value_counts().sort_index())}")
    print(f"  -> {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
