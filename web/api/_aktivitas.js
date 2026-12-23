// Ringkasan dokumentasi survei per heksagon (cacah dan jenis saja).
import fs from "node:fs";
import path from "node:path";

let cache = null;

function muat() {
  if (cache) return cache;
  try {
    const p = path.join(process.cwd(), "public", "data", "aktivitas.json");
    cache = JSON.parse(fs.readFileSync(p, "utf-8"));
  } catch {
    // Berkas opsional: tanpa itu, temuan bukti lapangan tidak muncul.
    cache = { per_heksagon: {} };
  }
  return cache;
}

export function aktivitasHeksagon(h3Index) {
  const rec = muat().per_heksagon?.[h3Index];
  if (!rec) return null;
  const total = (rec.tempat ?? 0) + (rec.ruas_jalan ?? 0);
  return total > 0 ? { ...rec, total } : null;
}
