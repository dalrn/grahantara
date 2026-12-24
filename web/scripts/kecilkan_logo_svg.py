"""Shrink the base64 PNGs embedded in the logo SVGs.

    python web/scripts/kecilkan_logo_svg.py [--dari-head]

With --dari-head, the SVGs are read from git HEAD instead of the working tree.
"""

import base64
import io
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "web" / "public"

# Longest side in pixels for each <image>, in order of appearance.
TARGET = {
    "grahantara-wordmark.svg": [160, 590],
    "grahantara-mark.svg": [256],
}

POLA = re.compile(rb"data:image/png;base64,([A-Za-z0-9+/=]+)")


def kecilkan(png: Image.Image, target: int) -> Image.Image:
    lebar, tinggi = png.size
    sisi = max(lebar, tinggi)
    if sisi <= target:
        return png
    skala = target / sisi
    return png.resize(
        (max(1, round(lebar * skala)), max(1, round(tinggi * skala))),
        Image.LANCZOS,
    )


def main() -> None:
    dari_head = "--dari-head" in sys.argv
    for nama, targets in TARGET.items():
        if dari_head:
            data = subprocess.run(
                ["git", "show", f"HEAD:web/public/{nama}"],
                cwd=ROOT,
                capture_output=True,
                check=True,
            ).stdout
        else:
            data = (PUBLIC / nama).read_bytes()
        idx = 0

        def ganti(m: re.Match, nama=nama, targets=targets) -> bytes:
            nonlocal idx
            idx += 1
            asli = base64.b64decode(m.group(1))
            png = Image.open(io.BytesIO(asli))
            png.load()
            mode = png.mode
            ukuran_asal = png.size
            if mode != "RGBA":
                png = png.convert("RGBA")
            hasil = kecilkan(png, targets[idx - 1])
            # Copy without metadata.
            hasil = hasil.copy()
            hasil.info.clear()
            buf = io.BytesIO()
            hasil.save(buf, format="PNG", optimize=True)
            print(
                f"  {nama} image#{idx}: {ukuran_asal} {mode} -> {hasil.size} "
                f"({len(asli) / 1024:.1f} KB -> "
                f"{buf.getbuffer().nbytes / 1024:.1f} KB)"
            )
            return b"data:image/png;base64," + base64.b64encode(buf.getvalue())

        keluaran = POLA.sub(ganti, data)
        (PUBLIC / nama).write_bytes(keluaran)
        print(
            f"{nama}: {len(data) / 1024:.1f} KB -> "
            f"{len(keluaran) / 1024:.1f} KB, "
            f"{idx} image"
        )


if __name__ == "__main__":
    main()
