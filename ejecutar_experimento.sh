#!/usr/bin/env bash
# Ejecuta el experimento completo desde el principio: selección de circuitos y compilación
# de las 372 opciones de los 373 circuitos (del orden de 78 horas de procesamiento en total,
# dos circuitos a la vez). Las compilaciones ya hechas no se repiten, de modo que el programa
# se puede interrumpir y volver a lanzar. Después se ejecuta reproducir_resultados.sh.
# PROCESOS fija cuántos circuitos se procesan a la vez (por defecto, 2) y LIMITE_CIRCUITO el tiempo
# máximo de cada programa por circuito, en segundos (por defecto, 10800: tres horas).
set -euo pipefail
cd "$(dirname "$0")"
export PROCESOS="${PROCESOS:-2}"
export LIMITE_CIRCUITO="${LIMITE_CIRCUITO:-10800}"
mkdir -p resultados/compilaciones resultados/compilaciones_elide resultados/registros

python -W ignore scripts/01_seleccionar_circuitos.py

run_circuit() {
  c="$1"
  [ -f "resultados/compilaciones/$c.json" ] || \
    timeout "$LIMITE_CIRCUITO" python -W ignore scripts/02_ejecutar_circuito.py "$c" 2> "resultados/registros/$c.log"
  [ -f "resultados/compilaciones_elide/$c.json" ] || \
    timeout "$LIMITE_CIRCUITO" python -W ignore scripts/03_ejecutar_elide.py "$c" 2> "resultados/registros/${c}_elide.log"
}
export -f run_circuit
xargs -P "$PROCESOS" -I{} bash -c 'run_circuit {} || echo "{}: el programa terminó con error" >&2' < datos/circuitos.txt

./reproducir_resultados.sh
