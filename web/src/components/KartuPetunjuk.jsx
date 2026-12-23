import { motion } from "framer-motion";
import { motionTokens } from "../design";

/** Kartu petunjuk tanpa overlay; peta tetap dapat dipakai. */
export default function KartuPetunjuk({
  judul,
  isi,
  posisi = "tengah-atas",
  onTutup,
  onLewatiSemua,
}) {
  return (
    <motion.div
      className={`kartu-petunjuk kartu-petunjuk--${posisi}`}
      role="status"
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 6 }}
      transition={{ duration: motionTokens.micro, ease: motionTokens.ease }}
    >
      <div className="kartu-petunjuk-kepala">
        <span className="kartu-petunjuk-judul">{judul}</span>
        <button
          type="button"
          onClick={onTutup}
          className="kartu-petunjuk-tutup"
          aria-label="Tutup petunjuk ini"
        >
          ✕
        </button>
      </div>
      <p className="kartu-petunjuk-isi">{isi}</p>
      {onLewatiSemua && (
        <div className="kartu-petunjuk-kaki">
          <button
            type="button"
            className="petunjuk-tombol-utama"
            onClick={onTutup}
          >
            Mengerti
          </button>
          <button
            type="button"
            className="petunjuk-tombol-lewati"
            onClick={onLewatiSemua}
          >
            Lewati semua petunjuk
          </button>
        </div>
      )}
    </motion.div>
  );
}
