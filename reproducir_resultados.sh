#!/usr/bin/env bash
# Vuelve a calcular todos los resultados de la memoria a partir de las compilaciones guardadas
# en resultados/compilaciones y resultados/compilaciones_elide (unas dos horas y media con dos núcleos,
# casi todas en el entrenamiento de los modelos). Al terminar, «git status resultados» y
# «git diff resultados» muestran si algún archivo difiere de los publicados.
set -euo pipefail
cd "$(dirname "$0")"
run() { echo "== $*"; python -W ignore "$@"; }

run scripts/04_caracteristicas_zx.py
run scripts/05_analizar.py
for seed in 42 1 2 3 4; do
  run scripts/06_entrenar_modelos.py --seed "$seed"
done
run scripts/07_comprobar_fidelidad.py
run scripts/08_comprobar_elide.py
run scripts/09_cifras_memoria.py
run scripts/10_figuras.py
