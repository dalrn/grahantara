#!/usr/bin/env python3
"""Build web/public/data/poi.json, the places listed in the detail panel.

    python web/scripts/buat_poi.py

Uses the same MAPID layers as pipeline/30_indicators/01_amenity.py, grouped by
hexagon so the browser needs a single lookup. Lists places inside the cell,
while M1 and M2 count within 800 m of its centre.

The output contains MAPID data and is not tracked in git.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import h3

AKAR = Path(__file__).resolve().parents[2]
REF = AKAR / "reference" / "mapid"
TUJUAN = AKAR / "web" / "public" / "data" / "poi.json"
HEX_INDEX = AKAR / "reference" / "hex_index.txt"

RES = 9

# Short keys keep the download small.
SUMBER = [
    ("makanan_minuman_2025.geojson", "makan"),
    ("minimarket_2025.geojson", "minimarket"),
    ("apotek_2025.geojson", "apotek"),
    ("toko_kelontong_2025.geojson", "warung"),
]


def rapikan(teks):
    """Title-case MAPID names, which are all capitals."""
    if not isinstance(teks, str):
        return None
    t = " ".join(teks.split())
    if not t:
        return None
    if t != t.upper():
        return t
    return t.title()


def titik(geom):
    """Return (lon, lat), or None."""
    if not geom:
        return None
    g = geom
    if g.get("type") == "MultiPoint" and g.get("coordinates"):
        c = g["coordinates"][0]
    elif g.get("type") == "Point":
        c = g.get("coordinates")
    else:
        return None
    if not isinstance(c, (list, tuple)) or len(c) < 2:
        return None
    try:
        lon, lat = float(c[0]), float(c[1])
    except (TypeError, ValueError):
        return None
    return lon, lat


def main() -> int:
    if not HEX_INDEX.exists():
        print(f"  ! {HEX_INDEX} tidak ada", file=sys.stderr)
        return 1
    sel_studi = {c.strip() for c in HEX_INDEX.read_text().split() if c.strip()}

    per_hex: dict[str, list] = {}
    luar = 0
    rusak = 0
    for berkas, kategori in SUMBER:
        jalur = REF / berkas
        if not jalur.exists():
            print(f"  ! lewati, tidak ada: {berkas}")
            continue
        data = json.loads(jalur.read_text(encoding="utf-8"))
        n = 0
        for f in data.get("features", []):
            p = titik(f.get("geometry"))
            if p is None:
                rusak += 1
                continue
            lon, lat = p
            # h3 takes (lat, lng), the reverse of GeoJSON.
            sel = h3.latlng_to_cell(lat, lon, RES)
            if sel not in sel_studi:
                luar += 1
                continue
            prop = f.get("properties") or {}
            rec = {
                "n": rapikan(prop.get("NAMA")) or "Tanpa nama",
                "k": kategori,
            }
            if kategori == "makan":
                t = rapikan(prop.get("TIPE_2"))
                if t:
                    rec["t"] = t
            alamat = rapikan(prop.get("ALAMAT"))
            if alamat:
                rec["a"] = alamat
            rec["c"] = [round(lon, 5), round(lat, 5)]
            per_hex.setdefault(sel, []).append(rec)
            n += 1
        print(f"  {kategori:11s} {n:5d} titik di wilayah studi  ({berkas})")

    urutan = {"makan": 0, "warung": 1, "minimarket": 2, "apotek": 3}
    for sel in per_hex:
        per_hex[sel].sort(key=lambda r: (urutan.get(r["k"], 9), r["n"]))

    total = sum(len(v) for v in per_hex.values())
    keluaran = {
        "metadata": {
            "catatan": (
                "POI penyusun indikator Fasilitas, dikelompokkan per "
                "heksagon. "
                "Dibuat web/scripts/buat_poi.py dari reference/mapid/. "
                "Berisi titik DI DALAM heksagon; skor M1/M2 memakai radius "
                "800 m dari pusat heksagon, jadi keduanya memang berbeda."
            ),
            "h3_resolution": RES,
            "jumlah_titik": total,
            "jumlah_heksagon": len(per_hex),
        },
        "per_heksagon": per_hex,
    }
    TUJUAN.write_text(
        json.dumps(keluaran, ensure_ascii=False), encoding="utf-8"
    )

    kb = TUJUAN.stat().st_size / 1024
    cacah = Counter(r["k"] for v in per_hex.values() for r in v)
    print()
    print(
        f"  {total} titik di {len(per_hex)} heksagon; "
        f"{luar} di luar wilayah studi, {rusak} geometri rusak"
    )
    print(f"  sebaran kategori: {dict(cacah)}")
    isi = sorted((len(v) for v in per_hex.values()), reverse=True)
    print(f"  titik per heksagon: maks {isi[0]}, median {isi[len(isi) // 2]}")
    print(f"  -> {TUJUAN.relative_to(AKAR)} ({kb:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
