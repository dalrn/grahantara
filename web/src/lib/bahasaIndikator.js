/** Menerjemahkan nilai indikator menjadi kalimat untuk pembaca umum. */

import { formatNilai } from "./format.js";
import { labelEstimasi } from "./kamus.js";

const SATUAN_JELAS = new Set([
  "m",
  "rute",
  "titik",
  "kategori",
  "Rp/bulan",
  "Rp/porsi",
]);

// Kata sifat per kuintil, mengikuti arti nilai yang disimpan.
const SIFAT = {
  C1_jarak_halte: ["Sangat jauh", "Jauh", "Sedang", "Dekat", "Sangat dekat"],
  C2_rute_unik: [
    "Sangat sedikit",
    "Sedikit",
    "Sedang",
    "Banyak",
    "Sangat banyak",
  ],
  C4_jarak_krl: ["Sangat jauh", "Jauh", "Sedang", "Dekat", "Sangat dekat"],
  A1_harga_kos: ["Sangat mahal", "Mahal", "Sedang", "Murah", "Sangat murah"],
  A2_harga_makan: ["Sangat mahal", "Mahal", "Sedang", "Murah", "Sangat murah"],
  M1_kepadatan_makan: [
    "Sangat sedikit",
    "Sedikit",
    "Sedang",
    "Banyak",
    "Sangat banyak",
  ],
  M2_keragaman: [
    "Sangat seragam",
    "Kurang beragam",
    "Cukup beragam",
    "Beragam",
    "Sangat beragam",
  ],
  M3_keramaian: ["Sangat sepi", "Sepi", "Sedang", "Ramai", "Sangat ramai"],
  M4_layanan_harian: [
    "Sangat terbatas",
    "Terbatas",
    "Cukup",
    "Lengkap",
    "Sangat lengkap",
  ],
  W1_kerapatan_simpang: [
    "Sangat jarang",
    "Jarang",
    "Sedang",
    "Rapat",
    "Sangat rapat",
  ],
  W2_keteduhan: [
    "Sangat gersang",
    "Kurang teduh",
    "Cukup rindang",
    "Rindang",
    "Sangat rindang",
  ],
  W3_penerangan: [
    "Sangat gelap",
    "Gelap",
    "Cukup terang",
    "Terang",
    "Sangat terang",
  ],
  W4_banjir: ["Sangat rawan", "Rawan", "Cukup aman", "Aman", "Sangat aman"],
  W5_tekanan_lalin: [
    "Sangat padat",
    "Padat",
    "Cukup tenang",
    "Tenang",
    "Sangat tenang",
  ],
  W6_integritas_jalur: [
    "Hampir tidak ada",
    "Terputus-putus",
    "Cukup utuh",
    "Relatif utuh",
    "Sangat utuh",
  ],
};

const PEMBANDING = {
  C1_jarak_halte: "dekat ke halte",
  C2_rute_unik: "banyak pilihan rute",
  C4_jarak_krl: "dekat ke stasiun",
  A1_harga_kos: "murah",
  A2_harga_makan: "murah",
  M1_kepadatan_makan: "banyak tempat makan",
  M2_keragaman: "beragam",
  M3_keramaian: "ramai",
  M4_layanan_harian: "lengkap layanannya",
  W1_kerapatan_simpang: "rapat simpangnya",
  W2_keteduhan: "teduh",
  W3_penerangan: "terang",
  W4_banjir: "aman dari genangan",
  W5_tekanan_lalin: "tenang lalu lintasnya",
  W6_integritas_jalur: "baik jalur pejalan kakinya",
};

const ENUM = {
  C3_keterjangkauan_kampus: {
    langsung: {
      label: "Ada rute langsung",
      jelas: "Bisa sampai kampus tanpa berganti kendaraan.",
    },
    satu_transfer: {
      label: "Perlu sekali ganti",
      jelas: "Bisa sampai kampus dengan sekali berganti kendaraan.",
    },
    tidak_terjangkau: {
      label: "Belum terjangkau transit",
      jelas:
        "Tidak ada koridor transit yang sampai ke kampus tujuan dari kawasan ini. Bukan berarti datanya kosong.",
    },
  },
};

const kuintil = (persentil) =>
  Math.max(0, Math.min(4, Math.floor((persentil ?? 0) * 5)));

export function labelKualitatif(kunci, data) {
  if (!data) return null;
  const e = ENUM[kunci]?.[data.nilai];
  if (e) return e.label;
  if (typeof data.persentil !== "number") return null;
  return SIFAT[kunci]?.[kuintil(data.persentil)] ?? null;
}

export function kalimatKonteks(kunci, data) {
  if (!data) return null;
  if (ENUM[kunci]?.[data.nilai]) return ENUM[kunci][data.nilai].jelas;
  if (typeof data.persentil !== "number") return null;
  const kata = PEMBANDING[kunci];
  if (!kata) return null;
  const persen = Math.round(data.persentil * 100);
  // Di bawah median kalimatnya dibalik agar searah dengan label kualitatif.
  if (persen < 50) {
    return `${100 - persen}% kawasan lain lebih ${kata}`;
  }
  return `lebih ${kata} dari ${persen}% kawasan`;
}

export function satuanAbstrak(satuan) {
  if (!satuan) return true;
  return !SATUAN_JELAS.has(satuan);
}

export function barisIndikator(kunci, data) {
  if (!data || data.sumber === "tidak_tersedia" || data.nilai === null) {
    return null;
  }
  const label = labelKualitatif(kunci, data);
  const konteks = kalimatKonteks(kunci, data);
  const abstrak = satuanAbstrak(data.satuan);
  return { label, konteks, abstrak };
}

const SATUAN_HITUNG_AWAM = new Set(["orang/10 menit"]);

function nilaiTeksAwam(data) {
  const nilai = data?.nilai;
  if (typeof nilai === "string") return null;
  const satuan = data?.satuan;
  if (satuanAbstrak(satuan) && !SATUAN_HITUNG_AWAM.has(satuan)) return null;
  const teks = formatNilai(nilai, satuan);
  if (teks === null || teks === undefined) return null;
  if (nilai === 0) return null;
  const angka = Number(
    String(teks)
      .replace(/[^\d,-]/g, "")
      .replace(/\./g, "")
      .replace(",", "."),
  );
  if (Number.isFinite(angka) && angka === 0) return null;
  return teks;
}

/** Muatan indikator untuk model bahasa: label dan peringkat, bukan nilai mentah. */
export function muatanIndikatorAI(kunci, data, nama) {
  const tersedia =
    data && data.sumber !== "tidak_tersedia" && data.nilai !== null;
  const nilaiTeks = tersedia ? nilaiTeksAwam(data) : null;
  return {
    nama,
    label: tersedia ? labelKualitatif(kunci, data) : null,
    persentil:
      tersedia && typeof data.persentil === "number"
        ? Math.round(data.persentil * 100)
        : null,
    tersedia: Boolean(tersedia),
    estimasi:
      Boolean(tersedia) && labelEstimasi(kunci, data.sumber) === "Estimasi",
    ...(nilaiTeks !== null && nilaiTeks !== undefined ? { nilaiTeks } : {}),
  };
}
