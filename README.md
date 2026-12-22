# Selección automática de optimizaciones ZX en hardware cuántico con conectividad restringida

Código, datos y resultados del Trabajo Fin de Máster de **Fernando Manrique Ochoa**, del Máster
Universitario en Computación Cuántica de la Universidad Internacional de La Rioja (UNIR), dirigido por
el Dr. Francisco Costa Cano (2026).

El trabajo amplía el autoajuste de pases de compilación de Malkowski et al. (2026) en tres
direcciones:

1. **Opciones de preprocesado con el cálculo ZX** (PyZX 0.10.7), verificadas una a una con MQT QCEC:
   - Z1: `full_reduce` + `extract_circuit` + `to_basic_gates` + `basic_optimization`;
   - Z2: `teleport_reduce` + `Circuit.from_graph` + `split_phase_gates` + `basic_optimization`.
2. **El pase `ElidePermutations` de Qiskit** (opciones E0, E1 y E2).
3. **Medición en el circuito final**, tras la disposición y el enrutamiento a un grafo heavy-hex de 57 cúbits.

Cada uno de los 373 circuitos de MQT Bench evaluados se compila con 372 opciones (6 de preprocesado × 62
configuraciones de la etapa *init*). Con esos resultados se contrastan las hipótesis del trabajo y se
entrenan cuatro modelos de ordenación con XGBoost, que se comparan con los niveles de Qiskit, con dos líneas
base de opción fija y con los oráculos de cada espacio de opciones.

El conjunto contiene 23 pares de circuitos idénticos (`datos/duplicados.csv`): los 19 de `twolocalrandom`
coinciden con los de `realamprandom`, los de `grover-v-chain` con 2, 3 y 4 cúbits con los de
`grover-noancilla`, y el de `qwalk-v-chain` con 3 cúbits con el de `qwalk-noancilla`. Los modelos retiran
uno de cada par: el que está en el conjunto de entrenamiento si el otro está en el de prueba y, en otro
caso, el de la familia que va después en orden alfabético.

Los programas de este repositorio producen **todas las cifras, tablas y figuras de la memoria**. Están en
[`resultados/cifras_memoria.md`](resultados/cifras_memoria.md), ordenadas por capítulo y apartado.

## Contenido

```
zxsel/                      Paquete con las funciones comunes
  settings.py               Rutas y parámetros fijos del experimento (semillas, límites, grafo, base)
  malkowski.py              Acceso al código del trabajo original (gestores de pases, traducción, conteo)
  circuits.py               Carga de circuitos, mediciones finales, ElidePermutations, conteo de puertas
  zx_stage.py               Opciones Z1 y Z2, verificación con QCEC y características del diagrama ZX
  compiler.py               Compilación con Qiskit en un proceso hijo con tiempo y memoria limitados
  pipeline.py               Funciones comunes a los programas que compilan
  results.py                Lectura de los resultados y opciones disponibles de cada circuito
scripts/                    Programas, numerados en el orden en que se ejecutan (véase más abajo)
tests/                      Pruebas (python -m pytest tests)
datos/                      Circuitos evaluados y excluidos, pares de circuitos idénticos y repeticiones de
                            compilaciones fallidas
resultados/
  compilaciones/            Un JSON por circuito: opciones Z0, Z1 y Z2 (186 compilaciones) y referencias
  compilaciones_elide/      Un JSON por circuito: opciones E0, E1 y E2
  analisis/                 Salidas del análisis (tablas por circuito y por familia, resúmenes, tablas LaTeX)
  modelos/semilla_<s>/      Modelos entrenados, opciones elegidas, resúmenes y SHAP (semillas 42, 1, 2, 3 y 4)
  comprobaciones/           Comprobaciones por simulación (fidelidad de las salidas ZX y ElidePermutations)
  figuras/                  Figuras de la memoria
  cifras_memoria.md         Todas las cifras que cita la memoria
external/malkowski/         Repositorio de Malkowski et al. (2026), submódulo en la confirmación 37ade06
reproducir_resultados.sh    Recalcula todos los resultados a partir de las compilaciones guardadas
ejecutar_experimento.sh     Ejecuta el experimento completo desde el principio
```

## Instalación

Se necesita Linux, porque el control de tiempo y memoria de las compilaciones usa `resource`, `select` y
`SIGALRM`. Los resultados se obtuvieron con Python 3.13.18 en Ubuntu 24.04 y con las versiones exactas de
`requirements.txt`.

