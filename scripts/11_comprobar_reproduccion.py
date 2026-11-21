"""Vuelve a compilar algunos circuitos y compara el resultado con los archivos guardados.

Ejecuta ``02_ejecutar_circuito.py`` (y, con ``--elide``,
``03_ejecutar_elide.py``) sobre los circuitos indicados en una carpeta
temporal y compara cada fila con la guardada en ``resultados/``. Se comparan
todas las mediciones (número de CNOT, profundidad, puertas no Clifford,
resultado de la verificación...) salvo los tiempos y la clave interna de la
caché (``post_key``, un resumen del texto OpenQASM del circuito tras init, que
puede ser distinto entre equipos aunque las mediciones coincidan). Las filas que han
fallado en alguna de las dos ejecuciones (por ejemplo, por tiempo) se cuentan
aparte, porque dependen de la velocidad del equipo.

Escribe ``resultados/comprobaciones/reproduccion.csv``, con una fila por circuito, y
``reproduccion_diferencias.csv``, con cada medición distinta (valor guardado y valor nuevo).

Uso: python scripts/11_comprobar_reproduccion.py <circuito> [<circuito> ...] [--elide]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

from zxsel.settings import CHECKS_DIR, ROOT, RUNS_DIR, RUNS_ELIDE_DIR

VOLATILE = {"sec", "init_sec", "post_sec", "total_sec", "verify_sec", "post_key", "repetida"}


def strip(value):
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def compare(new: dict, stored: dict) -> tuple[dict, list[dict]]:
    """Resumen de la comparación y lista de diferencias (una por campo distinto)."""
    rows_new = {(r["zx"], r["config"]): r for r in new.get("rows", [])}
    rows_old = {(r["zx"], r["config"]): r for r in stored.get("rows", [])}
    both_ok = [k for k in rows_old if rows_old[k].get("ok") and rows_new.get(k, {}).get("ok")]
    differences = []
    for option, config in both_ok:
        a, b = strip(rows_new[(option, config)]), strip(rows_old[(option, config)])
        differences += [
            {
                "circuit": stored["circuit"],
                "where": f"{option}/{config}",
                "field": f,
                "stored": b.get(f),
                "new": a.get(f),
            }
            for f in sorted(set(a) | set(b))
            if a.get(f) != b.get(f)
        ]
    differing_rows = {d["where"] for d in differences}
    for section in ("zx", "refs"):
        for name in sorted(set(stored.get(section, {})) | set(new.get(section, {}))):
            a, b = strip(new.get(section, {}).get(name, {})), strip(stored.get(section, {}).get(name, {}))
            differences += [
                {
                    "circuit": stored["circuit"],
                    "where": f"{section}.{name}",
                    "field": f,
                    "stored": b.get(f),
                    "new": a.get(f),
                }
                for f in sorted(set(a) | set(b))
                if a.get(f) != b.get(f)
            ]
    summary = {
        "rows": len(rows_old),
        "compared": len(both_ok),
        "different": len(differing_rows),
        "failed_in_one_or_both": len(rows_old) - len(both_ok),
        "zx_and_refs_identical": not any(d["where"].startswith(("zx.", "refs.")) for d in differences),
    }
    return summary, differences


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("circuits", nargs="+")
    parser.add_argument("--elide", action="store_true", help="comprueba también las opciones E0, E1 y E2")
    parser.add_argument("--salida", type=Path, default=CHECKS_DIR / "reproduccion.csv")
    args = parser.parse_args()

    programs = [("Z", "02_ejecutar_circuito.py", RUNS_DIR)]
    if args.elide:
        programs.append(("E", "03_ejecutar_elide.py", RUNS_ELIDE_DIR))
    records, differences = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for circuit in args.circuits:
            for space, program, stored_dir in programs:
                subprocess.run(
                    [sys.executable, "-W", "ignore", str(ROOT / "scripts" / program), circuit, "--salida", tmp],
                    check=True,
                    stderr=subprocess.DEVNULL,
                )
                new = json.loads((Path(tmp) / f"{circuit}.json").read_text())
                stored = json.loads((stored_dir / f"{circuit}.json").read_text())
                summary, found = compare(new, stored)
                records.append({"circuit": circuit, "options": space, **summary})
                differences += found
                print(records[-1], *found, sep="\n", flush=True)
    table = pd.DataFrame(records)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.salida, index=False)
    pd.DataFrame(differences, columns=["circuit", "where", "field", "stored", "new"]).to_csv(
        args.salida.with_name(args.salida.stem + "_diferencias.csv"), index=False
    )
    print(
        f"Filas comparadas: {table['compared'].sum()}; con alguna diferencia: {table['different'].sum()}; "
        f"etapa ZX y referencias idénticas en {int(table['zx_and_refs_identical'].sum())} de {len(table)}"
    )


if __name__ == "__main__":
    main()
