#!/usr/bin/env python3
"""C3: whether the reachable stops actually lead to a campus.

    python pipeline/20_network/04_c3.py [--force]

Graph nodes are (stop, corridor) pairs. Using stops alone would merge corridors
that share a stop and make every campus look directly reachable.

    ride      (s1, 1A) -> (s2, 1A)  cost 0
    transfer  (s, 1A)  -> (s, 4B)   cost 1
    walk      (s1, 1A) -> (s2, 4B)  cost 1

Scores: direct 1.00, one transfer 0.60, otherwise 0.20.

Outputs: data/interim/c3.parquet, data/interim/c3_per_kampus.parquet
"""

import sys
from collections import defaultdict, deque
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import geopandas as gpd
import networkx as nx
import osmnx as ox
import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.geo import CRS_UTM49S
from pipeline.common.paths import hex_index

ORIGIN_M = 800  # hexagon to first stop
TRANSFER_M = 300  # between stops when changing corridor
GATE_M = 1000  # alighting stop to campus gate
# GATE_M is about a 12-minute walk. Instiper's nearest stop is 330 m away in a
# straight line but 918 m on foot.

SKOR = {0: 1.00, 1: 0.60}
SKOR_JAUH = 0.20


def _undirected(G) -> nx.Graph:
    """Undirected view that keeps the shortest parallel edge."""
    U = nx.Graph()
    for u, v, data in G.edges(data=True):
        w = float(data.get("length", 0.0))
        if U.has_edge(u, v):
            if w < U[u][v]["length"]:
                U[u][v]["length"] = w
        else:
            U.add_edge(u, v, length=w)
    return U


