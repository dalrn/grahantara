# data/

Isi folder ini tidak dilacak git, kecuali berkas ini.

| Folder | Isi |
|---|---|
| `raw/` | Data asli dari sumber, tidak pernah diedit |
| `interim/` | Hasil antara (Parquet) |
| `processed/` | Keluaran akhir, disalin ke `web/public/data/` |

## Masukan yang harus disiapkan

Berkas berikut tidak disertakan di repo karena berisi data MAPID atau survei.

| Berkas | Dipakai oleh |
|---|---|
| `raw/Hasil_Survei_BERSIH.xlsx` | `10_clean/01_baca_survei.py` |
| `raw/kos_koordinat.csv` (kolom `ID`, `lat`, `lon`, `presisi`) | A1 dan lapisan kos |
| `raw/mapid/makanan_minuman_2025.geojson` | M1, M2 |
| `raw/mapid/toko_kelontong_2025.geojson` | M4 |
| `raw/mapid/apotek_2025.geojson` | M4 |
| `raw/mapid/minimarket_2025.geojson` | M4 |
| `raw/mapid/bahaya_banjir.geojson` | W4 |
| `raw/mapid/nighttime_light_2023.geojson` | W3 |

Layer MAPID diekspor manual dari antarmuka MAPID, karena `get_layer` dibatasi
200 fitur.
