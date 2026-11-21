"""Incorpora a los JSON de resultados las compilaciones repetidas con ``12_repetir_fallos.py``.

Cada fila fallida (``"ok": false``) de ``resultados/compilaciones`` y
``resultados/compilaciones_elide`` que tenga una repetición se sustituye por el
resultado de esa repetición, con la marca ``"repetida": true``. Las carpetas se
procesan en el orden dado, de modo que una pasada posterior sustituye a la
anterior si la fila sigue fallida.

Uso: python scripts/13_fusionar_repeticiones.py <carpeta_pasada> [<carpeta_pasada> ...]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from zxsel.settings import RUNS_DIR, RUNS_ELIDE_DIR


def read_repetitions(folder: Path) -> dict[tuple, dict]:
    rows = {}
    for path in sorted(folder.glob("parte_*.jsonl")):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            rows[(row["circuit"], row["zx"], row["config"])] = row
    return rows


def merge(repetitions: dict[tuple, dict], folders: list[Path]) -> int:
    replaced = 0
    for folder in folders:
        for path in sorted(folder.glob("*.json")):
            result = json.loads(path.read_text())
            modified = False
            for i, row in enumerate(result.get("rows", [])):
                key = (result["circuit"], row["zx"], row["config"])
                if not row.get("ok") and key in repetitions:
                    new = {k: v for k, v in repetitions[key].items() if k not in ("circuit", "wall")}
                    new["repetida"] = True
                    result["rows"][i] = new
                    modified = True
                    replaced += 1
            if modified:
                path.write_text(json.dumps(result))
    return replaced


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("pasadas", type=Path, nargs="+", help="carpetas con los archivos parte_*.jsonl")
    parser.add_argument(
        "--resultados",
        type=Path,
        nargs=2,
        default=[RUNS_DIR, RUNS_ELIDE_DIR],
        metavar=("COMPILACIONES", "COMPILACIONES_ELIDE"),
    )
    args = parser.parse_args()
    for folder in args.pasadas:
        repetitions = read_repetitions(folder)
        replaced = merge(repetitions, args.resultados)
        print(f"{folder}: {replaced} filas sustituidas de {len(repetitions)} repetidas")


if __name__ == "__main__":
    main()