def main(force: bool = False) -> int:
    out_path = interim("c3.parquet")
    per_path = interim("c3_per_kampus.parquet")
    if cached(out_path, force) and per_path.exists():
        return 0

    G = ox.project_graph(
        ox.load_graphml(interim("walk_graph.graphml")), to_crs=CRS_UTM49S
    )
    snap = pd.read_parquet(interim("snap.parquet"))
    halte = gpd.read_parquet(interim("halte_rute.parquet")).to_crs(CRS_UTM49S)
    rute = pd.read_parquet(interim("rute.parquet"))

    halte["osm_id"] = halte["osm_id"].astype(str)
    stop_pos = {
        r.osm_id: (r.geometry.x, r.geometry.y) for r in halte.itertuples()
    }

    graf_koridor = nx.Graph()
    stop_corridors = defaultdict(set)

    for _, r in rute.iterrows():
        if not r["stop_ids"]:
            continue
        ref = str(r["ref"] or r["rel_id"])
        seq = [s for s in str(r["stop_ids"]).split(",") if s in stop_pos]
        for s in seq:
            stop_corridors[s].add(ref)
        for a, b in pairwise(seq):
            if a != b:
                graf_koridor.add_edge((a, ref), (b, ref), transfer=0)

    # Transfer at the same stop.
    n_same = 0
    for s, refs in stop_corridors.items():
        refs = sorted(refs)
        for i, ra in enumerate(refs):
            for rb in refs[i + 1 :]:
                graf_koridor.add_edge((s, ra), (s, rb), transfer=1)
                n_same += 1

    # Transfer by walking to a nearby stop on another corridor.
    ids = list(stop_pos)
    pts = gpd.GeoDataFrame(
        {"osm_id": ids},
        geometry=gpd.points_from_xy(
            [stop_pos[i][0] for i in ids], [stop_pos[i][1] for i in ids]
        ),
        crs=CRS_UTM49S,
    )
    joined = gpd.sjoin_nearest(
        pts, pts, how="inner", max_distance=TRANSFER_M, distance_col="d"
    )
    n_walk = 0
    for row in joined.itertuples():
        a, b = row.osm_id_left, row.osm_id_right
        if a == b:
            continue
        for ra in stop_corridors.get(a, ()):
            for rb in stop_corridors.get(b, ()):
                if ra == rb:
                    continue
                if not graf_koridor.has_edge((a, ra), (b, rb)):
                    graf_koridor.add_edge((a, ra), (b, rb), transfer=1)
                    n_walk += 1

    comps = nx.number_connected_components(graf_koridor)
    print(
        f"  graf koridor: {graf_koridor.number_of_nodes()} simpul "
        f"(halte,koridor), {graf_koridor.number_of_edges()} sisi"
    )
    print(
        f"    transfer di halte sama {n_same}, transfer jalan kaki {n_walk}, "
        f"komponen {comps}"
    )

    U = _undirected(G)

    key_to_node = dict(
        zip(
            snap.loc[snap.kind == "halte", "key"],
            snap.loc[snap.kind == "halte", "node"],
            strict=True,
        )
    )
    node_to_stops = defaultdict(list)
    for sid, nd in key_to_node.items():
        node_to_stops[nd].append(sid)

    gates = snap[snap.kind == "gerbang"].copy()
    gates["kampus"] = gates["key"].str.split("|").str[0]
    kampus_list = sorted(gates["kampus"].unique())

    kampus_stops = {k: set() for k in kampus_list}
    for kampus, grp in gates.groupby("kampus"):
        for nd in set(grp["node"]):
            if nd not in U:
                continue
            near = nx.single_source_dijkstra_path_length(
                U, nd, cutoff=GATE_M, weight="length"
            )
            for n in near:
                kampus_stops[kampus].update(node_to_stops.get(n, []))
    for k in kampus_list:
        served = sum(1 for s in kampus_stops[k] if s in stop_corridors)
        print(
            f"    {k:22s} {len(kampus_stops[k]):3d} halte dalam {GATE_M} m "
            f"({served} dilayani koridor)"
        )

    def transfers_to(target_stops):
        """0-1 BFS: ride edges cost 0, transfer edges cost 1."""
        dist = {}
        dq = deque()
        for s in target_stops:
            for ref in stop_corridors.get(s, ()):
                node = (s, ref)
                if node in graf_koridor and node not in dist:
                    dist[node] = 0
                    dq.appendleft(node)
        while dq:
            u = dq.popleft()
            du = dist[u]
            for v, data in graf_koridor[u].items():
                nd = du + data["transfer"]
                if v not in dist or nd < dist[v]:
                    dist[v] = nd
                    if data["transfer"] == 0:
                        dq.appendleft(v)
                    else:
                        dq.append(v)
        return dist

    stop_transfers = {k: transfers_to(kampus_stops[k]) for k in kampus_list}

    hexes = snap[snap.kind == "hexagon"].set_index("key")
    origin_cache = {}

    rows, per_rows = [], []
    for i, h3 in enumerate(hex_index(), 1):
        node = hexes.at[h3, "node"]
        snap_m = float(hexes.at[h3, "snap_m"])
        budget = ORIGIN_M - snap_m
        if budget <= 0:
            origin = []
        else:
            if node not in origin_cache:
                near = nx.single_source_dijkstra_path_length(
                    U, node, cutoff=ORIGIN_M, weight="length"
                )
                origin_cache[node] = [
                    (n, d) for n, d in near.items() if n in node_to_stops
                ]
            origin = [(n, d) for n, d in origin_cache[node] if d <= budget]

        origin_stops = {s for n, _ in origin for s in node_to_stops[n]}
        origin_nodes = [
            (s, ref) for s in origin_stops for ref in stop_corridors.get(s, ())
        ]

        per = {}
        for k in kampus_list:
            td = stop_transfers[k]
            best = min((td[n] for n in origin_nodes if n in td), default=None)
            per[k] = SKOR_JAUH if best is None else SKOR.get(best, SKOR_JAUH)
        rows.append(
            {
                "h3_index": h3,
                "n_halte_asal": len(origin_stops),
                "n_koridor_asal": len({r for _, r in origin_nodes}),
            }
        )
        per_rows.append({"h3_index": h3, **per})
        if i % 500 == 0:
            print(f"    {i}/2134 heksagon")

    per_df = pd.DataFrame(per_rows)
    base = pd.DataFrame(rows)
    # Use the best campus; the per-campus result is stored separately.
    base["C3_nilai"] = per_df[kampus_list].max(axis=1)
    base["C3_kampus_terbaik"] = per_df[kampus_list].idxmax(axis=1)
    base.to_parquet(out_path)
    per_df.to_parquet(per_path)

    print()
    print("  sebaran C3 bawaan (kampus terbaik):")
    for v, lbl in (
        (1.00, "langsung"),
        (0.60, "satu transfer"),
        (0.20, "2+/tidak terjangkau"),
    ):
        n = int((base.C3_nilai == v).sum())
        print(f"    {lbl:22s} {n:5d}  ({100 * n / len(base):5.1f}%)")
    print()
    reach = base.n_halte_asal > 0
    print(
        f"  heksagon dengan >=1 halte dalam {ORIGIN_M} m: {int(reach.sum())}"
    )
    print("  per kampus, dari heksagon yang punya halte:")
    print(
        f"    {'kampus':22s} {'langsung':>9s} "
        f"{'1 transfer':>11s} {'tidak':>8s}"
    )
    for k in kampus_list:
        sub = per_df.loc[reach.values, k]
        d = int((sub == 1.00).sum())
        t = int((sub == 0.60).sum())
        x = int((sub == 0.20).sum())
        print(
            f"    {k:22s} {d:5d} ({100 * d / len(sub):4.1f}%) "
            f"{t:5d} ({100 * t / len(sub):4.1f}%) "
            f"{x:5d}"
        )
    print(f"\n  -> {out_path.name}, {per_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
