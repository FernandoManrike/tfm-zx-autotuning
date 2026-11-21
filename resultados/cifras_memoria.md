# Cifras de la memoria

Generado por `scripts/09_cifras_memoria.py` a partir de `resultados/`. Cada cifra aparece con el redondeo que usa la memoria.


## Capítulo 3. Punto de partida y conjunto de datos

- Circuitos del corpus: 1943
- Circuitos de hasta 20 cúbits y familias: 391 de 31 familias
- Archivos vacíos y circuitos que quedan: qft_indep_qiskit_5; 390
- Circuitos evaluados: 373
- Familias evaluadas: 29
- Cúbits de los circuitos evaluados: 2 a 20
- CNOT de referencia de los circuitos evaluados: 0 a 1 680
- Circuitos excluidos (más de 2000 CNOT de referencia): 17
- Excluidos por familia: {'qwalk-noancilla': 7, 'grover-v-chain': 4, 'grover-noancilla': 4, 'shor_15_4': 1, 'shor_9_4': 1}
- CNOT de referencia de los excluidos: 2 022 a 147 030
- Circuitos del conjunto de prueba: 78
- Circuitos restantes (entrenamiento, con los triviales): 295
- Circuitos procesados en el primer equipo (CNOT de referencia máximo) y en el segundo: 269 (hasta 231) y 104
- Circuitos de entrenamiento (sin los triviales): 293
- Circuitos triviales excluidos (referencia sin CNOT): 2
- Variables de entrada (todas): 99
- Variables por modelo: {'Modelo original': 90, 'Modelo Qiskit': 90, 'Modelo Qiskit + Elide': 91, 'Modelo completo': 99}

## Capítulo 4. Conjunto evaluado

- Compilaciones del espacio de 186 opciones: 69 254
- Compilaciones de la variante con ElidePermutations: 16 368
- Circuitos que modifica ElidePermutations: 88
- Familias que modifica ElidePermutations: qft, qftentangled, qpeexact, qpeinexact, random
- Circuitos en los que no se pudo aplicar la etapa ZX: vqe_indep_qiskit_11
- Suma de los tiempos de procesamiento por circuito (horas): 58,5
- Mediana del tiempo de procesamiento por circuito (s): 161
- Compilaciones fallidas (espacio principal): 3160 (4,6 %)
- Fallos por motivo: {'timeout': 3160}
- Fallos por opción: {'Z1': 1650, 'Z2': 1127, 'Z0': 383}
- Compilaciones por opción: {'Z0': 23126, 'Z1': 23064, 'Z2': 23064}
- Cuatro familias con más fallos y su proporción: qnn, random, qwalk-v-chain, portfolioqaoa: 55 %
- Referencias (niveles 1-3 y sin init) terminadas en todos los circuitos: True
- Compilaciones fallidas con ElidePermutations: 710 de 16 368 (4,3 %)
- Mediana del tiempo por configuración, init + etapas posteriores (s): {'Z0': '0,14', 'Z1': '0,35', 'Z2': '0,24'}
- Media del tiempo por configuración (s): {'Z0': '1,0', 'Z1': '2,1', 'Z2': '2,0'}
- Mediana del tiempo de la etapa ZX por circuito (s): {'Z1': '0,31', 'Z2': '0,14'}
- Máximo del tiempo de la etapa ZX (s): {'Z1': '95', 'Z2': '60'}
- Horas de procesamiento de la variante con ElidePermutations: 19

## Capítulo 4. Reproducción del trabajo original

- Circuitos del conjunto de prueba original evaluados: 78
- Coincidencias: referencia / mejor configuración / configuración del modelo: 78 / 78 / 78

## Capítulo 4. Fiabilidad de la etapa ZX (Tabla 4.1)


| Resultado | Z1 | Z2 |
|---|---|---|
| Equivalente | 45 | 47 |
| Equivalente salvo fase global | 277 | 278 |
| Probablemente equivalente | 15 | 11 |
| Sin conclusión | 26 | 17 |
| Probablemente no equivalente | 9 | 7 |
| No equivalente | 0 | 12 |
| La etapa ZX no pudo aplicarse | 1 | 1 |
| Salidas utilizadas en el análisis | 322 | 325 |

