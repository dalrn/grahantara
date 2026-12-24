import { useEffect, useMemo, useRef, useState } from "react";

// Latar jaringan jalan Sleman, dibangkitkan oleh scripts/buat_tekstur_jalan.py.

const RASIO_BAWAAN = 2256 / 1600;

export default function TeksturJalan() {
  const [svg, setSvg] = useState(null);
  const [rasio, setRasio] = useState(RASIO_BAWAAN);
  const [salinan, setSalinan] = useState(1);
  const wadah = useRef(null);

  useEffect(() => {
    let batal = false;
    const controller = new AbortController();
    fetch("/tekstur-jalan.svg", { signal: controller.signal })
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.text();
      })
      .then((t) => {
        if (batal) return;
        const vb = t.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
        if (vb) setRasio(Number(vb[2]) / Number(vb[1]));
        setSvg(t);
      })
      .catch(() => {});
    return () => {
      batal = true;
      controller.abort();
    };
  }, []);

  // Jumlah salinan vertikal agar tekstur mencapai dasar halaman. Hanya bereaksi pada
  // perubahan lebar karena mengurai ulang SVG mahal.
  useEffect(() => {
    if (!svg) return;
    const el = wadah.current;
    if (!el) return;
    const induk = el.parentElement;
    if (!induk) return;
    let lebarTerakhir = 0;
    const hitung = () => {
      const tinggiSatu = induk.clientWidth * rasio;
      if (tinggiSatu <= 0) return;
      setSalinan((lama) => {
        const baru = Math.max(1, Math.ceil(induk.scrollHeight / tinggiSatu));
        return baru === lama ? lama : baru;
      });
    };
    hitung();
    lebarTerakhir = induk.clientWidth;
    const ro = new ResizeObserver(() => {
      if (induk.clientWidth === lebarTerakhir) return;
      lebarTerakhir = induk.clientWidth;
      hitung();
    });
    ro.observe(induk);
    return () => ro.disconnect();
  }, [svg, rasio]);

  // Memo mencegah React mengurai ulang SVG pada tiap render.
  const salinanNode = useMemo(() => {
    if (!svg) return null;
    const html = { __html: svg };
    return Array.from({ length: salinan }, (_, i) => (
      <div
        key={i}
        className="tekstur-salinan"
        style={{ paddingTop: `${rasio * 100}%` }}
        // Aman: isinya artefak build sendiri, bukan masukan pengguna.
        dangerouslySetInnerHTML={html}
      />
    ));
  }, [svg, rasio, salinan]);

  if (!svg) return null;
  return (
    <div className="tekstur-jalan" aria-hidden="true" ref={wadah}>
      {salinanNode}
    </div>
  );
}
