/** Nama desa terdekat, dibaca dari lapisan simbol basemap. */

const LAPISAN_DESA = "place_village_indonesia";
const LAPISAN_KOTA = "place_town_indonesia";

function namaFitur(f) {
  const p = f?.properties ?? {};
  return p.name ?? p["name:latin"] ?? p["name:id"] ?? null;
}

function terdekat(peta, lapisan, koordinat) {
  if (!peta.getLayer(lapisan)) return null;
  let fitur;
  try {
    fitur = peta.queryRenderedFeatures({ layers: [lapisan] });
  } catch {
    return null;
  }
  let terbaik = null;
  let jarakTerbaik = Infinity;
  for (const f of fitur) {
    const c = f.geometry?.coordinates;
    if (!Array.isArray(c) || c.length < 2) continue;
    const nama = namaFitur(f);
    if (!nama) continue;
    const dx = c[0] - koordinat[0];
    const dy = c[1] - koordinat[1];
    const d = dx * dx + dy * dy;
    if (d < jarakTerbaik) {
      jarakTerbaik = d;
      terbaik = nama;
    }
  }
  return terbaik;
}

/** Mengembalikan null bila basemap belum memuat nama tempat. */
export function namaTempatTerdekat(peta, koordinat) {
  if (!peta || !Array.isArray(koordinat) || koordinat.length < 2) return null;
  if (!koordinat.slice(0, 2).every(Number.isFinite)) return null;

  const desa = terdekat(peta, LAPISAN_DESA, koordinat);
  const kota = terdekat(peta, LAPISAN_KOTA, koordinat);

  if (desa && kota && desa !== kota) return `Sekitar ${desa}, ${kota}`;
  if (desa) return `Sekitar ${desa}`;
  if (kota) return `Sekitar ${kota}`;
  return null;
}