- Comprobaciones con equivalencia demostrada: 647
- De ellas, de menos de 0,1 s: 80 %
- Mediana del tiempo de esas comprobaciones (s): 0,03
- Comprobaciones de más de 60 s: 63
- Máximo del tiempo de verificación (s): 291
- Casos «no equivalente» de Z1/Z2 y familias: 12: ae, pricingcall, pricingput
- Fidelidad media de esos casos (mín. y máx.): 0,47 a 0,88
- Casos «probablemente no equivalente»: 16
- Falsas alarmas (fidelidad 1) y familias: 13: portfolioqaoa, portfoliovqe, qnn
- Errores reales entre los «probablemente no equivalente»: ae_indep_qiskit_18 Z2 (0,88); ae_indep_qiskit_19 Z2 (0,86); ae_indep_qiskit_20 Z2 (0,25)
- Errores de la variante con ElidePermutations: random_indep_qiskit_14 E2 (0,05)
- Salidas incorrectas en total (todas de teleport_reduce: Z2 o E2): 16 (opciones: E2, Z2)

## Capítulo 4. Cambio de la ordenación tras el enrutamiento (H1)

- Circuitos con las 62 configuraciones Z0 terminadas: 342
- De ellos, con el mismo número de CNOT al final de init en las 62: 249
- De esos, con diferencias en el circuito final: 152
- Circuitos en los que el número de CNOT varía al final de init: 93
- Circuitos en los que se calcula la correlación de Spearman: 90
- Mediana de la correlación: 0,98
- Circuitos de las familias variacionales de ángulos aleatorios y correlación mínima: 51 (mínimo 0,98)
- Resto de circuitos y mediana de la correlación: 39 (0,16)
- Primer cuartil de la correlación: 0,18
- Circuitos con correlación menor que 0,5: 34
- Circuitos en los que cambia la mejor configuración: 12 (3,5 %)
- Circuitos sin exceso al elegir en init: 159
- Exceso medio: 5,5 %
- Circuitos con exceso de más del 25 %: 10
- Exceso máximo: 71,7 % (portfoliovqe_indep_qiskit_3)
- Familias con mayor exceso medio: graphstate (18 circ.): 21,4 %; groundstate_medium (1 circ.): 18,0 %; portfoliovqe (16 circ.): 17,0 %; qftentangled (19 circ.): 11,8 %; ae (19 circ.): 11,0 %; dj (19 circ.): 9,2 %
- Proporción de circuitos en los que init no distingue configuraciones: 73 % (249 de 342)

## Capítulo 4. Aportación de las estrategias ZX (H2)

- Circuitos en los que las opciones ZX mejoran el mejor resultado de Z0: 68 de 373 (18,2 %)
- Reducción media en esos circuitos: 12,7 %
- Reducción media sobre todos los circuitos: 2,3 %
- Reducción del total de CNOT (oráculo Z0+Z1+Z2 frente a oráculo Z0): 1,6 %
- Valor p de Wilcoxon: 7.24e-13
- Circuitos con reducción mayor del 35 %: 4
- Reducción media por familia (familias con mejora): groundstate_large: 45,4 %; groundstate_medium: 35,6 %; qwalk-noancilla: 28,1 %; groundstate_small: 14,3 %; qwalk-v-chain: 12,1 %; pricingput: 6,9 %; dj: 6,2 %; graphstate: 4,4 %; portfoliovqe: 3,7 %; grover-noancilla: 2,7 %; pricingcall: 2,7 %; qpeinexact: 2,5 %; grover-v-chain: 2,5 %; portfolioqaoa: 2,3 %; qaoa: 1,8 %; qftentangled: 1,0 %; qft: 1,0 %; qpeexact: 1,0 %; qnn: 0,5 %; ae: 0,4 %; random: 0,3 %
- Familias sin ninguna mejora: 8 de 29: ghz, realamprandom, routing, su2random, tsp, twolocalrandom, vqe, wstate
- Paseo cuántico de tres cúbits: mejor Z0 y mejor Z1 (CNOT finales): qwalk-noancilla_indep_qiskit_3: 51 y 2; qwalk-v-chain_indep_qiskit_3: 51 y 2
- Z1 frente a Z0 (mejor de cada una): mejora / empeora / de: 24 / 246 / 322
- Z2 frente a Z0: mejora / empeora / iguala: 60 / 149 / 116
- Configuraciones en las que Z1 aumenta el CNOT final frente a la misma configuración sin preprocesado: 75,2 %
- Puertas no Clifford con Z1: reduce / aumenta / iguala: 126 / 0 / 196
- Circuitos en los que Z1 mejora el circuito final sin mejorar al final de init: 17 de 24
- Puertas no Clifford con Z2: reduce / aumenta / iguala: 117 / 0 / 208
- Circuitos en los que Z2 mejora el circuito final sin mejorar al final de init: 38 de 60
- dj_indep_qiskit_8: CNOT del circuito de entrada con Z0 y tras la extracción de Z1: 7 y 13
- dj_indep_qiskit_8: mejor CNOT final con Z0 y con Z1: 14 y 10

