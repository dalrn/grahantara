// Skala skor dari rendah ke tinggi. Kontras tiap warna >= 3:1 terhadap basemap gelap.
export const scoreColors = [
  "#c2352c",
  "#e58b3c",
  "#f0d45e",
  "#9bcf5f",
  "#46a35a",
];

// Token warna halaman, diturunkan dari scoreColors dan lolos WCAG AA di latar terang.
export const uiColors = {
  aksen: "#285d33",
  aksenPekat: "#20492a",
  tinta: "#1d2a21",
  angkaKawasan: "#e0685e",
  angkaKampus: "#f0d45e",
  angkaIndikator: "#7fc98a",
};

// Warna pembeda A dan B, di luar skala skor agar tidak terbaca sebagai nilai.
export const bandingColors = {
  a: "#38bdf8",
  b: "#e857b8",
};

export const motionTokens = {
  micro: 0.2,
  panel: 0.3,
  ease: [0.22, 1, 0.36, 1],
};

// Gaya garis rute, dipakai bersama oleh peta dan panel rute.
export const ruteColors = {
  bus: "#38bdf8",
  jalan: "#facc15",
  casing: "#0b1b16",
};
