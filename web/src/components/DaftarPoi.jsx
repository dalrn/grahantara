import { useEffect, useState } from "react";

/** Daftar tempat di dalam satu heksagon. Berkasnya dimuat sekali, saat panel dibuka. */

let cachePoi = null;
let sedangMuat = null;

function muatPoi() {
  if (cachePoi) return Promise.resolve(cachePoi);
  if (sedangMuat) return sedangMuat;
  sedangMuat = fetch("/data/poi.json")
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .then((j) => {
      cachePoi = j;
      return j;
    })
    .finally(() => {
      sedangMuat = null;
    });
  return sedangMuat;
}

const LABEL = {
  makan: "Tempat makan",
  warung: "Warung kelontong",
  minimarket: "Minimarket",
  apotek: "Apotek",
};
const URUTAN = ["makan", "warung", "minimarket", "apotek"];

/** `sorot` berisi kategori yang dicari pengguna dan selalu tampil lebih dulu. */
export default function DaftarPoi({ h3Index, sorot = [], jumlahRadius }) {
  const [data, setData] = useState(cachePoi);
  const [galat, setGalat] = useState(false);
  const [semua, setSemua] = useState(false);

  useEffect(() => {
    setSemua(false);
  }, [h3Index]);

  useEffect(() => {
    if (cachePoi) return;
    let batal = false;
    muatPoi()
      .then((j) => !batal && setData(j))
      .catch(() => !batal && setGalat(true));
    return () => {
      batal = true;
    };
  }, []);

  if (galat) {
    return (
      <p className="poi-catatan">Daftar tempat makan tidak dapat dimuat.</p>
    );
  }
  if (!data) {
    return <p className="poi-catatan">Memuat daftar tempat...</p>;
  }

  const daftar = data.per_heksagon?.[h3Index] ?? [];
  if (!daftar.length) {
    return (
      <p className="poi-catatan">
        Tidak ada tempat makan atau layanan harian yang tercatat di dalam
        kawasan ini. Skor Fasilitas tetap bisa tinggi bila banyak tempat berada
        tepat di luar batasnya.
      </p>
    );
  }

  const perKategori = {};
  for (const r of daftar) (perKategori[r.k] ??= []).push(r);

  const disorot = sorot.filter((k) => perKategori[k]?.length);
  const tidakAda = sorot.filter((k) => !perKategori[k]?.length);
  const urut = disorot.length
    ? [
        ...daftar.filter((r) => disorot.includes(r.k)),
        ...daftar.filter((r) => !disorot.includes(r.k)),
      ]
    : daftar;

  const BATAS = 5;
  const batasEfektif = disorot.length
    ? Math.max(BATAS, daftar.filter((r) => disorot.includes(r.k)).length)
    : BATAS;
  const tampil = semua ? urut : urut.slice(0, batasEfektif);

  return (
    <div className="poi-daftar">
      <div className="poi-ringkas">
        {URUTAN.filter((k) => perKategori[k]?.length).map((k) => (
          <span
            key={k}
            className={`poi-lencana${disorot.includes(k) ? " is-sorot" : ""}`}
          >
            {perKategori[k].length} {LABEL[k].toLowerCase()}
          </span>
        ))}
      </div>
      {disorot.length > 0 && (
        <p className="poi-catatan poi-catatan--sorot">
          {disorot.map((k) => LABEL[k].toLowerCase()).join(" dan ")} ditampilkan
          lebih dulu sesuai yang kamu cari.
        </p>
      )}
      {tidakAda.length > 0 && (
        <p className="poi-catatan poi-catatan--nihil">
          Tidak ada {tidakAda.map((k) => LABEL[k].toLowerCase()).join(" dan ")}{" "}
          yang tercatat di dalam kawasan ini.
        </p>
      )}
      <ul>
        {tampil.map((r, i) => (
          <li key={`${r.n}-${i}`}>
            <span
              className={`poi-titik poi-titik--${r.k}`}
              aria-hidden="true"
            />
            <span className="poi-isi">
              <span className="poi-nama">{r.n}</span>
              <span className="poi-jenis">{r.t ?? LABEL[r.k]}</span>
              {r.a && <span className="poi-alamat">{r.a}</span>}
            </span>
          </li>
        ))}
      </ul>
      {daftar.length > batasEfektif && (
        <button
          type="button"
          className="poi-lainnya"
          onClick={() => setSemua((v) => !v)}
        >
          {semua
            ? "Tampilkan lebih sedikit"
            : `Tampilkan ${daftar.length - batasEfektif} tempat lainnya`}
        </button>
      )}
      {!perKategori.makan?.length &&
        Number.isFinite(jumlahRadius) &&
        jumlahRadius > 0 && (
          <p className="poi-catatan poi-catatan--sorot">
            Tidak ada tempat makan di dalam batas kawasan ini, tetapi ada{" "}
            {Math.round(jumlahRadius)} dalam radius 800 m dari pusatnya, itulah
            yang dihitung skor Kepadatan tempat makan.
          </p>
        )}
      <p className="poi-catatan">
        Daftar ini memuat tempat di dalam kawasan. Skor Fasilitas menghitung
        semua tempat dalam radius 800 m dari pusat kawasan, termasuk yang tepat
        di luar batasnya.
      </p>
    </div>
  );
}
