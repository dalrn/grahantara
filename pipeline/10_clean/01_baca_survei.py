#!/usr/bin/env python3
"""Read the cleaned survey workbook into typed Parquet tables.

    python pipeline/10_clean/01_baca_survei.py [--force]

Contradictory rows are reported but never altered.

Outputs in data/interim/:
    survei_ruas.parquet     street segments with W6 components
    survei_halte.parquet    stop observations
    survei_ekonomi.parquet  economic points
    survei_kos.parquet      boarding houses
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math

import pandas as pd

from pipeline.common.cache import cached, interim
from pipeline.common.paths import masukan

WORKBOOK = masukan("Hasil_Survei_BERSIH.xlsx")

# W6 component weights, from docs/DATA_DICTIONARY.md.
W6 = {
    "I-1 ketersediaan": 0.25,
    "I-2 lebar": 0.15,
    "I-3 keutuhan": 0.20,
    "I-4 kemulusan": 0.15,
    "I-5 tidak turun": 0.25,
}


# Read from the workbook so that changes there flow through.
def _panduan(xl) -> dict:
    p = xl.parse("Panduan_W6", header=None)
    out = {}
    for _, row in p.iterrows():
        label, val = row.iloc[0], row.iloc[1]
        if isinstance(label, str) and pd.notna(val):
            out[label.strip()] = val
    return out


def _recompute_w6(r: pd.DataFrame, par: dict) -> pd.DataFrame:
    """Recompute I-1..I-5 and W6 with the workbook's own rules.

    Cells edited outside Excel lose their cached formula results.
    """
    std_w = float(par.get("Lebar trotoar standar (m)", 1.5))
    k = float(par.get("Konstanta pemulusan I-4", 3))
    w = {
        "I-1 ketersediaan": float(
            par.get("Bobot I-1 ketersediaan trotoar", 0.25)
        ),
        "I-2 lebar": float(par.get("Bobot I-2 kecukupan lebar", 0.15)),
        "I-3 keutuhan": float(par.get("Bobot I-3 keutuhan trotoar", 0.20)),
        "I-4 kemulusan": float(par.get("Bobot I-4 kemulusan permukaan", 0.15)),
        "I-5 tidak turun": float(
            par.get("Bobot I-5 tidak turun ke jalan", 0.25)
        ),
    }

    def komponen(row):
        tr = row["Trotoar"]
        if pd.isna(tr):
            return [None] * 5
        i1 = 1.0 if tr == "Ada" else (0.5 if tr == "Sebagian" else 0.0)
        kosong = tr == "Tidak ada"
        panjang = row["Panjang ruas (m)"]
        if kosong:
            i2 = i3 = 0.0
            i4 = None  # undefined without a sidewalk
        else:
            lebar = row["Lebar Trotoar (m)"]
            i2 = None if pd.isna(lebar) else min(float(lebar) / std_w, 1.0)
            putus = row["Panjang trotoar terputus (m)"]
            i3 = (
                None
                if pd.isna(putus) or pd.isna(panjang)
                else max(0.0, 1.0 - float(putus) / float(panjang))
            )
            lubang = row["Jumlah lubang atau paving lepas"]
            i4 = (
                None
                if pd.isna(lubang) or pd.isna(panjang)
                else math.exp(-float(lubang) / float(panjang) * 100.0 / k)
            )
        turun = row["Pejalan turun ke jalan"]
        i5 = None if pd.isna(turun) else (1.0 if turun == "Tidak" else 0.0)
        return [i1, i2, i3, i4, i5]

    kolom = list(w)
    hasil = r.apply(komponen, axis=1, result_type="expand")
    hasil.columns = kolom
    for c in kolom:
        r[c] = hasil[c]

    num = sum(w[c] * r[c].fillna(0.0).astype(float) for c in kolom)
    tot = sum(w[c] * r[c].notna().astype(float) for c in kolom)
    r["Bobot terpakai"] = tot.round(2)
    r["W-6 integritas"] = (num / tot.where(tot > 0)).round(4)
    lengkap = (
        r["I-1 ketersediaan"].notna()
        & r["I-2 lebar"].notna()
        & r["I-3 keutuhan"].notna()
        & r["I-5 tidak turun"].notna()
        & (r["I-4 kemulusan"].notna() | r["Trotoar"].eq("Tidak ada"))
    )
    r["W-6 status"] = lengkap.map({True: "Lengkap", False: "Belum lengkap"})
    return r


def _verify_w6(r: pd.DataFrame) -> None:
    """Compare the stored W6 column with a recomputed one."""
    bad = []
    for _, x in r.iterrows():
        num = tot = 0.0
        for c, w in W6.items():
            v = x[c]
            if pd.notna(v):
                num += w * float(v)
                tot += w
        if tot == 0 or pd.isna(x["W-6 integritas"]):
            continue
        if abs(num / tot - float(x["W-6 integritas"])) > 0.02:
            bad.append(x["ID"])
    if bad:
        print(f"  PERINGATAN W-6 tidak cocok pada {len(bad)} ruas: {bad[:6]}")
    else:
        print(
            f"  W-6 terverifikasi: aritmetika cocok pada seluruh {len(r)} ruas"
        )


def _report_anomalies(r: pd.DataFrame) -> None:
    """Report rows that contradict themselves."""
    contra = r[(r["Trotoar"] == "Tidak ada") & (r["Lebar Trotoar (m)"] > 0)]
    if len(contra):
        print(
            f"  ANOMALI {len(contra)} ruas: Trotoar='Tidak ada' tapi lebar>0 "
            f"-> {list(contra['ID'])}"
        )
        print("           lihat docs/SURVEI_ANOMALI.md, dibiarkan apa adanya")

    zero_road = r[r["Lebar Jalan (m)"] == 0]
    if len(zero_road):
        print(
            f"  ANOMALI {len(zero_road)} ruas: Lebar Jalan = 0 m "
            f"-> {list(zero_road['ID'])}"
        )


def main(force: bool = False) -> int:
    outs = {
        n: interim(f"survei_{n}.parquet")
        for n in ("ruas", "halte", "ekonomi", "kos")
    }
    if all(cached(p, force) for p in outs.values()):
        return 0

    if not WORKBOOK.exists():
        raise SystemExit(f"tidak ada: {WORKBOOK}")

    xl = pd.ExcelFile(WORKBOOK)

    ruas = xl.parse("Ruas")
    ruas = _recompute_w6(ruas, _panduan(xl))
    _verify_w6(ruas)
    _report_anomalies(ruas)

    # Without a sidewalk, an empty width or broken length is a true zero.
    tz = ruas["Trotoar"] == "Tidak ada"
    for col in ("Lebar Trotoar (m)", "Panjang trotoar terputus (m)"):
        n = int((tz & ruas[col].isna()).sum())
        if n:
            ruas.loc[tz & ruas[col].isna(), col] = 0.0
            print(
                f"  nol struktural: {n} sel kosong '{col}' -> 0 "
                f"(Trotoar='Tidak ada')"
            )

    ruas["w6_lengkap"] = ruas["W-6 status"].eq("Lengkap")
    ruas.to_parquet(outs["ruas"])
    print(
        f"  ruas    {len(ruas):3d} baris, W-6 lengkap {int(ruas.w6_lengkap.sum())}, "
        f"belum {int((~ruas.w6_lengkap).sum())}"
    )

    halte = xl.parse("Halte")
    halte.to_parquet(outs["halte"])
    teramati = int(halte["Durasi tunggu (detik)"].notna().sum())
    print(
        f"  halte   {len(halte):3d} baris, {teramati} dengan pengamatan waktu"
    )

    eko = xl.parse("Ekonomi")
    kategori = [
        "Warung makan",
        "Kaki Lima",
        "Fotokopi",
        "Laundry",
        "Minimarket",
        "Apotek",
        "Resto",
        "Usaha lain",
    ]
    selisih = (eko[kategori].sum(axis=1) - eko["Total usaha"]).abs()
    if (selisih > 0).any():
        print(
            f"  PERINGATAN Total usaha tidak cocok pada "
            f"{int((selisih > 0).sum())} baris"
        )
    else:
        print(
            f"  ekonomi {len(eko):3d} baris, Total usaha cocok di semua baris"
        )
    eko.to_parquet(outs["ekonomi"])

    kos = xl.parse("Kos")
    # One free-text price was entered as a number; Parquet needs one type.
    kos["Harga (teks asli)"] = kos["Harga (teks asli)"].astype("string")
    berharga = int(kos["Harga median (Rp)"].notna().sum())
    kos.to_parquet(outs["kos"])
    print(
        f"  kos     {len(kos):3d} baris, {berharga} berharga "
        f"(median Rp{kos['Harga median (Rp)'].median():,.0f})"
    )

    print(f"  -> {', '.join(p.name for p in outs.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--force" in sys.argv))
