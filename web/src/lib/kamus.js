// Sumber tunggal label, urutan, dan warna keempat dimensi.
export const DIMENSI_UI = [
  { kunci: "connectivity", label: "Akses transportasi", warna: "#5379a5" },
  { kunci: "affordability", label: "Biaya", warna: "#319b98" },
  { kunci: "amenity", label: "Fasilitas", warna: "#94ca91" },
  { kunci: "walkability", label: "Lingkungan jalan kaki", warna: "#b08fd4" },
];

export const NAMA_DIMENSI = Object.fromEntries(
  DIMENSI_UI.map(({ kunci, label }) => [kunci, label]),
);

const KUNCI_INDIKATOR = {
  connectivity: [
    "C1_jarak_halte",
    "C2_rute_unik",
    "C3_keterjangkauan_kampus",
    "C4_jarak_krl",
  ],
  affordability: ["A1_harga_kos", "A2_harga_makan"],
  amenity: [
    "M1_kepadatan_makan",
    "M2_keragaman",
    "M3_keramaian",
    "M4_layanan_harian",
  ],
  walkability: [
    "W1_kerapatan_simpang",
    "W2_keteduhan",
    "W3_penerangan",
    "W4_banjir",
    "W5_tekanan_lalin",
    "W6_integritas_jalur",
  ],
};

export const KELOMPOK_INDIKATOR = DIMENSI_UI.map(({ kunci, label }) => ({
  dimensi: kunci,
  label,
  kunci: KUNCI_INDIKATOR[kunci],
}));

/** Keterangan titik ukur untuk indikator jarak. */
export const KETERANGAN_UKUR = {
  C1_jarak_halte: "dari titik tengah kawasan",
  C4_jarak_krl: "dari titik tengah kawasan",
  M1_kepadatan_makan: "dalam radius 800 m dari titik tengah",
  M2_keragaman: "dalam radius 800 m dari titik tengah",
  M4_layanan_harian: "dalam radius 800 m dari titik tengah",
};

export const NAMA_INDIKATOR = {
  C1_jarak_halte: "Jarak ke halte terdekat",
  C2_rute_unik: "Jumlah rute unik terjangkau",
  C3_keterjangkauan_kampus: "Keterjangkauan kampus",
  C4_jarak_krl: "Jarak ke stasiun KRL",
  A1_harga_kos: "Harga sewa kos",
  A2_harga_makan: "Harga makan",
  M1_kepadatan_makan: "Kepadatan tempat makan",
  M2_keragaman: "Keragaman kuliner",
  M3_keramaian: "Keramaian kawasan",
  M4_layanan_harian: "Ragam layanan harian",
  W1_kerapatan_simpang: "Kerapatan simpang jalan",
  W2_keteduhan: "Keteduhan jalur",
  W3_penerangan: "Penerangan malam",
  W4_banjir: "Keamanan dari genangan",
  // Nilai yang disimpan adalah `1 - tekanan`: tinggi berarti tenang.
  W5_tekanan_lalin: "Ketenangan lalu lintas",
  W6_integritas_jalur: "Jalur pejalan kaki",
};

// Indikator yang nilainya diisi estimasi pada data versi 1.0. Field `sumber` di
// berkas data tidak mencatatnya.
const STATUS_ESTIMASI = {
  A1_harga_kos: "Sebagian estimasi",
  A2_harga_makan: "Estimasi",
  M2_keragaman: "Sebagian estimasi",
  M3_keramaian: "Estimasi",
  W4_banjir: "Sebagian estimasi",
  W6_integritas_jalur: "Estimasi",
};

/** "Estimasi", "Sebagian estimasi", atau null. */
export function labelEstimasi(kunci, sumber) {
  if (sumber === "model") return "Estimasi";
  return STATUS_ESTIMASI[kunci] ?? null;
}

// viirs dan inarisk hanya muncul pada berkas data lama.
export const LABEL_SUMBER = {
  survei: "Survei lapangan",
  mapid_poi: "MAPID POI",
  mapid: "MAPID",
  osm: "OpenStreetMap",
  sentinel2: "Sentinel-2",
  viirs: "VIIRS",
  inarisk: "InaRISK",
  krl: "Jadwal KRL",
  model: "Estimasi model",
  tidak_tersedia: "Tidak tersedia",
};
