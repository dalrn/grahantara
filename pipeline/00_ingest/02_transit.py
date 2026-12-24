#!/usr/bin/env python3
"""Download bus stops, Trans Jogja routes and rail stations from OSM.

    python pipeline/00_ingest/02_transit.py [--force]

Outputs in data/interim/ (EPSG:4326):
    halte.parquet        bus stops and platforms inside the study area
    rute.parquet         route relations with their ordered stop list
    krl_stasiun.parquet  rail stations
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import osmnx as ox
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S, CRS_WGS84
from pipeline.common.paths import study_area

# Routes extend past the study area, so query a wider box.
BUFFER_M = 8000


def _buffered_area(m: int):
    return (
        gpd.GeoSeries([study_area()], crs=CRS_WGS84)
        .to_crs(CRS_UTM49S)
        .buffer(m)
        .to_crs(CRS_WGS84)
        .iloc[0]
    )


OVERPASS_URLS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
# Overpass answers 406 to requests without a User-Agent.
UA = {"User-Agent": "grahantara-pipeline/0.1 (MAPID WebGIS competition)"}


def _overpass(query: str, tries: int = 3) -> dict:
    """POST to Overpass, retrying across mirrors on transient errors."""
    import time

    import requests

    last = None
    for attempt in range(tries):
        for url in OVERPASS_URLS:
            try:
                r = requests.post(
                    url, data={"data": query}, headers=UA, timeout=300
                )
                if r.status_code == 200:
                    return r.json()
                last = f"{url}: HTTP {r.status_code}"
            except Exception as e:  # noqa: BLE001
                last = f"{url}: {e}"
        if attempt < tries - 1:
            time.sleep(4 * (attempt + 1))
    raise SystemExit(
        f"Overpass gagal setelah {tries} percobaan. Terakhir: {last}"
    )


def _flatten_index(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Flatten the (element, id) index of OSMnx 2.x to a plain osm_id."""
    flat = gdf.reset_index()
    id_col = next(
        (c for c in ("id", "osmid", "osm_id") if c in flat.columns), None
    )
    el_col = next(
        (c for c in ("element", "element_type") if c in flat.columns), None
    )
    if id_col:
        flat["osm_id"] = flat[id_col].astype(str)
        if el_col is not None:
            flat["osm_type"] = flat[el_col].astype(str)
        flat = flat.drop(
            columns=[c for c in (id_col, el_col) if c and c != "osm_id"]
        )
    return flat


def ingest_halte(force: bool) -> None:
    out = interim("halte.parquet")
    if cached(out, force):
        return
    area = _buffered_area(2000)
    tags = {
        "highway": "bus_stop",
        "public_transport": ["platform", "stop_position"],
    }
    gdf = ox.features_from_polygon(area, tags)
    gdf = gdf[gdf.geometry.notna()].copy()
    gdf["geometry"] = gdf.geometry.centroid  # platforms are sometimes ways
    keep = [
        c
        for c in (
            "name",
            "highway",
            "public_transport",
            "network",
            "operator",
            "shelter",
            "bench",
        )
        if c in gdf.columns
    ]
    gdf = _flatten_index(gdf[keep + ["geometry"]])
    gdf.to_parquet(out)
    named = gdf["name"].notna().sum() if "name" in gdf.columns else 0
    print(
        f"  halte        {len(gdf):5d} titik ({named} bernama) -> {out.name}"
    )


def ingest_rute(force: bool) -> None:
    """Fetch route relations with their ordered stop sequence.

    Queries Overpass directly because OSMnx drops relations whose geometry it
    cannot assemble.
    """
    out = interim("rute.parquet")
    if cached(out, force):
        return

    minx, miny, maxx, maxy = _buffered_area(BUFFER_M).bounds

    # Tags first, then members in small batches: one large query times out.
    head = _overpass(f"""
    [out:json][timeout:180];
    relation["type"="route"]["route"="bus"]({miny},{minx},{maxy},{maxx});
    out tags;
    """)
    ids = [e["id"] for e in head.get("elements", [])]
    print(f"    {len(ids)} relasi ditemukan, mengambil anggota per batch...")

    els = []
    ukuran_batch = 5
    for i in range(0, len(ids), ukuran_batch):
        chunk = ids[i : i + ukuran_batch]
        body = _overpass(f"""
        [out:json][timeout:180];
        relation(id:{",".join(str(x) for x in chunk)});
        out body;
        """)
        els.extend(body.get("elements", []))

    rows = []
    for el in els:
        tags = el.get("tags", {})
        # A stop is often mapped twice (role=stop and role=platform). Dedupe
        # while keeping the travel order.
        seen = set()
        stops = []
        for m in el.get("members", []):
            if m.get("type") != "node":
                continue
            if not m.get("role", "").startswith(
                ("stop", "platform", "bus_stop")
            ):
                continue
            ref = m["ref"]
            if ref not in seen:
                seen.add(ref)
                stops.append(ref)
        rows.append(
            {
                "rel_id": str(el["id"]),
                "ref": tags.get("ref"),
                "name": tags.get("name"),
                "network": tags.get("network"),
                "operator": tags.get("operator"),
                "from": tags.get("from"),
                "to": tags.get("to"),
                "n_stop": len(stops),
                "stop_ids": ",".join(str(s) for s in stops),
            }
        )

    df = pd.DataFrame(rows)
    df.to_parquet(out)
    tj = (
        df["network"]
        .astype(str)
        .str.contains("Trans Jogja", case=False, na=False)
        .sum()
    )
    tgm = (
        df["network"]
        .astype(str)
        .str.contains("Trans Gadjah", case=False, na=False)
        .sum()
    )
    print(f"  rute         {len(df):5d} relasi -> {out.name}")
    print(
        f"    Trans Jogja {tj}, Trans Gadjah Mada {tgm}, "
        f"median {int(df['n_stop'].median())} halte per rute"
    )
    kosong = (df["n_stop"] == 0).sum()
    if kosong:
        print(f"    PERINGATAN {kosong} relasi tanpa anggota halte")


def ingest_krl(force: bool) -> None:
    out = interim("krl_stasiun.parquet")
    if cached(out, force):
        return
    area = _buffered_area(15000)  # the nearest station may be outside
    gdf = ox.features_from_polygon(area, {"railway": ["station", "halt"]})
    gdf = gdf[gdf.geometry.notna()].copy()
    gdf["geometry"] = gdf.geometry.centroid
    keep = [
        c
        for c in ("name", "railway", "operator", "network", "usage")
        if c in gdf.columns
    ]
    gdf = gdf[keep + ["geometry"]].reset_index(drop=True)
    gdf.to_parquet(out)
    names = ", ".join(
        sorted(str(n) for n in gdf.get("name", pd.Series()).dropna().unique())[
            :12
        ]
    )
    print(f"  krl_stasiun  {len(gdf):5d} stasiun -> {out.name}")
    print(f"    {names}")


def main(force: bool = False) -> int:
    ingest_halte(force)
    ingest_rute(force)
    ingest_krl(force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
