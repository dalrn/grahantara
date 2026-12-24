import { useEffect, useRef, useState } from "react";

import { DIMENSI_UI } from "../lib/kamus";
import AlokasiPoin, { TOTAL_POIN } from "./AlokasiPoin";

// Konversi antara bobot 0-100 di App dan alokasi 12 poin di panel ini.
function bobotKeAlokasi(bobot) {
  const total = DIMENSI_UI.reduce((a, { kunci }) => a + (bobot[kunci] ?? 0), 0);
  const hasil = {};
  if (total <= 0) {
    for (const { kunci } of DIMENSI_UI) hasil[kunci] = 0;
    return hasil;
  }
  let terpakai = 0;
  for (const { kunci } of DIMENSI_UI) {
    hasil[kunci] = Math.min(
      6,
      Math.round(((bobot[kunci] ?? 0) / total) * TOTAL_POIN),
    );
    terpakai += hasil[kunci];
  }
  // Bebankan selisih pembulatan ke dimensi terbesar.
  let beda = TOTAL_POIN - terpakai;
  const urut = DIMENSI_UI.map((d) => d.kunci).sort(
    (x, y) => (bobot[y] ?? 0) - (bobot[x] ?? 0),
  );
  for (const k of urut) {
    if (beda === 0) break;
    const naik = beda > 0 ? 1 : -1;
    const calon = hasil[k] + naik;
    if (calon < 0 || calon > 6) continue;
    hasil[k] = calon;
    beda -= naik;
  }
  return hasil;
}

export default function PanelBobot({
  bobot,
  bobotBawaan,
  onBobotBerubah,
  onKembalikanBawaan,
}) {
  const bedaDariBawaan = DIMENSI_UI.some(
    ({ kunci }) =>
      Math.abs((bobot[kunci] ?? 0) - (bobotBawaan[kunci] ?? 0)) > 0.5,
  );

  const alokasiBawaan = bobotKeAlokasi(bobotBawaan);

  // Disimpan sebagai state karena konversi balik dari bobot kehilangan presisi.
  const [alokasi, setAlokasi] = useState(() => bobotKeAlokasi(bobot));

  // Ikuti perubahan bobot yang datang dari luar panel.
  const bobotTerakhir = useRef(bobot);
  useEffect(() => {
    const berubahDariLuar = DIMENSI_UI.some(
      ({ kunci }) =>
        (bobot[kunci] ?? 0) !== (bobotTerakhir.current[kunci] ?? 0),
    );
    if (berubahDariLuar) {
      bobotTerakhir.current = bobot;
      setAlokasi(bobotKeAlokasi(bobot));
    }
  }, [bobot]);

  // Tidak dibulatkan agar proporsinya sama dengan panel kawasan.
  const ubahAlokasi = (baru) => {
    setAlokasi(baru);
    const bobotBaru = {};
    for (const { kunci } of DIMENSI_UI) {
      bobotBaru[kunci] = ((baru[kunci] ?? 0) / TOTAL_POIN) * 100;
    }
    bobotTerakhir.current = bobotBaru;
    onBobotBerubah(bobotBaru);
  };

  return (
    <div className="weight-panel">
      <AlokasiPoin
        nilai={alokasi}
        onUbah={ubahAlokasi}
        rentang={false}
        pinjamDariLain
        alokasiBawaan={alokasiBawaan}
      />
      <button
        onClick={onKembalikanBawaan}
        className="mt-3 w-full rounded bg-white/10 px-2 py-1.5 text-xs text-slate-200 hover:bg-white/20"
      >
        Kembalikan bawaan
      </button>
      {bedaDariBawaan && (
        <div className="mt-2 text-xs leading-snug text-slate-500">
          Peta menampilkan skor dengan bobot pilihan Anda, bukan skor bawaan.
        </div>
      )}
    </div>
  );
}
