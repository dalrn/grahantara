export const BOBOT_DEFAULT = {
  connectivity: 0.4,
  affordability: 0.25,
  amenity: 0.2,
  walkability: 0.15,
};

export const EPS = 0.01;

export { scoreColors as WARNA_KELAS } from "./design.js";

export const GAYA_BASEMAP_MAPID = "dark-v2.0";

// Salinan dari pipeline/config/weights.yaml. Perbarui keduanya bersamaan.
export const BOBOT_INDIKATOR = {
  C1_jarak_halte: 0.3,
  C2_rute_unik: 0.2,
  C3_keterjangkauan_kampus: 0.4,
  C4_jarak_krl: 0.1,
  A1_harga_kos: 0.6,
  A2_harga_makan: 0.4,
  M1_kepadatan_makan: 0.35,
  M2_keragaman: 0.2,
  M3_keramaian: 0.2,
  M4_layanan_harian: 0.25,
  W1_kerapatan_simpang: 0.15,
  W2_keteduhan: 0.2,
  W3_penerangan: 0.15,
  W4_banjir: 0.15,
  W5_tekanan_lalin: 0.15,
  W6_integritas_jalur: 0.2,
};

// Pengali bobot indikator di dalam satu dimensi, dipilih dari kalimat pengguna.
export const PENEKANAN = {
  makan: {
    M1_kepadatan_makan: 2.5,
    M2_keragaman: 1.5,
    M3_keramaian: 0.5,
    M4_layanan_harian: 0.2,
  },
  layanan: {
    M1_kepadatan_makan: 0.3,
    M2_keragaman: 0.3,
    M4_layanan_harian: 3,
  },
  transit: {
    C1_jarak_halte: 2,
    C2_rute_unik: 1.5,
    C3_keterjangkauan_kampus: 1.5,
    C4_jarak_krl: 0.2,
  },
};

export const DIMENSI_PENEKANAN = {
  makan: "amenity",
  layanan: "amenity",
  transit: "connectivity",
};

// Kategori POI yang ditampilkan lebih dulu untuk tiap penekanan.
export const SOROT_POI = {
  makan: ["makan"],
  layanan: ["apotek", "minimarket", "warung"],
};

/** Kategori tempat yang disebut pengguna -> penekanan indikator. */
export const PENEKANAN_KATEGORI = {
  makan: "makan",
  warung: "layanan",
  minimarket: "layanan",
  apotek: "layanan",
};

// Salinan dari api/_sebaran.js, dibangkitkan oleh scripts/buat_sebaran.mjs.
export const SEBARAN_DIMENSI = {
  connectivity: { median: 41.05, simpanganBaku: 21.75 },
  affordability: { median: 51.71, simpanganBaku: 25.63 },
  amenity: { median: 52.45, simpanganBaku: 23.5 },
  walkability: { median: 50.1, simpanganBaku: 7.56 },
};

// Dalam satuan simpangan baku; harus sama dengan AMBANG di api/_temuan.js.
export const AMBANG_SELISIH = { BESAR: 0.8, SEDANG: 0.3 };
