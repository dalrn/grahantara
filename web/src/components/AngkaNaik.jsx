import { useEffect, useRef, useState } from "react";

// Animasi hanya sekali per sesi.
const sudahJalan = new Set();

export default function AngkaNaik({ nilai, id }) {
  const [tampil, setTampil] = useState(() =>
    sudahJalan.has(id) ? nilai : null,
  );
  const ref = useRef(null);

  useEffect(() => {
    if (!Number.isFinite(nilai)) return;

    const kurangGerak = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    if (kurangGerak || sudahJalan.has(id)) {
      sudahJalan.add(id);
      setTampil(nilai);
      return;
    }

    const el = ref.current;
    if (!el) return;

    let raf = null;
    let batal = false;
    const io = new IntersectionObserver(
      (entri) => {
        if (!entri[0]?.isIntersecting || sudahJalan.has(id)) return;
        sudahJalan.add(id);
        io.disconnect();
        const DURASI = 1000;
        const mulai = performance.now();
        const langkah = (t) => {
          if (batal) return;
          const maju = Math.min(1, (t - mulai) / DURASI);
          const e = 1 - Math.pow(1 - maju, 3);
          setTampil(Math.round(nilai * e));
          if (maju < 1) raf = requestAnimationFrame(langkah);
        };
        raf = requestAnimationFrame(langkah);
      },
      { threshold: 0.4 },
    );
    io.observe(el);

    return () => {
      batal = true;
      if (raf) cancelAnimationFrame(raf);
      io.disconnect();
    };
  }, [nilai, id]);

  return <strong ref={ref}>{(tampil ?? 0).toLocaleString("id-ID")}</strong>;
}
