#!/usr/bin/env python3
"""C2: number of Trans Jogja corridors within walking distance.

    python pipeline/20_network/03_c2.py [--force]

Counts corridors, not stops: three stops on one corridor offer one journey.

    C2 = 1 - exp(-r / 2), where r is the number of corridors

Output: data/interim/c2.parquet
"""

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S
from pipeline.common.paths import hex_index

RADIUS_M = 400


def main(force: bool = False) -> int:
    out_path = interim("c2.parquet")
    if cached(out_path, force):
        return 0

    G = ox.project_graph(
        ox.load_graphml(interim("walk_graph.graphml")), to_crs=CRS_UTM49S
    )
    snap = pd.read_parquet(interim("snap.parquet"))
    halte = gpd.read_parquet(interim("halte_rute.parquet"))

    # node -> corridors served by its stops
    node_koridor: dict[int, set[str]] = defaultdict(set)
    key_to_node = dict(
        zip(
            snap.loc[snap.kind == "halte", "key"],
            snap.loc[snap.kind == "halte", "node"],
            strict=True,
        )
    )
    for _, r in halte.iterrows():
        if not r["koridor"]:
            continue
        node = key_to_node.get(str(r["osm_id"]))
        if node is not None:
            node_koridor[node].update(r["koridor"].split(","))

    print(f"  {len(node_koridor)} simpul halte membawa koridor diketahui")

    U = nx.Graph()
    for u, v, data in G.edges(data=True):
        w = float(data.get("length", 0.0))
        if U.has_edge(u, v):
            if w < U[u][v]["length"]:
                U[u][v]["length"] = w
        else:
            U.add_edge(u, v, length=w)

    reach: dict[int, set[str]] = defaultdict(set)
    for i, (hn, kor) in enumerate(node_koridor.items(), 1):
        if hn not in U:
            continue
        seen = nx.single_source_dijkstra_path_length(
            U, hn, cutoff=RADIUS_M, weight="length"
        )
        for n in seen:
            reach[n].update(kor)
        if i % 100 == 0:
            print(f"    {i}/{len(node_koridor)} halte diproses")

    hexes = snap[snap.kind == "hexagon"].set_index("key")
    rows = []
    for h3 in hex_index():
        node = hexes.at[h3, "node"]
        snap_m = float(hexes.at[h3, "snap_m"])
        # Beyond this radius the node does not represent the hexagon.
        kor = reach.get(node, set()) if snap_m <= RADIUS_M else set()
        rows.append(
            {
                "h3_index": h3,
                "c2_rute": len(kor),
                "c2_koridor": ",".join(sorted(kor)),
            }
        )

    df = pd.DataFrame(rows)
    df["C2_nilai"] = 1.0 - np.exp(-df["c2_rute"] / 2.0)
    df.to_parquet(out_path)

    print(
        f"  rute unik per heksagon: median {df.c2_rute.median():.0f}, "
        f"maks {df.c2_rute.max()}"
    )
    print(
        f"  heksagon tanpa rute dalam {RADIUS_M} m: {(df.c2_rute == 0).sum()} "
        f"({100 * (df.c2_rute == 0).mean():.1f}%)"
    )
    print(f"  -> {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