## Capítulo 4. ElidePermutations y margen frente a Qiskit (Tabla 4.2)


| Método | CNOT totales | Dif. nivel 3 | V / E / D |
|---|---|---|---|
| Nivel 1 de Qiskit | 191 846 | +22,2 % | -- |
| Nivel 2 de Qiskit | 158 212 | +0,8 % | -- |
| Nivel 3 de Qiskit | 157 030 | -- | -- |
| Sin optimización en la etapa init | 161 671 | +3,0 % | -- |
| Oráculo Z0 (62 opciones) | 117 951 | −24,9 % | 148 / 143 / 82 |
| Oráculo Z0 + Z1 + Z2 (186 opciones) | 116 068 | −26,1 % | 174 / 118 / 81 |
| Oráculo Z0 + E0 (124 opciones) | 114 156 | −27,3 % | 173 / 175 / 25 |
| Oráculo completo (372 opciones) | 112 250 | −28,5 % | 205 / 144 / 24 |

- Derrotas del oráculo Z0 frente al nivel 3 en familias con QFT: 74
- Derrotas del oráculo Z0 en otras familias: {'random': 8}
- qft_indep_qiskit_8: oráculo Z0, oráculo Z0+E0 y nivel 3: 125, 81 y 81
- Derrotas del oráculo Z0 + E0 por familia: {'qpeinexact': 11, 'qpeexact': 7, 'ae': 6, 'random': 1}
- Derrotas que explica ElidePermutations: 57
- Puntos que gana el oráculo con ElidePermutations: 2,4
- Puntos que añaden las opciones ZX sobre el espacio con ElidePermutations: 1,2
- Circuitos en los que las opciones ZX mejoran el espacio con ElidePermutations: 66
- Familias variacionales de ángulos aleatorios: media del oráculo Z0 y del nivel 3: 30,0 y 719,9

## Capítulo 4. Modelos de ordenación, semilla 42 (Tabla 4.3)


| Método | CNOT | Dif. nivel 3 | V / E / D | p | Exactitud | Pérdida |
|---|---|---|---|---|---|---|
| Nivel 1 de Qiskit | 45 951 | +20,7 % | -- | -- | -- | -- |
| Nivel 2 de Qiskit | 37 850 | −0,6 % | -- | -- | -- | -- |
| Nivel 3 de Qiskit | 38 084 | -- | -- | -- | -- | -- |
| Modelo original | 33 769 | −11,3 % | 14 / 36 / 28 | 0,068 | 60,3 % | 6,3 % |
| Modelo Qiskit | 31 394 | −17,6 % | 22 / 29 / 27 | 0,944 | 76,9 % | 2,5 % |
| Modelo Qiskit + Elide | 30 238 | −20,6 % | 26 / 36 / 16 | 0,007 | 78,2 % | 2,1 % |
| Modelo completo | 30 207 | −20,7 % | 29 / 32 / 17 | 0,005 | 65,4 % | 2,7 % |
| Oráculo completo | 29 488 | −22,6 % | -- | -- | -- | -- |


