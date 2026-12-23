// Salinan dari src/lib/kamus.js karena api/ tidak dapat mengimpor dari src/.
// Perbarui keduanya bersamaan.
export const NAMA_DIMENSI = {
  connectivity: "Akses transportasi",
  affordability: "Biaya",
  amenity: "Fasilitas",
  walkability: "Lingkungan jalan kaki",
};

export const KELOMPOK_NAMA = {
  connectivity: [
    "Jarak ke halte terdekat",
    "Jumlah rute unik terjangkau",
    "Keterjangkauan kampus",
    "Jarak ke stasiun KRL",
  ],
  affordability: ["Harga sewa kos", "Harga makan"],
  amenity: [
    "Kepadatan tempat makan",
    "Keragaman kuliner",
    "Keramaian kawasan",
    "Ragam layanan harian",
  ],
  walkability: [
    "Kerapatan simpang jalan",
    "Keteduhan jalur",
    "Penerangan malam",
    "Keamanan dari genangan",
    "Ketenangan lalu lintas",
    "Jalur pejalan kaki",
  ],
};

// Salinan bobot indikator dari pipeline/config/weights.yaml.
export const BOBOT_INDIKATOR_NAMA = {
  "Jarak ke halte terdekat": 0.3,
  "Jumlah rute unik terjangkau": 0.2,
  "Keterjangkauan kampus": 0.4,
  "Jarak ke stasiun KRL": 0.1,
  "Harga sewa kos": 0.6,
  "Harga makan": 0.4,
  "Kepadatan tempat makan": 0.35,
  "Keragaman kuliner": 0.2,
  "Keramaian kawasan": 0.2,
  "Ragam layanan harian": 0.25,
  "Kerapatan simpang jalan": 0.15,
  "Keteduhan jalur": 0.2,
  "Penerangan malam": 0.15,
  "Keamanan dari genangan": 0.15,
  "Ketenangan lalu lintas": 0.15,
  "Jalur pejalan kaki": 0.2,
};
