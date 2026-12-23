import { useEffect, useState } from "react";

import { muatHeksagon } from "../lib/muatHeksagon";

const LEBAR = 132;
const TINGGI = 34;
const KELOMPOK = 22;

/** Histogram subskor per dimensi, dihitung dari hexagons.geojson. */
export default function SebaranDimensi({ dimensi, onCakupan }) {
  const [sebaran, setSebaran] = useState(null);
  const [sorot, setSorot] = useState(null);

  useEffect(() => {
    let batal = false;
    muatHeksagon()
      .then((data) => {
        if (batal) return;
        const hasil = {};
        for (const [kunci] of dimensi) {
          const nilai = [];
          for (const f of data.features) {
            const kosong = f.properties.dimensi_kosong ?? [];
            const daftar = Array.isArray(kosong)
              ? kosong
              : String(kosong)
                  .split(/[,\s[\]"]+/)
                  .filter(Boolean);
            if (daftar.includes(kunci)) continue;
            nilai.push(f.properties.subskor[kunci]);
          }
          const bin = Array.from({ length: KELOMPOK }, () => 0);
          for (const v of nilai) {
            const i = Math.min(KELOMPOK - 1, Math.floor((v / 100) * KELOMPOK));
            bin[i] += 1;
          }
          const puncak = Math.max(...bin, 1);
          hasil[kunci] = { bin, puncak, jumlah: nilai.length };
        }
        setSebaran(hasil);
        const total = data.features.length;
        onCakupan?.(
          dimensi
            .filter(([kunci]) => (hasil[kunci]?.jumlah ?? 0) < total)
            .map(([, nama]) => nama),
        );
      })
      .catch(() => {
        if (!batal) setSebaran(null);
      });
    return () => {
      batal = true;
    };
    // onCakupan berubah tiap render induk, jadi tidak dijadikan dependensi.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dimensi]);

  return (
    <dl className="home-dimensi">
      {dimensi.map(([kunci, nama, jelas]) => {
        const s = sebaran?.[kunci];
        const lebarBatang = LEBAR / KELOMPOK;
        const aktif = sorot?.kunci === kunci ? sorot : null;
        return (
          <div key={kunci}>
            <dt>{nama}</dt>
            <dd>{jelas}</dd>
            <div className="dimensi-sebaran">
              {s ? (
                <div
                  className="sebaran-bingkai"
                  onMouseLeave={() => setSorot(null)}
                >
                  <svg
                    width={LEBAR}
                    height={TINGGI}
                    viewBox={`0 0 ${LEBAR} ${TINGGI}`}
                    role="img"
                    aria-label={`Sebaran subskor ${nama} pada ${s.jumlah.toLocaleString("id-ID")} kawasan`}
                  >
                    {s.bin.map((c, i) => {
                      const t = (c / s.puncak) * (TINGGI - 2);
                      const ini = aktif?.i === i;
                      const tinggiBatang = Math.max(t + (ini ? 3 : 0), 1);
                      return (
                        <rect
                          key={i}
                          className={ini ? "batang is-sorot" : "batang"}
                          x={i * lebarBatang}
                          y={TINGGI - tinggiBatang}
                          width={lebarBatang - 1}
                          height={tinggiBatang}
                          onMouseEnter={() => setSorot({ kunci, i, cacah: c })}
                        />
                      );
                    })}
                  </svg>
                  {aktif && (
                    <span
                      className="sebaran-tip"
                      style={{
                        left: `${((aktif.i + 0.5) / KELOMPOK) * 100}%`,
                      }}
                    >
                      {Math.round((aktif.i / KELOMPOK) * 100)}&ndash;
                      {Math.round(((aktif.i + 1) / KELOMPOK) * 100)} (
                      {aktif.cacah.toLocaleString("id-ID")} kawasan)
                    </span>
                  )}
                </div>
              ) : (
                <span className="sebaran-kosong">&nbsp;</span>
              )}
            </div>
          </div>
        );
      })}
    </dl>
  );
}