## Capítulo 4. Una familia fuera, semilla 42

- Circuitos evaluados: 371
- Modelo original: 18,1 % menos que el nivel 3; V/E/D 97 / 136 / 138; p = 0,212
- Modelo Qiskit: 18,2 % menos que el nivel 3; V/E/D 97 / 147 / 127; p = 0,547
- Modelo Qiskit + Elide: 25,7 % menos que el nivel 3; V/E/D 127 / 183 / 61; p = < 0,001
- Modelo completo: 20,7 % menos que el nivel 3; V/E/D 127 / 160 / 84; p = < 0,001

## Capítulo 4. Comparación pareada entre modelos, semilla 42 (Tabla 4.4)


| Comparación | V/E/D prueba | p prueba | Totales prueba | V/E/D una familia fuera | p una familia fuera | Totales una familia fuera |
|---|---|---|---|---|---|---|
| Modelo Qiskit frente a Modelo original | 20 / 52 / 6 | < 0,001 | 31 394 frente a 33 769 (−7,0 %) | 73 / 243 / 55 | 0,741 | 128 492 frente a 128 550 (−0,0 %) |
| Modelo Qiskit + Elide frente a Modelo Qiskit | 19 / 53 / 6 | 0,004 | 30 238 frente a 31 394 (−3,7 %) | 108 / 244 / 19 | < 0,001 | 116 631 frente a 128 492 (−9,2 %) |
| Modelo completo frente a Modelo original | 31 / 39 / 8 | < 0,001 | 30 207 frente a 33 769 (−10,5 %) | 127 / 201 / 43 | < 0,001 | 124 563 frente a 128 550 (−3,1 %) |
| Modelo completo frente a Modelo Qiskit | 24 / 45 / 9 | 0,004 | 30 207 frente a 31 394 (−3,8 %) | 118 / 227 / 26 | < 0,001 | 124 563 frente a 128 492 (−3,1 %) |
| Modelo completo frente a Modelo Qiskit + Elide | 10 / 60 / 8 | 0,632 | 30 207 frente a 30 238 (−0,1 %) | 33 / 296 / 42 | 0,281 | 124 563 frente a 116 631 (+6,8 %) |

- Mejora del modelo Qiskit sobre el original en el total de CNOT (prueba): 7,0 %

## Capítulo 4. Elecciones ZX del modelo completo frente al modelo Qiskit + Elide, semilla 42

- Prueba: elige ZX en 13; mejora 5, iguala 4, empeora 4; balance 63 CNOT; ahorro 186; pérdida 123; familias de los aciertos: {'dj': 2, 'graphstate': 1, 'qwalk-noancilla': 1, 'qwalk-v-chain': 1}
- Una familia fuera: elige ZX en 53; mejora 19, iguala 25, empeora 9; balance −3 817 CNOT; ahorro 1 385; pérdida 5 202; familias de los aciertos: {'qwalk-v-chain': 7, 'dj': 2, 'pricingput': 2, 'pricingcall': 2, 'qwalk-noancilla': 2, 'random': 2, 'groundstate_medium': 1, 'groundstate_large': 1}

## Capítulo 4. Modelo completo frente a Qiskit + Elide por familia, una familia fuera (Tabla 4.5)


| Familia | N | ZX | CNOT Q+E | CNOT completo | Dif. | V / D |
|---|---|---|---|---|---|---|
| dj | 19 | 3 | 482 | 486 | +0,8 % | 6 / 6 |
| graphstate | 18 | 1 | 406 | 415 | +2,2 % | 0 / 2 |
| groundstate_large | 1 | 1 | 695 | 366 | −47,3 % | 1 / 0 |
| groundstate_medium | 1 | 1 | 483 | 259 | −46,4 % | 1 / 0 |
| grover-noancilla | 5 | 2 | 4 188 | 4 237 | +1,2 % | 0 / 2 |
| grover-v-chain | 5 | 1 | 3 147 | 8 200 | +160,6 % | 0 / 2 |
| portfoliovqe | 16 | 0 | 9 836 | 13 679 | +39,1 % | 3 / 12 |
| pricingcall | 8 | 2 | 4 303 | 4 250 | −1,2 % | 4 / 2 |
| pricingput | 8 | 3 | 4 550 | 4 418 | −2,9 % | 3 / 0 |
| qftentangled | 19 | 2 | 5 807 | 5 885 | +1,3 % | 0 / 5 |
| qnn | 19 | 0 | 12 173 | 12 462 | +2,4 % | 0 / 1 |
| qwalk-noancilla | 4 | 2 | 2 518 | 2 438 | −3,2 % | 2 / 0 |
| qwalk-v-chain | 9 | 9 | 17 456 | 16 933 | −3,0 % | 7 / 2 |
| random | 19 | 4 | 14 560 | 14 508 | −0,4 % | 6 / 8 |

