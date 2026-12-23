#!/usr/bin/env python3
"""W3: night-time lighting, from the MAPID nighttime light layer.

    python pipeline/30_indicators/03_w3_penerangan.py [--force]

    W3 = log(1 + radiance), weighted by area

A proxy for perceived safety after dark, not a measure of street lamps.

Output: data/interim/w3.parquet
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import numpy as np
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S, CRS_WGS84, hex_polygons
from pipeline.common.paths import hex_index, masukan

LAYER = masukan("nighttime_light_2023.geojson")

# DN class -> midpoint of its radiance range (nW/sr/cm2). Class 5 is
# open-ended. Only the order matters after percentile ranking.
RADIANS = {
    1: 1.5,
    2: 4.0,
    3: 7.5,
    4: 15.0,
    5: 30.0,
}


def main(force: bool = False) -> int:
    out_path = interim("w3.parquet")
    if cached(out_path, force):
        return 0

    cells = hex_index()
    cahaya = gpd.read_file(LAYER)
    if cahaya.crs is None:
        cahaya = cahaya.set_crs(CRS_WGS84)
    cahaya = cahaya.to_crs(CRS_UTM49S)

    tak_dikenal = set(cahaya["DN"].dropna().unique()) - set(RADIANS)
    if tak_dikenal:
        raise SystemExit(f"kelas DN tidak dikenal: {tak_dikenal}")
    cahaya["radians"] = cahaya["DN"].map(RADIANS)
    cahaya = cahaya[cahaya.radians.notna()][["DN", "radians", "geometry"]]
    print(f"  poligon cahaya {len(cahaya)}")
    print(f"    sebaran DN: {dict(cahaya['DN'].value_counts().sort_index())}")

    heks = hex_polygons(cells, metric=True)
    potong = gpd.overlay(heks, cahaya, how="intersection", keep_geom_type=True)
    potong["luas"] = potong.geometry.area
    potong["tertimbang"] = potong["radians"] * potong["luas"]
    agg = potong.groupby("h3_index").agg(
        bobot=("tertimbang", "sum"), luas=("luas", "sum")
    )
    agg["radians"] = agg.bobot / agg.luas

    df = pd.DataFrame({"h3_index": cells})
    df["w3_radians"] = df.h3_index.map(agg["radians"])
    df["W3_nilai"] = np.log1p(df["w3_radians"])

    df.to_parquet(out_path)

    ada = df.w3_radians.notna()
    print(f"  heksagon terpetakan: {int(ada.sum())} ({100 * ada.mean():.1f}%)")
    print(f"  tidak terpetakan -> tidak_tersedia: {int((~ada).sum())}")
    if ada.any():
        s = df.loc[ada, "w3_radians"]
        print(
            f"  radians: min {s.min():.1f}, median {s.median():.1f}, "
            f"maks {s.max():.1f}"
        )
    print(f"  -> {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
