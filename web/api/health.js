export default function handler(req, res) {
  if (req.method !== "GET") {
    res.status(405).json({ galat: "metode tidak didukung" });
    return;
  }
  res.status(200).json({ status: "ok", waktu: new Date().toISOString() });
}