- Familias con resultados distintos / iguales: 14 / 15
- Familias en las que el completo reduce / aumenta el total: 7 / 7
- portfoliovqe: dos circuitos con más CNOT de más y su suma: portfoliovqe_indep_qiskit_18, portfoliovqe_indep_qiskit_16: 1 481
- Mayor pérdida: circuito, opción elegida por el completo y CNOT del circuito de entrada (Z0 y opción): grover-v-chain_indep_qiskit_9, Z1, 1 272 y 1 824
- Mayor pérdida: CNOT finales del completo y del Qiskit + Elide, y diferencia: 7 054, 2 035 y 5 019
- Diferencia del total con y sin ese circuito: +6,8 % y +2,5 %

## Capítulo 4. Profundidad del circuito final, semilla 42

- Prueba, Modelo original: 36 989 frente a 35 890 (+3,1 %); V/E/D 16 / 23 / 39; p = 0,027
- Prueba, Modelo Qiskit: 33 199 frente a 35 890 (−7,5 %); V/E/D 18 / 27 / 33; p = 0,423
- Prueba, Modelo Qiskit + Elide: 31 946 frente a 35 890 (−11,0 %); V/E/D 27 / 26 / 25; p = 0,163
- Prueba, Modelo completo: 31 645 frente a 35 890 (−11,8 %); V/E/D 30 / 23 / 25; p = 0,098
- Una familia fuera, Modelo original: 132 820 frente a 141 157 (−5,9 %); V/E/D 112 / 106 / 153; p = 0,558
- Una familia fuera, Modelo Qiskit: 139 059 frente a 141 157 (−1,5 %); V/E/D 98 / 115 / 158; p = 0,030
- Una familia fuera, Modelo Qiskit + Elide: 119 396 frente a 141 157 (−15,4 %); V/E/D 133 / 122 / 116; p = < 0,001
- Una familia fuera, Modelo completo: 128 748 frente a 141 157 (−8,8 %); V/E/D 148 / 87 / 136; p = 0,008

## Capítulo 4. SHAP del modelo completo, semilla 42


| Variable | Valor SHAP medio absoluto |
|---|---|
| opt_z1 | 0,122 |
| opt_z2 | 0,073 |
| CollectLinearFunctions | 0,044 |
| RemoveResetInZeroState | 0,041 |
| CollectCliffords | 0,033 |
| TemplateOptimization | 0,029 |
| cx_in | 0,025 |
| zx_hadamard_frac | 0,020 |
| zx_edges_per_spider | 0,019 |
| opt_elide | 0,018 |
| zx_spiders_per_qubit | 0,012 |
| parallelism | 0,011 |


## Capítulo 4. Valoración: parte de la reducción del oráculo que obtiene cada modelo

- Modelo original: prueba 58,1 %; una familia fuera 72,9 %
- Modelo Qiskit: prueba 90,1 %; una familia fuera 73,0 %
- Modelo Qiskit + Elide: prueba 93,7 %; una familia fuera 94,2 %
- Modelo completo: prueba 91,6 %; una familia fuera 72,5 %

## Capítulo 4. Cinco semillas (Tabla 4.6)


