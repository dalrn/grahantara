function kuintil(nilaiArray) {
  const urut = [...nilaiArray].sort((a, b) => a - b);
  const n = urut.length;
  const ambang = [0.2, 0.4, 0.6, 0.8].map((q) => {
    const pos = (n - 1) * q;
    const bawah = Math.floor(pos);
    const atas = Math.ceil(pos);
    if (bawah === atas) return urut[bawah];
    return urut[bawah] + (urut[atas] - urut[bawah]) * (pos - bawah);
  });
  return ambang;
}

// Empat ambang kuintil (P20/P40/P60/P80) dari data.
export function hitungKuintil(nilaiArray) {
  if (!nilaiArray || nilaiArray.length === 0) return null;
  return kuintil(nilaiArray);
}

export function ekspresiWarna(ambang, warna) {
  if (!ambang || ambang.length !== 4) {
    throw new Error("ekspresiWarna butuh tepat 4 ambang batas");
  }
  return [
    "step",
    ["get", "skor"],
    warna[0],
    ambang[0],
    warna[1],
    ambang[1],
    warna[2],
    ambang[2],
    warna[3],
    ambang[3],
    warna[4],
  ];
}

export function labelKelas(ambang, min, maks) {
  const fmt = (v) =>
    v.toLocaleString("id-ID", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    });
  const batas = [min, ...ambang, maks];
  const label = [];
  for (let i = 0; i < 5; i++) {
    label.push(`${fmt(batas[i])} - ${fmt(batas[i + 1])}`);
  }
  return label;
}

const WARNA_TEKS_SKOR = ["#f0736a", "#f0a662", "#f0d45e", "#b5d97a", "#7fc98a"];

/** Warna teks skor, memakai ambang yang sama dengan warna heksagon. */
export function warnaTeksSkor(skor, ambang) {
  if (!Number.isFinite(skor)) return null;
  const batas = ambang ?? [20, 40, 60, 80];
  return WARNA_TEKS_SKOR[batas.filter((t) => skor >= t).length];
}
