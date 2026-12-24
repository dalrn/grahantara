#!/usr/bin/env python3
"""Estimate coordinates for the surveyed kos from their road names.

    python pipeline/10_clean/02_geocode_kos.py [--force]

The survey recorded only the area (`Kawasan`), so position is recovered from
OSM road names, in order of reliability:

    1. a road named in the kos record
    2. the road of the linked survey segment
    3. the centroid of other located kos in the same area

Matching is fuzzy because names are handwritten. `presisi` records which tier
was used.

Output: data/interim/kos_geocoded.parquet
"""

import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import osmnx as ox
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S, CRS_WGS84

AMBANG = 0.72  # minimum similarity to accept a road-name match

# Generic words in Indonesian road names.
STOP = {
    "jl",
    "jln",
    "jalan",
    "gg",
    "gang",
    "raya",
    "km",
    "no",
    "depan",
    "persis",
    "arah",
    "sebaliknya",
    "dalam",
    "sisi",
    "barat",
    "timur",
    "utara",
    "selatan",
    "kos",
    "kost",
    "putra",
    "putri",
    "exclusive",
    "eksklusif",
    "exsklusif",
}


def normalise(s: str) -> str:
    """Lowercase, strip accents and punctuation, and drop generic road words.

    Also reads "JI." (capital I) as "Jl.".
    """
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("JI.", "Jl.").replace("Ji.", "Jl.")
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    kata = [w for w in s.split() if w and w not in STOP]
    return " ".join(kata)


def ekstrak_jalan(teks: str) -> str:
    """Return the road named in a kos record, or "" if there is none."""
    if not isinstance(teks, str):
        return ""
    m = re.search(
        r"\b(jl\.?|jln\.?|jalan|gg\.?|gang)\s*\.?\s*([^,()]+)",
        teks,
        flags=re.IGNORECASE,
    )
    return f"{m.group(1)} {m.group(2)}".strip() if m else ""


def mirip(a: str, b: str) -> float:
    """Similarity in [0, 1], rewarding shared distinctive tokens."""
    if not a or not b:
        return 0.0
    ta, tb = set(a.split()), set(b.split())
    if not ta or not tb:
        return 0.0
    jaccard = len(ta & tb) / len(ta | tb)
    urutan = SequenceMatcher(None, a, b).ratio()
    return max(jaccard, urutan)


def _osm_roads() -> gpd.GeoDataFrame:
    """One row per named road, dissolved, in metric CRS."""
    G = ox.load_graphml(interim("walk_graph.graphml"))
    e = ox.graph_to_gdfs(G, nodes=False, edges=True).to_crs(CRS_UTM49S)
    e = e[e["name"].notna()].copy()
    # A way may carry several names.
    e["name"] = e["name"].apply(lambda n: n if isinstance(n, list) else [n])
    e = e.explode("name")
    e["kunci"] = e["name"].apply(normalise)
    e = e[e.kunci != ""]
    jalan = e.dissolve(by="kunci", aggfunc={"name": "first"}).reset_index()
    return jalan


def cari_jalan(teks: str, jalan: gpd.GeoDataFrame):
    """Best fuzzy match as (row, score), or (None, 0)."""
    kunci = normalise(teks)
    if not kunci:
        return None, 0.0
    skor = jalan["kunci"].apply(lambda k: mirip(kunci, k))
    i = skor.idxmax()
    return (
        (jalan.loc[i], float(skor[i]))
        if skor[i] >= AMBANG
        else (None, float(skor[i]))
    )


def main(force: bool = False) -> int:
    out_path = interim("kos_geocoded.parquet")
    if cached(out_path, force):
        return 0

    kos = pd.read_parquet(interim("survei_kos.parquet"))
    ruas = pd.read_parquet(interim("survei_ruas.parquet"))
    ruas_nama = dict(zip(ruas["ID"], ruas["Nama ruas"], strict=True))

    jalan = _osm_roads()
    print(f"  gazetteer OSM: {len(jalan):,} jalan bernama")

    baris = []
    for _, k in kos.iterrows():
        nama = k["Nama atau alamat kos"]
        rid = k["ID ruas terkait"]

        # Tier 1: only text after a road marker; whole names match by chance.
        hit, skor, tier, dari = None, 0.0, None, None
        jalan_di_nama = ekstrak_jalan(nama)
        if jalan_di_nama:
            hit, skor = cari_jalan(jalan_di_nama, jalan)
            tier, dari = "nama_kos", jalan_di_nama

        # Tier 2: the road of the linked survey segment.
        if hit is None and isinstance(rid, str) and rid in ruas_nama:
            hit, skor = cari_jalan(ruas_nama[rid], jalan)
            tier, dari = "ruas_terkait", f"{rid}: {ruas_nama[rid]}"

        if hit is not None:
            titik = hit.geometry.centroid
            baris.append(
                {
                    "ID": k["ID"],
                    "Kawasan": k["Kawasan"],
                    "x": titik.x,
                    "y": titik.y,
                    "presisi": tier,
                    "skor_cocok": round(skor, 3),
                    "sumber_koordinat": hit["name"],
                    "dicocokkan_dari": dari,
                }
            )
        else:
            baris.append(
                {
                    "ID": k["ID"],
                    "Kawasan": k["Kawasan"],
                    "x": None,
                    "y": None,
                    "presisi": "gagal",
                    "skor_cocok": round(skor, 3),
                    "sumber_koordinat": None,
                    "dicocokkan_dari": dari,
                }
            )

    df = pd.DataFrame(baris)

    # Tier 3: centroid of located kos in the same area.
    ok = df.x.notna()
    pusat = df[ok].groupby("Kawasan")[["x", "y"]].mean()
    for i in df.index[~ok]:
        kw = df.at[i, "Kawasan"]
        if kw in pusat.index:
            df.at[i, "x"] = pusat.at[kw, "x"]
            df.at[i, "y"] = pusat.at[kw, "y"]
            df.at[i, "presisi"] = "pusat_kawasan"
            df.at[i, "sumber_koordinat"] = f"rata-rata kos lain di {kw}"

    gdf = gpd.GeoDataFrame(
        df, geometry=gpd.points_from_xy(df.x, df.y), crs=CRS_UTM49S
    ).to_crs(CRS_WGS84)
    gdf["lon"] = gdf.geometry.x
    gdf["lat"] = gdf.geometry.y
    gdf.drop(columns="geometry").to_parquet(out_path)

    print()
    print("  hasil per tingkat presisi:")
    for t, n in df.presisi.value_counts().items():
        print(f"    {t:16s} {n:3d}")
    berharga = kos["Harga median (Rp)"].notna().values
    punya = df.x.notna().values
    print(
        f"  kos berharga dan berkoordinat: "
        f"{int((berharga & punya).sum())} dari "
        f"{int(berharga.sum())}"
    )
    print(f"  -> {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
