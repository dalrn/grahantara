"""Canonical paths and reference data.

reference/hex_index.txt is frozen: the frontend joins on its h3_index values.
"""

from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]

DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
REFERENCE = ROOT / "reference"
WEB_DATA = ROOT / "web" / "public" / "data"

JUMLAH_HEKSAGON = 2134


@lru_cache(maxsize=1)
def hex_index() -> list[str]:
    """The 2,134 canonical H3 resolution 9 cells, sorted."""
    cells = (
        REFERENCE.joinpath("hex_index.txt").read_text(encoding="utf-8").split()
    )
    if len(cells) != JUMLAH_HEKSAGON:
        raise ValueError(
            f"expected {JUMLAH_HEKSAGON} cells, found {len(cells)}"
        )
    return cells


@lru_cache(maxsize=1)
def study_area():
    """Dissolved study-area boundary (EPSG:4326)."""
    import json
    from shapely.geometry import shape

    fc = json.loads(
        REFERENCE.joinpath("study_area.geojson").read_text(encoding="utf-8")
    )
    return shape(fc["features"][0]["geometry"])


@lru_cache(maxsize=1)
def load_weights() -> dict:
    """Weights from pipeline/config/weights.yaml."""
    return yaml.safe_load(
        ROOT.joinpath("pipeline", "config", "weights.yaml").read_text(
            encoding="utf-8"
        )
    )


def ensure_dirs() -> None:
    for d in (DATA_RAW, DATA_INTERIM, DATA_PROCESSED):
        d.mkdir(parents=True, exist_ok=True)


def masukan(nama: str, subfolder: str = "mapid") -> Path:
    """Locate a pipeline input, preferring reference/ over data/raw/.

    The MAPID layers are not distributed with this repository.
    """
    for dasar in (
        REFERENCE / subfolder,
        REFERENCE,
        DATA_RAW / subfolder,
        DATA_RAW,
        DATA_PROCESSED,
    ):
        calon = dasar / nama
        if calon.exists():
            return calon
    raise SystemExit(
        f"masukan tidak ditemukan: {nama}\n"
        f"  dicari di: reference/{subfolder}/, reference/, "
        f"data/raw/{subfolder}/, data/raw/, data/processed/\n"
        f"  lihat docs/MAPID_UNDUH.md"
    )
