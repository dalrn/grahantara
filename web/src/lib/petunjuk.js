/** Mesin petunjuk: dipicu oleh tindakan pengguna, satu per satu. */

// Naikkan versi bila urutan atau makna petunjuk berubah.
const AWALAN_UMUM = "grahantara.petunjuk.";
export const AWALAN = `${AWALAN_UMUM}v2.`;
const KUNCI_STATUS = `${AWALAN}status`;

export const ANGGARAN_TOTAL = 5;
export const MAKS_TAMPIL = 1;

/** `id` dipakai sebagai kunci penyimpanan. Urutan array menentukan prioritas. */
export const PETUNJUK = [
  {
    id: "p1_disarankan",
    jangkar: "peta",
    syarat: (k) => k.petaSiap && k.adaDisarankan && k.jumlahKawasanDibuka === 0,
  },
  {
    id: "p2_banding",
    jangkar: "nav-banding",
    syarat: (k) => k.jumlahKawasanDibuka >= 2 && !k.pernahBanding,
  },
  {
    id: "p3_prioritas",
    jangkar: "tab-prioritas",
    // localStorage dapat gagal di mode privat; perlakukan sebagai pengguna baru.
    syarat: (k) =>
      k.jumlahKawasanDibuka >= 1 && k.bobotBawaan && !k.pernahUbahBobot,
  },
  {
    id: "p4_rute",
    jangkar: "panel-kos",
    syarat: (k) => k.kosDibuka && !k.pernahRute,
  },
  {
    id: "p5_metodologi",
    jangkar: "nav-metodologi",
    syarat: (k) => k.tabRinciDibuka && !k.pernahMetodologi,
  },
];

const kosong = () => ({ tampil: {}, selesai: {}, total: 0, lewati: false });

export function bacaStatus() {
  if (typeof localStorage === "undefined") return kosong();
  try {
    const mentah = localStorage.getItem(KUNCI_STATUS);
    if (!mentah) return kosong();
    const j = JSON.parse(mentah);
    return {
      tampil: j.tampil ?? {},
      selesai: j.selesai ?? {},
      total: j.total ?? 0,
      lewati: Boolean(j.lewati),
    };
  } catch {
    return kosong();
  }
}

function tulisStatus(s) {
  if (typeof localStorage === "undefined") return;
  try {
    localStorage.setItem(KUNCI_STATUS, JSON.stringify(s));
  } catch {
    /* abaikan: lihat alasan di bacaStatus */
  }
}

export function petunjukBerikut(keadaan, status = bacaStatus()) {
  if (status.lewati) return null;
  if (status.total >= ANGGARAN_TOTAL) return null;
  for (const p of PETUNJUK) {
    if (status.selesai[p.id]) continue;
    if ((status.tampil[p.id] ?? 0) >= MAKS_TAMPIL) continue;
    if (p.syarat(keadaan)) return p;
  }
  return null;
}

export function catatTampil(id) {
  const s = bacaStatus();
  s.tampil[id] = (s.tampil[id] ?? 0) + 1;
  s.total += 1;
  tulisStatus(s);
  return s;
}

export function tandaiSelesai(id) {
  const s = bacaStatus();
  s.selesai[id] = true;
  tulisStatus(s);
  return s;
}

export function lewatiSemua() {
  const s = bacaStatus();
  s.lewati = true;
  tulisStatus(s);
  return s;
}

export function resetPetunjuk() {
  if (typeof localStorage === "undefined") return kosong();
  try {
    localStorage.removeItem(KUNCI_STATUS);
    for (let i = localStorage.length - 1; i >= 0; i--) {
      const k = localStorage.key(i);
      if (k && k.startsWith(AWALAN_UMUM)) localStorage.removeItem(k);
    }
  } catch {
    /* abaikan */
  }
  return kosong();
}