```bash
git clone --recurse-submodules https://github.com/FernandoManrike/tfm-zx-autotuning.git
cd tfm-zx-autotuning
# Resultados publicados por Malkowski et al. (configuraciones, variables de los circuitos, conjunto de prueba)
unzip -q external/malkowski/results/20260630-162414-dc84d5.zip -d external/malkowski/results
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e . --no-deps
python -m pytest tests          # unos 15 s
```

## Reproducir los resultados de la memoria

Las compilaciones están guardadas en `resultados/compilaciones*`, de modo que el análisis y los modelos
se pueden repetir sin volver a compilar:

```bash
./reproducir_resultados.sh      # unas dos horas y media con dos núcleos
git status resultados           # ningún archivo debe cambiar
```

El script ejecuta, en este orden:

| Programa | Qué hace | Salida |
|---|---|---|
| `04_caracteristicas_zx.py` | Características del diagrama ZX y CNOT de entrada de cada opción | `analisis/caracteristicas_zx.csv` |
| `05_analizar.py` | Verificación, H1, aportación ZX, oráculos, tiempos y fallos | `analisis/*` |
| `06_entrenar_modelos.py --seed S` | Cuatro modelos y dos líneas base de opción fija: ajuste, prueba, una familia fuera, desempates y SHAP | `modelos/semilla_S/*` |
| `07_comprobar_fidelidad.py` | Fidelidad de las salidas ZX que QCEC no declaró equivalentes | `comprobaciones/fidelidad.csv` |
| `08_comprobar_elide.py` | Distribución medida antes y después de `ElidePermutations` | `comprobaciones/elide.csv` |
| `09_cifras_memoria.py` | Todas las cifras de la memoria y filas de las Tablas 4.3 a 4.7 | `cifras_memoria.md`, `analisis/tabla_*.tex` |
| `10_figuras.py` | Figuras de la memoria | `figuras/*.png` |

Todas las semillas están fijadas: la del transpilador, 42; las de Optuna y XGBoost, la que se pasa con
`--seed`. Con las versiones de `requirements.txt`, los archivos que se obtienen coinciden byte a byte con
los publicados.

## Ejecutar el experimento desde el principio

```bash
mv resultados/compilaciones resultados/compilaciones_publicadas
mv resultados/compilaciones_elide resultados/compilaciones_elide_publicadas
./ejecutar_experimento.sh       # del orden de 78 horas de procesamiento, dos circuitos a la vez
```

1. `01_seleccionar_circuitos.py` crea `datos/circuitos.txt` y `datos/excluidos.txt` con los criterios de la
   memoria, y `datos/duplicados.csv` con los pares de circuitos idénticos.
2. `02_ejecutar_circuito.py <circuito>` aplica Z1 y Z2, verifica cada salida con QCEC y compila Z0, Z1 y Z2
   con las 62 configuraciones. Compila también las referencias: niveles 1, 2 y 3 de Qiskit y la
   configuración sin optimización en *init*.
3. `03_ejecutar_elide.py <circuito>` hace lo mismo para E0, E1 y E2 cuando `ElidePermutations` cambia el
   circuito.
4. Por último, se ejecuta `reproducir_resultados.sh`.

Límites por defecto, como en la memoria:
- 120 s por opción ZX;
- 60 s para los métodos completos de QCEC;
- 30 s y 3 GB por compilación, en un proceso hijo que se termina si los supera.

Se pueden cambiar con `--zx-timeout`, `--qcec-timeout`, `--job-timeout` y `--job-memory-gb`.
`ejecutar_experimento.sh` limita además cada programa a tres horas por circuito (variable `LIMITE_CIRCUITO`);
en los datos publicados todos los circuitos terminaron dentro de ese límite.

Con la semilla fija, repetir una compilación en el mismo equipo da exactamente el mismo resultado. Entre
equipos distintos puede haber pequeñas diferencias. Al repetir en el primer equipo los ocho primeros circuitos
de `datos/repeticiones/circuitos_segundo_equipo.txt` (`resultados/comprobaciones/reproduccion*.csv`), se
compararon 1488 compilaciones:
- el número de CNOT coincide en todas;
- las demás mediciones también coinciden, salvo la profundidad final de ocho compilaciones de Z1 y Z2, que
  difiere en entre una y tres capas;
- el resultado de QCEC cambió en una salida ZX (Z1 de `qpeexact_indep_qiskit_15`).

Las compilaciones que se acercan a 30 s pueden terminar o no según la velocidad del equipo.

`11_comprobar_reproduccion.py` vuelve a compilar los circuitos que se le indiquen y compara cada fila con
la guardada, sin contar los tiempos:

```bash
python -W ignore scripts/11_comprobar_reproduccion.py $(head -8 datos/repeticiones/circuitos_segundo_equipo.txt)
```

