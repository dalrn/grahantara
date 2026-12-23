import { useRef, useState } from "react";

import { DIMENSI_UI } from "../lib/kamus";

export const TOTAL_POIN = 12;
export const KOTAK_PER_DIMENSI = 6;

/** Persentil 5 sampai 95 subskor tiap dimensi. */
const RENTANG = {
  connectivity: {
    buruk: "halte 4,5 km, tanpa rute ke kampus",
    baik: "halte 170 m, 5 rute, ada yang langsung ke kampus",
  },
  affordability: {
    buruk: "Rp 1,4 juta per bulan",
    baik: "Rp 575 ribu per bulan",
  },
  amenity: {
    buruk: "nyaris tidak ada tempat makan",
    baik: "puluhan tempat makan, minimarket, dan laundry",
  },
  walkability: {
    buruk: "jalan gelap, trotoar nyaris tidak ada",
    baik: "jauh lebih terang, lebih teduh, trotoar lebih utuh",
  },
};

/** Alokasi 12 poin ke empat dimensi. `nilai` berbentuk {kunci: jumlahKotak}. */
export default function AlokasiPoin({
  nilai,
  onUbah,
  rentang = true,
  pinjamDariLain = false,
  alokasiBawaan = null,
}) {
  const [kedip, setKedip] = useState(false);
  const kedipTimer = useRef(null);

  const terpakai = DIMENSI_UI.reduce(
    (a, { kunci }) => a + (nilai[kunci] ?? 0),
    0,
  );
  const sisa = TOTAL_POIN - terpakai;

  const kedipkanSisa = () => {
    clearTimeout(kedipTimer.current);
    setKedip(true);
    kedipTimer.current = setTimeout(() => setKedip(false), 450);
  };

  const setelKe = (kunci, target) => {
    const sekarang = nilai[kunci] ?? 0;
    const diminta = Math.max(0, Math.min(KOTAK_PER_DIMENSI, target));
    if (diminta === sekarang) return;

    if (diminta < sekarang) {
      onUbah({ ...nilai, [kunci]: diminta });
      return;
    }
    const butuh = diminta - sekarang;
    if (butuh <= sisa) {
      onUbah({ ...nilai, [kunci]: diminta });
      return;
    }
    // Bila poin habis, ambil kekurangannya dari dimensi terbesar.
    if (pinjamDariLain) {
      const hasil = { ...nilai, [kunci]: diminta };
      let kurang = butuh - sisa;
      const lain = DIMENSI_UI.map((d) => d.kunci)
        .filter((k) => k !== kunci)
        .sort((x, y) => (hasil[y] ?? 0) - (hasil[x] ?? 0));
      for (const k of lain) {
        while (kurang > 0 && (hasil[k] ?? 0) > 0) {
          hasil[k] -= 1;
          kurang -= 1;
        }
        if (kurang === 0) break;
      }
      if (kurang === 0) {
        onUbah(hasil);
        return;
      }
    }
    if (sisa > 0) onUbah({ ...nilai, [kunci]: sekarang + sisa });
    kedipkanSisa();
  };

  const klikKotak = (kunci, indeks) => {
    const sekarang = nilai[kunci] ?? 0;
    // Klik pada kotak terisi terakhir menurunkannya satu.
    if (indeks + 1 === sekarang) setelKe(kunci, sekarang - 1);
    else setelKe(kunci, indeks + 1);
  };

  const padaTombol = (e, kunci) => {
    const sekarang = nilai[kunci] ?? 0;
    if (e.key === "ArrowRight" || e.key === "ArrowUp") {
      e.preventDefault();
      setelKe(kunci, sekarang + 1);
    } else if (e.key === "ArrowLeft" || e.key === "ArrowDown") {
      e.preventDefault();
      setelKe(kunci, sekarang - 1);
    } else if (e.key === "Home") {
      e.preventDefault();
      setelKe(kunci, 0);
    } else if (e.key === "End") {
      e.preventDefault();
      setelKe(kunci, KOTAK_PER_DIMENSI);
    }
  };

  const bagiRata = () => {
    const rata = {};
    for (const { kunci } of DIMENSI_UI) rata[kunci] = TOTAL_POIN / 4;
    onUbah(rata);
  };

  const kePendekatanBawaan = () => {
    if (!alokasiBawaan) return;
    onUbah({ ...alokasiBawaan });
  };

  // Dibagi poin terpakai, bukan total, agar sama dengan bobot efektif.
  const persen = (k) =>
    terpakai > 0 ? Math.round(((nilai[k] ?? 0) / terpakai) * 100) : 0;

  const samaDenganBawaan =
    alokasiBawaan &&
    DIMENSI_UI.every(
      ({ kunci }) => (nilai[kunci] ?? 0) === (alokasiBawaan[kunci] ?? 0),
    );
  const adaNol =
    sisa === 0 && DIMENSI_UI.some(({ kunci }) => (nilai[kunci] ?? 0) === 0);

  return (
    <div className="alokasi">
      <div className="alokasi-kepala">
        <div>
          <span
            className={`alokasi-sisa${kedip ? " is-kedip" : ""}`}
            aria-live="polite"
          >
            {sisa > 0
              ? `${sisa} poin belum dialokasikan`
              : "Semua poin sudah dialokasikan"}
          </span>
        </div>
        <div className="alokasi-pintasan">
          <button type="button" className="alokasi-rata" onClick={bagiRata}>
            Bagi rata
          </button>
          {alokasiBawaan && (
            <button
              type="button"
              className="alokasi-rata"
              onClick={kePendekatanBawaan}
            >
              Mendekati bawaan
            </button>
          )}
        </div>
      </div>

      <div className="alokasi-daftar">
        {DIMENSI_UI.map(({ kunci, label }) => {
          const isi = nilai[kunci] ?? 0;
          const p = persen(kunci);
          return (
            <div key={kunci} className="alokasi-baris">
              <div className="alokasi-judul">
                <span className="alokasi-nama">{label}</span>
                <span className="alokasi-persen">{p}%</span>
              </div>
              <div
                className="alokasi-kotak"
                role="slider"
                tabIndex={0}
                aria-valuenow={isi}
                aria-valuemin={0}
                aria-valuemax={KOTAK_PER_DIMENSI}
                aria-valuetext={`${label}: ${isi} dari ${KOTAK_PER_DIMENSI} poin, ${p} persen`}
                aria-label={label}
                onKeyDown={(e) => padaTombol(e, kunci)}
              >
                {Array.from({ length: KOTAK_PER_DIMENSI }, (_, i) => (
                  <button
                    key={i}
                    type="button"
                    tabIndex={-1}
                    className={`kotak${i < isi ? " is-isi" : ""}`}
                    aria-hidden="true"
                    onClick={() => klikKotak(kunci, i)}
                  />
                ))}
              </div>
              {rentang && (
                <p className="alokasi-rentang">
                  <span>{RENTANG[kunci].buruk}</span>
                  <span className="alokasi-panah" aria-hidden="true">
                    &rarr;
                  </span>
                  <span>{RENTANG[kunci].baik}</span>
                </p>
              )}
            </div>
          );
        })}
      </div>

      {samaDenganBawaan && (
        <p className="alokasi-catatan">
          Alokasi ini mendekati bobot bawaan, jadi peta hampir sama dengan
          tampilan awalnya.
        </p>
      )}
      {adaNol && !samaDenganBawaan && (
        <p className="alokasi-catatan">
          Dimensi yang kamu beri 0 poin tidak ikut dinilai sama sekali.
        </p>
      )}
    </div>
  );
}
