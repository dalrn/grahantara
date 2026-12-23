// Pemuat bersama hexagons.geojson. Hasilnya dibagi semua pemanggil, jadi jangan dimutasi.

let promise = null;

export function muatHeksagon() {
  if (!promise) {
    promise = fetch("/data/hexagons.geojson")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .catch((e) => {
        // Jangan simpan kegagalan agar panggilan berikutnya dapat mencoba lagi.
        promise = null;
        throw e;
      });
  }
  return promise;
}