## Procedencia de los datos publicados

- **Reparto entre equipos.** Los circuitos se procesaron en dos equipos, descritos en el anexo C de la
  memoria. El primero procesó los 269 primeros de `datos/circuitos.txt`, que están ordenados por número
  de CNOT de referencia. El segundo procesó los 104 restantes y la variante con `ElidePermutations` de
  los 373.
- **Primera repetición.** Todas las compilaciones que fallaron en el segundo equipo se volvieron a
  ejecutar con los mismos límites: 4341 compilaciones, en `datos/repeticiones/pasada_1`.
- **Segunda repetición.** Las 29 de esa repetición que terminaron por memoria o por cierre anómalo del
  proceso hijo se ejecutaron otra vez, en `datos/repeticiones/pasada_2`.

Las filas sustituidas llevan la marca `"repetida": true`. Las listas de tareas se obtienen y se ejecutan
con:

```bash
python scripts/12_repetir_fallos.py tareas datos/repeticiones/tareas_pasada_1.json \
    --circuitos-z datos/repeticiones/circuitos_segundo_equipo.txt --circuitos-e datos/circuitos.txt
python scripts/12_repetir_fallos.py ejecutar datos/repeticiones/tareas_pasada_1.json datos/repeticiones/pasada_1
python scripts/12_repetir_fallos.py tareas datos/repeticiones/tareas_pasada_2.json --desde datos/repeticiones/pasada_1
python scripts/12_repetir_fallos.py ejecutar datos/repeticiones/tareas_pasada_2.json datos/repeticiones/pasada_2
python scripts/13_fusionar_repeticiones.py datos/repeticiones/pasada_1 datos/repeticiones/pasada_2
```

La primera orden debe ejecutarse antes de fusionar, sobre los resultados sin repeticiones.

## Formato de los resultados

`resultados/compilaciones/<circuito>.json`:

| Clave | Contenido |
|---|---|
| `circuit`, `num_qubits` | Nombre del circuito y número de cúbits |
| `baseline_cx` | CNOT tras la traducción a la base, sin optimizar (referencia del trabajo original) |
| `zx.Z1`, `zx.Z2` | `status` (`ok`, `timeout`, `mid_circuit_measurement`, `error:...`), `sec`, `equivalence` (resultado de QCEC), `verify_sec`, `zx_cx` |
| `refs.O1`, `refs.O2`, `refs.O3` | Nivel completo de Qiskit sobre heavy-hex: `final_cx`, `final_depth`, `sec` |
| `refs.noinit` | Solo traducción en *init* y etapas posteriores: `init_cx`, `final_cx`, `final_depth` |
| `rows` | Una fila por opción (`zx`) y configuración (`config`). Si terminó (`ok`), contiene: `init_cx`, `init_depth` e `init_nonclifford` al final de *init*; `final_cx` y `final_depth` del circuito final; tiempos `init_sec` y `post_sec`. Si falló, contiene `error` |
| `unique_post_runs`, `total_sec` | Ejecuciones distintas de las etapas posteriores y tiempo total |

`post_key` es la clave interna de la caché de las etapas posteriores: un resumen SHA-1 del circuito tras
*init* en OpenQASM. Entre equipos puede ser distinta aunque las mediciones coincidan, por lo que
`11_comprobar_reproduccion.py` no la compara.

`resultados/compilaciones_elide/<circuito>.json` tiene el mismo formato, con las opciones E0, E1 y E2 y sin
referencias. `changed` indica si `ElidePermutations` modifica el circuito; si no lo modifica, no hay filas.

## Versiones

- **1.1.1**: actualiza las referencias a los anexos de la memoria, que incorpora como anexo A la declaración de
  uso de inteligencia artificial; el código y los resultados no cambian.
- **1.1.0**: los modelos retiran uno de cada par de circuitos idénticos (77 circuitos de prueba y 272 de
  entrenamiento); se añaden las líneas base de opción fija, los resultados sin las familias variacionales
  de ángulos aleatorios, la mediana por circuito y el análisis de la regla de desempate.
- **1.0.0**: versión de la memoria del 30 de noviembre de 2026.

## Cita

Manrique Ochoa, F. (2026). *Selección automática de optimizaciones ZX en hardware cuántico con
conectividad restringida* [Trabajo Fin de Máster, Universidad Internacional de La Rioja].

El trabajo de partida es Malkowski et al. (2026), con código en
<https://github.com/poplrandomauthor/popl-quantum-transpiler-autotuning>, bajo licencia MIT.

## Licencia

MIT (véase [`LICENSE`](LICENSE)). El submódulo `external/malkowski` conserva la licencia MIT de sus autores.
