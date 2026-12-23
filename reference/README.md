# reference/

Masukan pipeline hasil kurasi tim. Berbeda dari `data/`, folder ini dilacak git.

## `hex_index.txt`

2.134 sel H3 resolusi 9 dalam wilayah studi, satu per baris. Daftar ini dibekukan
karena menjadi kunci penggabungan dengan frontend. Jangan dibangkitkan ulang.

## `study_area.geojson`

Gabungan seluruh heksagon menjadi satu poligon batas, seluas 213,19 km². Untuk
graf jalan, perluas dulu batasnya sekitar 2 km agar heksagon di tepi tidak tampak
terputus.

## `kampus_gerbang_10.geojson`

219 titik gerbang di 10 kampus, dari simpul OSM bertanda `barrier=gate` atau
`entrance=yes`. Dipakai untuk C3.

| Kampus | Gerbang |
|---|---|
| UGM | 106 |
| UNY | 56 |
| UII Kaliurang | 15 |
| UIN Sunan Kalijaga | 8 |
| UPN Veteran | 8 |
| STIE YKPN | 7 |
| Instiper | 6 |
| AMIKOM | 5 |
| Atma Jaya Babarsari | 4 |
| Sanata Dharma III | 4 |

Dua simpul di batas UGM dan UNY muncul dua kali karena melayani kedua kampus.
Hapus duplikat berdasarkan `(osm_node, kampus)`, bukan `osm_node` saja.

## `kampus_gerbang_103.geojson`

Versi awal dengan 103 gerbang di 9 kampus. Disimpan sebagai arsip dan tidak
dipakai pipeline.

## Data yang tidak disertakan

Layer MAPID dan hasil survei tidak ada di repo. Daftarnya ada di
[`data/README.md`](../data/README.md).
