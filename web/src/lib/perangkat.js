// Memakai `pointer: coarse`, bukan lebar layar, karena tablet lebar tetap perangkat sentuh.

export function adalahSentuh() {
  if (typeof window === "undefined" || !window.matchMedia) return false;
  return window.matchMedia("(pointer: coarse)").matches;
}

export function pintasJatuhkanPin(sentuh = adalahSentuh()) {
  return sentuh ? "tekan lama di peta" : "klik kanan di peta";
}

export function pintasBandingKos(sentuh = adalahSentuh()) {
  return sentuh ? "tekan lama pin kos" : "Ctrl+klik pin kos";
}