| Modelo | Media prueba | Rango prueba | Signif. prueba | Media una familia fuera | Rango una familia fuera | Signif. una familia fuera |
|---|---|---|---|---|---|---|
| Modelo original | 12,0 % | 11,0–15,5 | 1 de 5 | 19,4 % | 18,1–20,8 | 0 de 5 |
| Modelo Qiskit | 17,7 % | 17,5–18,2 | 0 de 5 | 18,7 % | 18,2–19,4 | 0 de 5 |
| Modelo Qiskit + Elide | 20,6 % | 20,5–20,7 | 5 de 5 | 23,8 % | 22,3–25,7 | 5 de 5 |
| Modelo completo | 20,8 % | 20,6–21,0 | 5 de 5 | 22,4 % | 20,7–23,6 | 5 de 5 |

- Prueba, completo_vs_qiskit_e: diferencia del total y p por semilla: 42: −0,1 %, V/D 10/8, p = 0,632; 1: −0,6 %, V/D 12/8, p = 0,341; 2: −0,6 %, V/D 10/9, p = 0,673; 3: −0,1 %, V/D 8/9, p = 0,943; 4: −0,0 %, V/D 9/9, p = 0,948
- Prueba, completo_vs_qiskit: diferencia del total y p por semilla: 42: −3,8 %, V/D 24/9, p = 0,004; 1: −4,2 %, V/D 26/9, p = 0,002; 2: −4,2 %, V/D 26/10, p = 0,003; 3: −3,1 %, V/D 21/14, p = 0,084; 4: −3,6 %, V/D 24/11, p = 0,021
- Prueba, qiskit_vs_original: diferencia del total y p por semilla: 42: −7,0 %, V/D 20/6, p = < 0,001; 1: −7,4 %, V/D 22/6, p = < 0,001; 2: −7,1 %, V/D 22/8, p = 0,001; 3: −8,1 %, V/D 21/4, p = < 0,001; 4: −2,6 %, V/D 17/6, p = 0,007
- Una familia fuera, completo_vs_qiskit_e: diferencia del total y p por semilla: 42: +6,8 %, V/D 33/42, p = 0,281; 1: −1,7 %, V/D 37/37, p = 0,439; 2: +5,8 %, V/D 52/52, p = 0,969; 3: −1,0 %, V/D 37/36, p = 0,251; 4: −0,2 %, V/D 42/47, p = 0,846
- Una familia fuera, completo_vs_qiskit: diferencia del total y p por semilla: 42: −3,1 %, V/D 118/26, p = < 0,001; 1: −5,2 %, V/D 108/26, p = < 0,001; 2: −2,4 %, V/D 121/26, p = < 0,001; 3: −5,9 %, V/D 124/25, p = < 0,001; 4: −6,3 %, V/D 126/32, p = < 0,001
- Una familia fuera, qiskit_vs_original: diferencia del total y p por semilla: 42: −0,0 %, V/D 73/55, p = 0,741; 1: +0,0 %, V/D 69/64, p = 0,746; 2: +0,1 %, V/D 64/56, p = 0,997; 3: +2,7 %, V/D 35/62, p = < 0,001; 4: +2,1 %, V/D 52/65, p = 0,013
- Una familia fuera, opción y CNOT finales del modelo completo en grover-v-chain_indep_qiskit_9 por semilla: 42: Z1 (7 054); 1: Z2 (2 145); 2: E1 (7 054); 3: E2 (2 145); 4: E2 (2 145)

## Capítulo 4. Valoración: fallos de las opciones ZX

- Fallos de Z1 y Z2 sobre el total: 2777 de 3160 (87,9 %)

## Capítulo 4. Comprobación de ElidePermutations por simulación

- Circuitos modificados / simulados (hasta 16 cúbits) / con la misma distribución: 88 / 68 / 68

## Anexo B. Compilaciones repetidas en el primer equipo

- Circuitos y compilaciones comparadas / con alguna diferencia: 8 circuitos; 1488 / 8
- Campos distintos en las compilaciones: {'final_depth': 8}
- Diferencia de profundidad final (capas): 1 a 3; opciones Z1, Z2
- Diferencias en la etapa ZX y las referencias: qpeexact_indep_qiskit_15 zx.Z1 equivalence: no_information (guardado) y equivalent_up_to_global_phase (nuevo)
