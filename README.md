<div align="center">

<a href="https://grahantara.mapid.io/">
  <img src="docs/gambar/grahantara-logo.png" width="400">
</a>

[![Live](https://img.shields.io/badge/link-grahantara.mapid.io-2f7a5a?style=for-the-badge)](https://grahantara.mapid.io/)
[![MAPID WebGIS Competition](https://img.shields.io/badge/MAPID_WebGIS_Competition-2026-1a4d3a?style=for-the-badge)](https://mapid.co.id)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![MapLibre GL JS](https://img.shields.io/badge/MapLibre_GL_JS-4.7-295DAA?logo=maplibre&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?logo=tailwindcss&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-serverless-000000?logo=vercel&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![OSMnx](https://img.shields.io/badge/OSMnx-2.1-7EBC6F)
![OSRM](https://img.shields.io/badge/OSRM-routing-7a7a7a)
![NetworkX](https://img.shields.io/badge/NetworkX-3.6-2C5985)

<br>

**Memilih tempat tinggal itu keputusan mobilitas.**

</div>

Grahantara menilai kelayakan kawasan hunian untuk mahasiswa di sabuk kampus
Sleman, DIY dari segi akses mobilitas tanpa kendaraan pribadi, biaya hidup,
fasilitas sekitar, dan kenyamanan berjalan kaki.

![Grahantara](docs/gambar/hero.png)
<sub>
Dibuat oleh tim <code>cinajawabatak</code> untuk MAPID WebGIS Competition 2026, tema <i>Maps That Think! Mass Transportation Edition</i>.
</sub>

---

## Daftar Isi

- [Tentang Grahantara](#tentang-grahantara)
- [Cara pakai](#cara-pakai)
- [Fungsi AI](#fungsi-ai)
- [Arsitektur](#arsitektur)
- [Struktur repositori](#struktur-repositori)
- [Menjalankan secara lokal](#menjalankan-secara-lokal)
- [Data MAPID](#data-mapid)
- [Tim](#tim)
- [Lisensi](#lisensi)

---

## Tentang Grahantara

Wilayah studi dibagi menjadi **2.134 heksagon H3 resolusi 9**. Tiap heksagon
dinilai dengan **16 indikator** dalam **4 dimensi**.

| Dimensi | Bobot bawaan | Indikator |
|---|---|---|
| Akses transportasi | 40 | jarak halte, rute unik, keterjangkauan kampus, jarak stasiun KRL |
| Biaya | 25 | harga sewa kos, harga makan |
| Fasilitas | 20 | kepadatan tempat makan, keragaman kuliner, keramaian, layanan harian |
| Lingkungan jalan kaki | 15 | kerapatan simpang, keteduhan, penerangan, keamanan genangan, ketenangan lalu lintas, jalur pejalan kaki |

Tiap indikator dinilai dengan peringkat persentil terhadap seluruh heksagon
wilayah studi. Bobot antardimensi bisa
digeser pengguna, sedangkan bobot antarindikator tetap.

Sebagian nilai indikator adalah estimasi, terutama harga sewa, harga makan, dan
keramaian. Rinciannya ada di [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

### Rumus skor

```
D    = himpunan dimensi yang punya data pada heksagon itu
W    = jumlah bobot dimensi di dalam D
skor = 100 × ∏ atas d, dengan D adalah (subskor_d/100 + 0,01)^(bobot_d / W)
```

Rata-ratanya geometrik, sehingga satu dimensi yang rendah akan menjatuhkan skor totalnya.

Penjelasan lengkapnya ada di halaman Metodologi dalam Grahantara, juga di
[`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

---

## Cara pakai

### 1. Mulai dari beranda

![Beranda](docs/gambar/01-beranda.png)

Tulis kebutuhanmu dengan kalimat biasa. Misalnya "maba UGM, budget sekitar 800
ribu, pengennya deket halte soalnya belum bawa motor". AI akan menerjemahkannya
menjadi kampus tujuan, anggaran, dan empat bobot dimensi. Atau langsung saja
jelajahi petanya tanpa memilih, dengan bobot bawaan.

### 2. Periksa hasil bacaannya

![Prioritas](docs/gambar/02-prioritas.png)

Sebelum masuk ke peta, kamu bisa lihat dulu pemahaman AI terhadap maksudmu.
Kampus tujuan, anggaran per bulan, dan dua hal yang paling kamu pentingkan.
Ubah kalau ada yang meleset.

Pilihan dibatasi dua karena skor memakai bobot relatif. Kalau semuanya dipilih,
hasilnya sama dengan tidak memilih apa pun.

### 3. Baca petanya

![Peta](docs/gambar/03-peta.png)

Hijau berarti skornya tinggi, merah berarti rendah. Panel kiri berisi
legenda, pengatur prioritas, dan pilihan lapisan: halte, kos, kampus, dan stasiun
KRL.

### 4. Klik salah satu heksagon

![Panel kawasan](docs/gambar/04-panel.png)

Panel kanan akan terbuka. Ada skor totalnya, bobot yang sedang kamu pakai, dan
penjelasan dari AI berisi dua kekuatan dan satu kelemahan kawasan itu.

Tab **Rincian skor** memuat empat subskor dimensi beserta 16 indikator
pembentuknya. Indikator tanpa data ditulis "tidak tersedia", dan indikator yang
nilainya diperkirakan ditandai "Estimasi" atau "Sebagian estimasi".

### 5. Ajukan pertanyaan lanjutan

![Tanya lanjutan](docs/gambar/06-tanya.png)

Kolom tanya di bawah penjelasan bisa dipakai berkali-kali, dan jawabannya
mengikuti percakapan sebelumnya. Contohnya alasan di balik skor, jarak ke halte,
atau alasan rumusnya memakai rata-rata geometrik.

Bila datanya tidak ada, AI diminta menjawab demikian.

### 6. Bandingkan dua kawasan

![Bandingkan](docs/gambar/07-banding.png)

Dua kawasan dapat dibandingkan berdampingan. Arah perbandingannya dihitung di
server, jadi AI hanya merangkai kalimat dan tidak menentukan sendiri mana yang
lebih unggul.

Kalau salah satu kawasan datanya kosong di dimensi tertentu, dimensi itu ditandai
"tidak dapat dibandingkan".

---

## Fungsi AI

Ada empat fungsi AI di antarmuka.

| | Fungsi | Masukan | Keluaran |
|---|---|---|---|
| AI-1 | Penerjemah kebutuhan | kalimat bebas pengguna | kampus, anggaran, empat bobot |
| AI-2 | Penjelas skor | nilai dan peringkat kawasan terpilih | dua kekuatan, satu kelemahan |
| AI-2b | Tanya lanjutan | riwayat percakapan dan data kawasan | jawaban percakapan, banyak giliran |
| AI-4 | Pembanding kawasan | komponen dua kawasan | arah perbandingan tiap dimensi |

Model bahasa tidak menghitung skor dan tidak menerima data mentah. Masukannya
adalah hasil hitungan yang sudah tampil di layar, sehingga jawabannya bisa dicek
di panel yang sama.

Tiap endpoint AI punya jalur cadangan deterministik. Kalau layanan bahasa tidak
merespons, antarmuka menampilkan jawaban bertanda "Dijawab tanpa AI".

## Arsitektur

Analisis berat dikerjakan offline sebelum deploy, dan hasilnya dibekukan sebagai
GeoJSON statis. Tidak ada basis data maupun server aplikasi. Panggilan server
hanya menuju serverless function yang menjadi proksi model bahasa dan routing.

```mermaid
flowchart TB
    subgraph offline["Fase 1 (offline, sekali sebelum deploy)"]
        direction TB
        sumber["MAPID - OSM - Sentinel-2 - VIIRS - survei lapangan"]
        pipa["pipeline Python<br/>GeoPandas - OSMnx - NetworkX - H3 - GEE"]
        geo["web/public/data/hexagons.geojson"]
        skema["contracts/hexagon.schema.json"]
        sumber --> pipa --> geo
        skema -. kontrak .-> geo
    end

    subgraph runtime["Fase 2 (runtime)"]
        direction TB
        cdn["CDN"]
        basemap["MAPID MAPS"]
        fn["Serverless function"]
        browser["Browser<br/>React - MapLibre GL JS"]
        cdn -- "GeoJSON statis" --> browser
        basemap -- "basemap" --> browser
        fn -- "proxy LLM dan OSRM" --> browser
    end

    geo --> cdn
```

## Struktur repositori

```
pipeline/      analisis spasial offline, bernomor sesuai urutan jalan
  00_ingest/     unduh dan bersihkan sumber
  10_clean/      baca survei, geocode kos
  20_network/    graf jalan, indikator berbasis jaringan (C1 sampai C4, W1)
  30_indicators/ indikator sisanya (M1, W2 sampai W6, A1)
  40_score/      skor akhir dan lapisan titik
  common/        utilitas bersama
  config/        bobot
  tests/         uji indikator dan validasi skema
contracts/     skema GeoJSON, kontrak antara pipeline dan frontend
reference/     masukan hasil kurasi tangan yang dilacak git
docs/          metodologi dan kamus data
web/           frontend WebGIS
  src/           komponen React, pustaka, konten
  api/           serverless function
  public/data/   GeoJSON hasil pipeline
```

## Menjalankan secara lokal

### Frontend

```bash
cd web
npm install
npm run dev        # frontend plus endpoint /api/*
npm run build
npm run lint
npm run test:temuan    # uji lapisan temuan AI
npm run test:petunjuk  # uji mesin petunjuk
```

`vite.config.js` memasang middleware yang menjalankan handler `api/` yang sama
seperti di produksi, jadi endpoint `/api/*` ikut hidup saat `npm run dev`.

Salin `web/.env.example` menjadi `web/.env` lalu isi kuncinya. Tanpa
`DEEPSEEK_API_KEY`, endpoint AI menjawab lewat jalur cadangan.

Daftar tempat di panel kawasan memerlukan `web/public/data/poi.json`, yang tidak
disertakan karena berisi data MAPID. Berkas itu dibuat dengan
`python web/scripts/buat_poi.py`.

### Pipeline

```bash
pip install -r pipeline/requirements.txt
cp .env.example .env          # diisi kuncinya
earthengine authenticate      # sekali saja, untuk W2
python pipeline/run_all.py
```

Daftar kunci yang dibutuhkan ada di [`pipeline/README.md`](pipeline/README.md).

## Data MAPID

Enam layer MAPID yang dipakai pipeline **tidak ada di repo ini**. Ketentuan
kompetisi melarang penyebaran data mentah MAPID di luar kompetisi.

| Layer | Dipakai untuk |
|---|---|
| Makanan dan Minuman 2025 | M1, M2 |
| Toko Kelontong 2025 | M4 |
| Apotek 2025 | M4 |
| Minimarket 2025 | M4 |
| Bahaya Banjir | W4 |
| Nighttime Light 2023 | W3 |

Keenamnya diekspor manual dari antarmuka MAPID, bukan lewat API, karena
`get_layer` dibatasi 200 fitur, sedangkan satu layer bisa berisi ribuan.
Simpan hasil ekspornya sebagai GeoJSON di `data/raw/mapid/`. Kolom `TIPE_1`,
`TIPE_2`, `TIPE_3` wajib dipertahankan karena menjadi kategori untuk M2.
Masukan lain yang perlu disiapkan ada di [`data/README.md`](data/README.md).

Tanpa berkas-berkas itu, M1, M2, M4, W3, dan W4 tidak bisa dihitung ulang.

## Tim

`cinajawabatak`

| | Anggota |
|---|---|
| Bernardinus Adhika Bramaksatra | Project Manager, QC, QA |
| Andalan Raihad Nobelim | rancangan survei, analisis spasial, pipeline, scoring, UI/UX |
| Devon Rama Wikunanda | frontend WebGIS, serverless function, integrasi AI |
| Gerardus Theo Putra Sitinjak | UI/UX, QC, QA |

## Lisensi

Kode dirilis dengan lisensi [MIT](LICENSE). Lisensi ini tidak mencakup data MAPID.

## Perangkat analisis

Analisis spasial memakai QGIS, Python (GeoPandas, OSMnx, NetworkX, H3), dan
Google Earth Engine. Basemap dari MAPID MAPS.
