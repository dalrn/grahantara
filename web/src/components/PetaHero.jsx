import { useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";

import { GAYA_BASEMAP_MAPID, WARNA_KELAS } from "../config";
import { hitungKuintil, ekspresiWarna } from "../lib/kelas";
import { prepareBasemap } from "../lib/basemap";
import { campusImage } from "../lib/mapSymbols";
import { muatHeksagon } from "../lib/muatHeksagon";
import { TEKS } from "../content/landing.js";

// Harus sama dengan BATAS di PetaHeksagon.
const BATAS = [
  [110.334, -7.837],
  [110.473, -7.643],
];

/** Peta ringkas untuk beranda. onBuka dipanggil saat peta diklik. */
// Animasi masuk hanya sekali per sesi.
let sudahDianimasikan = false;

export default function PetaHero({ onBuka }) {
  const wadah = useRef(null);
  const peta = useRef(null);
  const [siap, setSiap] = useState(false);
  const [gagal, setGagal] = useState(false);
  const [sorot, setSorot] = useState(null);
  const bukaRef = useRef(onBuka);
  bukaRef.current = onBuka;

  useEffect(() => {
    if (!wadah.current || peta.current) return;

    const kunci = import.meta.env.VITE_MAPID_BASEMAP_KEY;
    const { style: gaya } = prepareBasemap(kunci, GAYA_BASEMAP_MAPID);

    const map = new maplibregl.Map({
      container: wadah.current,
      style: gaya,
      bounds: BATAS,
      fitBoundsOptions: { padding: 24, duration: 0 },
      attributionControl: { compact: true },
      pitchWithRotate: false,
      dragRotate: false,
      touchZoomRotate: false,
      pixelRatio: Math.min(window.devicePixelRatio || 1, 2),
      fadeDuration: 0,
    });
    peta.current = map;
    // Dipakai uji Playwright; tidak ikut ke bundel produksi.
    if (import.meta.env.DEV) window.__heroMap = map;
    map.touchZoomRotate.enable({ around: "center" });
    map.touchZoomRotate.disableRotation();

    const controller = new AbortController();
    let dibuang = false;
    let rafId = null;

    const muat = async () => {
      try {
        const data = await muatHeksagon();
        if (dibuang) return;

        // Lepas indikator agar tidak disalin ke sumber peta, dan hitung jarak dari pusat
        // untuk animasi masuk.
        const titik = data.features.map((f) => {
          const c = f.geometry.coordinates[0][0];
          return [c[0], c[1]];
        });
        const pusatX =
          titik.reduce((a, p) => a + p[0], 0) / (titik.length || 1);
        const pusatY =
          titik.reduce((a, p) => a + p[1], 0) / (titik.length || 1);
        let jauhMaks = 0;
        const jarak = titik.map(([x, y]) => {
          const d = Math.hypot(x - pusatX, y - pusatY);
          if (d > jauhMaks) jauhMaks = d;
          return d;
        });

        const ringan = {
          ...data,
          features: data.features.map((f, i) => ({
            type: f.type,
            geometry: f.geometry,
            properties: {
              h3_index: f.properties.h3_index,
              skor: f.properties.skor,
              jauh: jauhMaks > 0 ? jarak[i] / jauhMaks : 0,
            },
          })),
        };
        const ambang = hitungKuintil(
          data.features.map((f) => f.properties.skor),
        );

        map.addSource("heksagon", {
          type: "geojson",
          data: ringan,
          promoteId: "h3_index",
        });
        map.addLayer({
          id: "heksagon-isi",
          type: "fill",
          source: "heksagon",
          paint: {
            "fill-color": ekspresiWarna(ambang, WARNA_KELAS),
            "fill-opacity": 0,
            "fill-opacity-transition": { duration: 0 },
          },
        });
        map.addLayer({
          id: "heksagon-garis",
          type: "line",
          source: "heksagon",
          paint: {
            "line-color": [
              "case",
              ["boolean", ["feature-state", "hover"], false],
              "#ffffff",
              "rgba(255,255,255,0.16)",
            ],
            "line-width": [
              "case",
              ["boolean", ["feature-state", "hover"], false],
              1.6,
              0.35,
            ],
          },
        });

        const rk = await fetch("/data/kampus.geojson", {
          signal: controller.signal,
        });
        if (!rk.ok) throw new Error(`HTTP ${rk.status}`);
        const kampus = await rk.json();
        if (dibuang) return;
        const terpilih = kampus;
        for (const f of terpilih.features) {
          const id = `kampus-${f.properties.nama}`;
          if (!map.hasImage(id)) {
            map.addImage(id, campusImage(f.properties.nama), { pixelRatio: 2 });
          }
        }
        map.addSource("kampus", { type: "geojson", data: terpilih });

        map.addLayer({
          id: "kampus-titik",
          type: "circle",
          source: "kampus",
          paint: {
            "circle-radius": 4,
            "circle-color": "#f6c98a",
            "circle-stroke-width": 1.5,
            "circle-stroke-color": "#7a3b0d",
          },
        });
        map.addLayer({
          id: "titik-kampus",
          type: "symbol",
          source: "kampus",
          layout: {
            "icon-image": ["concat", "kampus-", ["get", "nama"]],
            "icon-anchor": "bottom",
            "icon-offset": ["literal", [0, -4]],
            "icon-allow-overlap": false,
            "icon-ignore-placement": false,
            "icon-padding": 2,
          },
        });

        const opasitasNormal = [
          "case",
          ["boolean", ["feature-state", "hover"], false],
          0.78,
          0.55,
        ];
        const kurangGerak = window.matchMedia(
          "(prefers-reduced-motion: reduce)",
        ).matches;

        if (kurangGerak || sudahDianimasikan) {
          map.setPaintProperty("heksagon-isi", "fill-opacity", opasitasNormal);
          map.setPaintProperty("heksagon-isi", "fill-opacity-transition", {
            duration: 150,
          });
        } else {
          sudahDianimasikan = true;
          const DURASI = 520;
          const mulai = performance.now();
          const langkah = (t) => {
            if (dibuang || !map.getLayer("heksagon-isi")) return;
            const maju = Math.min(1, (t - mulai) / DURASI);
            if (maju >= 1) {
              map.setPaintProperty(
                "heksagon-isi",
                "fill-opacity",
                opasitasNormal,
              );
              map.setPaintProperty("heksagon-isi", "fill-opacity-transition", {
                duration: 150,
              });
              return;
            }
            map.setPaintProperty("heksagon-isi", "fill-opacity", [
              "*",
              opasitasNormal,
              [
                "interpolate",
                ["linear"],
                ["-", maju * 1.35, ["get", "jauh"]],
                0,
                0,
                0.35,
                1,
              ],
            ]);
            rafId = requestAnimationFrame(langkah);
          };
          rafId = requestAnimationFrame(langkah);
        }

        if (!dibuang) setSiap(true);
      } catch (e) {
        if (e?.name === "AbortError" || dibuang) return;
        setGagal(true);
      }
    };

    let hoverId = null;
    const setHover = (id) => {
      if (hoverId === id) return;
      if (hoverId !== null) {
        map.setFeatureState(
          { source: "heksagon", id: hoverId },
          { hover: false },
        );
      }
      hoverId = id;
      if (hoverId !== null) {
        map.setFeatureState(
          { source: "heksagon", id: hoverId },
          { hover: true },
        );
      }
    };

    const onMove = (e) => {
      const f = e.features?.[0];
      if (!f) return;
      setHover(f.id);
      setSorot({
        skor: f.properties.skor,
        h3: f.properties.h3_index,
      });
    };
    const onLeave = () => {
      setHover(null);
      setSorot(null);
    };

    // "load" bisa tidak pernah datang bila permintaan style dibatalkan, jadi tunggu
    // juga "styledata".
    let sudahMuat = false;
    const muatSekali = () => {
      if (sudahMuat || dibuang) return;
      if (!map.getStyle()?.layers?.length) return;
      sudahMuat = true;
      muat();
    };
    muatSekali();
    map.on("load", muatSekali);
    map.on("styledata", muatSekali);
    map.on("mousemove", "heksagon-isi", onMove);
    map.on("mouseleave", "heksagon-isi", onLeave);

    return () => {
      dibuang = true;
      controller.abort();
      if (rafId) cancelAnimationFrame(rafId);
      map.remove();
      peta.current = null;
      if (import.meta.env.DEV && window.__heroMap === map) {
        window.__heroMap = null;
      }
    };
  }, []);

  return (
    <div className={`hero-peta${siap ? " is-siap" : ""}`}>
      <div
        ref={wadah}
        className="hero-peta-kanvas"
        onClick={() => bukaRef.current?.()}
        aria-hidden="true"
      />
      {!siap && !gagal && (
        <div className="hero-peta-memuat" aria-hidden="true" />
      )}
      {gagal && <div className="hero-peta-gagal">{TEKS.peta.gagal}</div>}
      {siap && sorot && (
        <div className="hero-peta-skor" aria-hidden="true">
          <strong>{sorot.skor.toFixed(1)}</strong>
          <span>{TEKS.peta.artiSkor(Math.round(sorot.skor))}</span>
        </div>
      )}
      <button type="button" className="hero-peta-buka" onClick={onBuka}>
        {TEKS.peta.buka}
      </button>
      <div className="hero-legenda">
        <span>{TEKS.peta.legendaRendah}</span>
        <span className="legenda-skala" aria-hidden="true">
          {WARNA_KELAS.map((w) => (
            <span key={w} style={{ background: w }} />
          ))}
        </span>
        <span>{TEKS.peta.legendaTinggi}</span>
      </div>
    </div>
  );
}
