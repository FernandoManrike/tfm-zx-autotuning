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
- Circuitos del conjunto de prueba: 77
- Circuitos restantes (entrenamiento, con los triviales): 296
- Circuitos procesados en el primer equipo (CNOT de referencia máximo) y en el segundo: 269 (hasta 231) y 104
- Circuitos de entrenamiento (sin los triviales): 272
- Circuitos triviales excluidos (referencia sin CNOT): 1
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

## Capítulo 4. Fiabilidad de la etapa ZX (Tabla 4.2)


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

## Capítulo 4. ElidePermutations y margen frente a Qiskit (Tabla 4.3)


| Método | CNOT totales | Dif. nivel 3 | Mediana por circuito | Sin variacionales | Dif. | V / E / D |
|---|---|---|---|---|---|---|
| Nivel 1 de Qiskit | 191 846 | +22,2 % | +18,6 % | 141 854 | +22,3 % | -- |
| Nivel 2 de Qiskit | 158 212 | +0,8 % | +0,0 % | 116 311 | +0,3 % | -- |
| Nivel 3 de Qiskit | 157 030 | -- | -- | 115 996 | -- | -- |
| Sin optimización en la etapa init | 161 671 | +3,0 % | +0,0 % | 120 637 | +4,0 % | -- |
| Oráculo Z0 (62 opciones) | 117 951 | −24,9 % | +0,0 % | 116 241 | +0,2 % | 148 / 143 / 82 |
| Oráculo Z0 + Z1 + Z2 (186 opciones) | 116 068 | −26,1 % | +0,0 % | 114 358 | −1,4 % | 174 / 118 / 81 |
| Oráculo Z0 + E0 (124 opciones) | 114 156 | −27,3 % | +0,0 % | 112 446 | −3,1 % | 173 / 175 / 25 |
| Oráculo completo (372 opciones) | 112 250 | −28,5 % | −2,7 % | 110 540 | −4,7 % | 205 / 144 / 24 |

- Circuitos sin las familias variacionales: 316
- Derrotas del oráculo Z0 frente al nivel 3 en familias con QFT: 74
- Derrotas del oráculo Z0 en otras familias: {'random': 8}
- qft_indep_qiskit_8: oráculo Z0, oráculo Z0+E0 y nivel 3: 125, 81 y 81
- Derrotas del oráculo Z0 + E0 por familia: {'qpeinexact': 11, 'qpeexact': 7, 'ae': 6, 'random': 1}
- Derrotas que explica ElidePermutations: 57
- Puntos que gana el oráculo con ElidePermutations: 2,4
- Puntos que añaden las opciones ZX sobre el espacio con ElidePermutations: 1,2
- Circuitos en los que las opciones ZX mejoran el espacio con ElidePermutations: 66
- Familias variacionales de ángulos aleatorios: media del oráculo Z0 y del nivel 3: 30,0 y 719,9

## Capítulo 4. Modelos de ordenación y líneas base, semilla 42 (Tabla 4.4)

- Circuitos de los modelos / de prueba / de entrenamiento: 349 / 77 / 272
- Circuitos duplicados retirados / de ellos del conjunto de prueba: 23 / 1
- Circuitos tras retirar los duplicados / fuera del conjunto de prueba: 350 / 273
- Opción fija Z0: opción elegida en entrenamiento y circuitos de prueba en los que no terminó: Z0 con la configuración 24; 0
- Opción fija Z0: opciones elegidas en la validación dejando una familia fuera: {'Z0/24': 26, 'Z0/1': 1, 'Z0/41': 1, 'Z0/21': 1}; circuitos en los que no terminó: 0
- Opción fija Z0 + E0: opción elegida en entrenamiento y circuitos de prueba en los que no terminó: E0 con la configuración 21; 0
- Opción fija Z0 + E0: opciones elegidas en la validación dejando una familia fuera: {'E0/41': 26, 'E0/1': 1, 'E0/21': 1, 'E0/24': 1}; circuitos en los que no terminó: 0

| Método | CNOT | Dif. nivel 3 | Mediana por circuito | Sin variacionales | V / E / D | p | Sin variacionales V/E/D y p | Exactitud | Pérdida |
|---|---|---|---|---|---|---|---|---|---|
| Nivel 1 de Qiskit | 43 403 | +20,7 % | -- | 36 760 frente a 30 479 (+20,6 %) | -- | -- | -- | -- | -- |
| Nivel 2 de Qiskit | 35 774 | −0,5 % | -- | 30 305 frente a 30 479 (−0,6 %) | -- | -- | -- | -- | -- |
| Nivel 3 de Qiskit | 35 969 | -- | -- | 30 479 frente a 30 479 | -- | -- | -- | -- | -- |
| Opción fija Z0 | 32 135 | −10,7 % | +0,0 % | 31 937 frente a 30 479 (+4,8 %) | 14 / 34 / 29 | 0,128 | 8 / 34 / 29; p = < 0,001 | 55,8 % | 4,4 % |
| Opción fija Z0 + E0 | 30 880 | −14,1 % | +0,0 % | 30 682 frente a 30 479 (+0,7 %) | 16 / 46 / 15 | 0,277 | 10 / 46 / 15; p = 0,572 | 64,9 % | 3,6 % |
| Modelo original | 32 457 | −9,8 % | +0,0 % | 32 259 frente a 30 479 (+5,8 %) | 15 / 36 / 26 | 0,166 | 9 / 36 / 26; p = 0,001 | 63,6 % | 3,8 % |
| Modelo Qiskit | 31 081 | −13,6 % | +0,0 % | 30 883 frente a 30 479 (+1,3 %) | 21 / 30 / 26 | 0,886 | 15 / 30 / 26; p = 0,190 | 79,2 % | 2,2 % |
| Modelo Qiskit + Elide | 30 095 | −16,3 % | +0,0 % | 29 897 frente a 30 479 (−1,9 %) | 25 / 40 / 12 | 0,002 | 19 / 40 / 12; p = 0,033 | 79,2 % | 1,9 % |
| Modelo completo | 30 203 | −16,0 % | +0,0 % | 30 005 frente a 30 479 (−1,6 %) | 27 / 37 / 13 | 0,011 | 21 / 37 / 13; p = 0,144 | 64,9 % | 34,5 % |
| Oráculo completo | 29 431 | −18,2 % | -- | 29 233 (−4,1 %) | -- | -- | -- | -- | -- |

- Circuitos de prueba sin las familias variacionales: 71
- Circuitos de la validación dejando una familia fuera sin las familias variacionales: 311
- Modelo original: circuito con mayor pérdida relativa y pérdida media sin él: graphstate_indep_qiskit_19 (37 %); 3,3 %
- Modelo Qiskit: circuito con mayor pérdida relativa y pérdida media sin él: graphstate_indep_qiskit_19 (37 %); 1,7 %
- Modelo Qiskit + Elide: circuito con mayor pérdida relativa y pérdida media sin él: graphstate_indep_qiskit_19 (37 %); 1,5 %
- Modelo completo: circuito con mayor pérdida relativa y pérdida media sin él: qwalk-noancilla_indep_qiskit_3 (2 450 %); 2,7 %

## Capítulo 4. Regla de desempate, semilla 42 (conjunto de prueba)

- Modelo original: circuitos con empate en la puntuación máxima: 0 de 77
- Modelo Qiskit: circuitos con empate en la puntuación máxima: 10 de 77
- Modelo Qiskit + Elide: circuitos con empate en la puntuación máxima: 0 de 77
- Modelo completo: circuitos con empate en la puntuación máxima: 0 de 77
- Circuitos en los que varias configuraciones Z0 empatan en el mínimo de CNOT al final de init: 76 de 77; en 43 de ellos esas configuraciones dan circuitos finales distintos
- Total de CNOT finales al elegir entre esas configuraciones: menos pases (regla) / media / más pases: 31 734 / 32 931 / 33 994
- Mejor y peor elección posible entre esas configuraciones (total): 30 928 y 34 890
- Nivel 3 en los mismos circuitos: 35 969

## Capítulo 4. Una familia fuera, semilla 42

- Circuitos evaluados: 349
- Opción fija Z0: −11,3 % frente al nivel 3 (mediana +0,0 %); V/E/D 67 / 154 / 128; p = 0,004; sin variacionales +8,6 %, V/E/D 31 / 152 / 128, p = < 0,001
- Opción fija Z0 + E0: −15,3 % frente al nivel 3 (mediana +0,0 %); V/E/D 76 / 202 / 71; p = 0,095; sin variacionales +3,7 %, V/E/D 40 / 200 / 71, p = < 0,001
- Modelo original: −10,3 % frente al nivel 3 (mediana +0,0 %); V/E/D 77 / 142 / 130; p = 0,005; sin variacionales +9,9 %, V/E/D 41 / 140 / 130, p = < 0,001
- Modelo Qiskit: −11,7 % frente al nivel 3 (mediana +0,0 %); V/E/D 80 / 142 / 127; p = 0,028; sin variacionales +8,1 %, V/E/D 44 / 140 / 127, p = < 0,001
- Modelo Qiskit + Elide: −16,3 % frente al nivel 3 (mediana +0,0 %); V/E/D 100 / 176 / 73; p = 0,003; sin variacionales +2,4 %, V/E/D 64 / 174 / 73, p = 0,190
- Modelo completo: −15,2 % frente al nivel 3 (mediana +0,0 %); V/E/D 101 / 159 / 89; p = 0,100; sin variacionales +3,8 %, V/E/D 65 / 157 / 89, p = 0,005
- Oráculo completo en la validación dejando una familia fuera: −22,1 %; sin variacionales −4,7 %

## Capítulo 4. Comparación pareada entre modelos, semilla 42 (Tabla 4.5)


| Comparación | V/E/D prueba | p prueba | Totales prueba | Sin variacionales prueba | V/E/D una familia fuera | p una familia fuera | Totales una familia fuera | Sin variacionales una familia fuera |
|---|---|---|---|---|---|---|---|---|
| Qiskit frente a original | 16 / 57 / 4 | 0,002 | 31 081 frente a 32 457 (−4,2 %) | −4,3 %, 16 / 51 / 4, p = 0,002 | 85 / 215 / 49 | 0,015 | 126 420 frente a 128 464 (−1,6 %) | −1,6 %, 85 / 177 / 49, p = 0,015 |
| Qiskit + Elide frente a Qiskit | 21 / 51 / 5 | 0,009 | 30 095 frente a 31 081 (−3,2 %) | −3,2 %, 21 / 45 / 5, p = 0,009 | 105 / 221 / 23 | < 0,001 | 119 813 frente a 126 420 (−5,2 %) | −5,3 %, 105 / 183 / 23, p = < 0,001 |
| Completo frente a original | 29 / 42 / 6 | < 0,001 | 30 203 frente a 32 457 (−6,9 %) | −7,0 %, 29 / 36 / 6, p = < 0,001 | 116 / 192 / 41 | < 0,001 | 121 411 frente a 128 464 (−5,5 %) | −5,5 %, 116 / 154 / 41, p = < 0,001 |
| Completo frente a Qiskit | 23 / 46 / 8 | 0,032 | 30 203 frente a 31 081 (−2,8 %) | −2,8 %, 23 / 40 / 8, p = 0,032 | 110 / 203 / 36 | < 0,001 | 121 411 frente a 126 420 (−4,0 %) | −4,0 %, 110 / 165 / 36, p = < 0,001 |
| Completo frente a Qiskit + Elide | 8 / 60 / 9 | 0,570 | 30 203 frente a 30 095 (+0,4 %) | +0,4 %, 8 / 54 / 9, p = 0,570 | 25 / 290 / 34 | 0,099 | 121 411 frente a 119 813 (+1,3 %) | +1,3 %, 25 / 252 / 34, p = 0,099 |
| Original frente a opción fija Z0 | 20 / 48 / 9 | 0,330 | 32 457 frente a 32 135 (+1,0 %) | +1,0 %, 20 / 42 / 9, p = 0,330 | 52 / 244 / 53 | 0,251 | 128 464 frente a 126 969 (+1,2 %) | +1,2 %, 52 / 206 / 53, p = 0,251 |
| Qiskit frente a opción fija Z0 | 28 / 41 / 8 | 0,001 | 31 081 frente a 32 135 (−3,3 %) | −3,3 %, 28 / 35 / 8, p = 0,001 | 83 / 220 / 46 | 0,060 | 126 420 frente a 126 969 (−0,4 %) | −0,4 %, 83 / 182 / 46, p = 0,060 |
| Qiskit + Elide frente a opción fija Z0 + E0 | 17 / 54 / 6 | 0,020 | 30 095 frente a 30 880 (−2,5 %) | −2,6 %, 17 / 48 / 6, p = 0,020 | 46 / 268 / 35 | 0,053 | 119 813 frente a 121 312 (−1,2 %) | −1,2 %, 46 / 230 / 35, p = 0,053 |
| Completo frente a opción fija Z0 + E0 | 19 / 51 / 7 | 0,028 | 30 203 frente a 30 880 (−2,2 %) | −2,2 %, 19 / 45 / 7, p = 0,028 | 46 / 262 / 41 | 0,426 | 121 411 frente a 121 312 (+0,1 %) | +0,1 %, 46 / 224 / 41, p = 0,426 |

- Mejora del modelo Qiskit sobre el original en el total de CNOT (prueba): 4,2 %

## Capítulo 4. Elecciones ZX del modelo completo frente al modelo Qiskit + Elide, semilla 42

- Prueba: elige ZX en 24; mejora 4, iguala 17, empeora 3; balance 18 CNOT; ahorro 140; pérdida 122; familias de los aciertos: {'dj': 3, 'qwalk-v-chain': 1}
- Una familia fuera: elige ZX en 50; mejora 12, iguala 29, empeora 9; balance −272 CNOT; ahorro 282; pérdida 554; familias de los aciertos: {'graphstate': 3, 'qwalk-v-chain': 3, 'pricingcall': 2, 'grover-v-chain': 1, 'grover-noancilla': 1, 'pricingput': 1, 'qwalk-noancilla': 1}

## Capítulo 4. Modelo completo frente a Qiskit + Elide por familia, una familia fuera (Tabla 4.6)


| Familia | N | ZX | CNOT Q+E | CNOT completo | Dif. | V / D |
|---|---|---|---|---|---|---|
| dj | 19 | 0 | 480 | 481 | +0,2 % | 3 / 2 |
| graphstate | 18 | 3 | 425 | 406 | −4,5 % | 4 / 2 |
| groundstate_large | 1 | 1 | 695 | 936 | +34,7 % | 0 / 1 |
| grover-noancilla | 4 | 2 | 4 248 | 4 231 | −0,4 % | 1 / 1 |
| grover-v-chain | 4 | 3 | 3 081 | 3 250 | +5,5 % | 1 / 2 |
| portfoliovqe | 16 | 0 | 13 679 | 13 657 | −0,2 % | 1 / 0 |
| pricingcall | 8 | 2 | 4 408 | 4 389 | −0,4 % | 2 / 3 |
| pricingput | 8 | 3 | 4 478 | 4 468 | −0,2 % | 2 / 1 |
| qft | 18 | 0 | 5 478 | 5 479 | +0,0 % | 0 / 1 |
| qftentangled | 19 | 0 | 5 806 | 5 807 | +0,0 % | 2 / 1 |
| qnn | 19 | 0 | 12 127 | 13 485 | +11,2 % | 1 / 11 |
| qpeexact | 19 | 4 | 5 504 | 5 510 | +0,1 % | 0 / 2 |
| qwalk-noancilla | 4 | 1 | 2 503 | 2 480 | −0,9 % | 1 / 0 |
| qwalk-v-chain | 8 | 5 | 17 405 | 17 356 | −0,3 % | 3 / 2 |
| random | 19 | 0 | 14 538 | 14 518 | −0,1 % | 4 / 5 |

- Familias con resultados distintos / iguales: 15 / 14
- Familias en las que el completo reduce / aumenta el total: 8 / 7
- portfoliovqe: dos circuitos con más CNOT de más y su suma: portfoliovqe_indep_qiskit_10, portfoliovqe_indep_qiskit_11: 0
- Mayor pérdida: circuito, opción elegida por el completo y CNOT del circuito de entrada (Z0 y opción): qnn_indep_qiskit_19, Z0, 702 y 702
- Mayor pérdida: CNOT finales del completo y del Qiskit + Elide, y diferencia: 1 752, 1 417 y 335
- Diferencia del total con y sin ese circuito: +1,3 % y +1,1 %

## Capítulo 4. Profundidad del circuito final, semilla 42

- Prueba, Modelo original: 33 938 frente a 34 838 (−2,6 %); V/E/D 16 / 19 / 42; p = 0,030
- Prueba, Modelo Qiskit: 32 783 frente a 34 838 (−5,9 %); V/E/D 21 / 22 / 34; p = 0,433
- Prueba, Modelo Qiskit + Elide: 32 042 frente a 34 838 (−8,0 %); V/E/D 24 / 26 / 27; p = 0,412
- Prueba, Modelo completo: 31 889 frente a 34 838 (−8,5 %); V/E/D 31 / 15 / 31; p = 0,313
- Una familia fuera, Modelo original: 133 317 frente a 133 374 (−0,0 %); V/E/D 92 / 117 / 140; p = 0,033
- Una familia fuera, Modelo Qiskit: 135 483 frente a 133 374 (+1,6 %); V/E/D 87 / 99 / 163; p = < 0,001
- Una familia fuera, Modelo Qiskit + Elide: 125 860 frente a 133 374 (−5,6 %); V/E/D 111 / 103 / 135; p = 0,609
- Una familia fuera, Modelo completo: 124 571 frente a 133 374 (−6,6 %); V/E/D 123 / 92 / 134; p = 0,352

## Capítulo 4. SHAP del modelo completo, semilla 42


| Variable | Valor SHAP medio absoluto |
|---|---|
| opt_z1 | 0,192 |
| ContractIdleWiresInControlFlow | 0,126 |
| opt_z2 | 0,049 |
| TemplateOptimization | 0,049 |
| cx_in | 0,048 |
| CollectCliffords | 0,043 |
| opt_elide | 0,030 |
| liveness | 0,022 |
| zx_edges_per_spider | 0,020 |
| CollectLinearFunctions | 0,019 |
| zx_hadamard_frac | 0,017 |
| cp | 0,016 |


## Capítulo 4. Valoración: parte de la reducción del oráculo que obtiene cada modelo

- Modelo original: prueba 65,4 %; una familia fuera 56,8 %
- Modelo Qiskit: prueba 91,1 %; una familia fuera 64,7 %
- Modelo Qiskit + Elide: prueba 93,0 %; una familia fuera 78,6 %
- Modelo completo: prueba 88,2 %; una familia fuera 69,0 %

## Capítulo 4. Cinco semillas (Tabla 4.7)


| Método | Media prueba | Rango prueba | Sin variacionales prueba | Signif. prueba | Media una familia fuera | Rango una familia fuera | Sin variacionales una familia fuera | Signif. una familia fuera |
|---|---|---|---|---|---|---|---|---|
| Opción fija Z0 | 10,7 % | 10,7–10,7 | -4,8 % (-4,8–-4,8) | 0 de 5 | 11,3 % | 11,3–11,3 | -8,6 % (-8,6–-8,6) | 5 de 5 |
| Opción fija Z0 + E0 | 14,1 % | 14,1–14,1 | -0,7 % (-0,7–-0,7) | 0 de 5 | 15,3 % | 15,3–15,3 | -3,7 % (-3,7–-3,7) | 0 de 5 |
| Modelo original | 8,8 % | 5,5–10,0 | -7,0 % (-10,9–-5,6) | 1 de 5 | 10,9 % | 9,3–13,6 | -9,1 % (-11,2–-5,9) | 3 de 5 |
| Modelo Qiskit | 13,2 % | 12,8–13,6 | -1,8 % (-2,3–-1,3) | 0 de 5 | 11,3 % | 10,5–11,9 | -8,6 % (-9,6–-8,0) | 5 de 5 |
| Modelo Qiskit + Elide | 16,3 % | 15,9–16,4 | 1,8 % (1,4–2,0) | 5 de 5 | 16,5 % | 15,4–18,1 | -2,2 % (-3,6–-0,2) | 3 de 5 |
| Modelo completo | 13,5 % | 2,8–16,3 | -1,5 % (-14,1–1,9) | 5 de 5 | 14,5 % | 12,1–17,0 | -4,7 % (-7,7–-1,6) | 3 de 5 |

- Prueba, qiskit_vs_original, todos: diferencia del total, V/E/D y p por semilla: 42: −4,2 %, 16 / 57 / 4, p = 0,002; 1: −4,9 %, 23 / 45 / 9, p = 0,005; 2: −3,7 %, 17 / 51 / 9, p = 0,035; 3: −3,6 %, 16 / 53 / 8, p = 0,050; 4: −7,7 %, 22 / 47 / 8, p = 0,002
- Prueba, qiskit_vs_original, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −4,3 %, 16 / 51 / 4, p = 0,002; 1: −4,9 %, 23 / 39 / 9, p = 0,005; 2: −3,8 %, 17 / 45 / 9, p = 0,035; 3: −3,7 %, 16 / 47 / 8, p = 0,050; 4: −7,8 %, 22 / 41 / 8, p = 0,002
- Prueba, qiskit_e_vs_qiskit, todos: diferencia del total, V/E/D y p por semilla: 42: −3,2 %, 21 / 51 / 5, p = 0,009; 1: −3,0 %, 21 / 48 / 8, p = 0,017; 2: −3,8 %, 22 / 50 / 5, p = 0,002; 3: −3,7 %, 23 / 50 / 4, p = 0,001; 4: −3,9 %, 22 / 50 / 5, p = 0,002
- Prueba, qiskit_e_vs_qiskit, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −3,2 %, 21 / 45 / 5, p = 0,009; 1: −3,1 %, 21 / 42 / 8, p = 0,017; 2: −3,8 %, 22 / 44 / 5, p = 0,002; 3: −3,7 %, 23 / 44 / 4, p = 0,001; 4: −3,9 %, 22 / 44 / 5, p = 0,002
- Prueba, completo_vs_original, todos: diferencia del total, V/E/D y p por semilla: 42: −6,9 %, 29 / 42 / 6, p = < 0,001; 1: −8,0 %, 31 / 39 / 7, p = < 0,001; 2: −7,0 %, 29 / 39 / 9, p = < 0,001; 3: −7,0 %, 30 / 38 / 9, p = < 0,001; 4: +2,8 %, 31 / 37 / 9, p = < 0,001
- Prueba, completo_vs_original, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −7,0 %, 29 / 36 / 6, p = < 0,001; 1: −8,1 %, 31 / 33 / 7, p = < 0,001; 2: −7,1 %, 29 / 33 / 9, p = < 0,001; 3: −7,1 %, 30 / 32 / 9, p = < 0,001; 4: +2,8 %, 31 / 31 / 9, p = < 0,001
- Prueba, completo_vs_qiskit, todos: diferencia del total, V/E/D y p por semilla: 42: −2,8 %, 23 / 46 / 8, p = 0,032; 1: −3,3 %, 21 / 48 / 8, p = 0,009; 2: −3,4 %, 21 / 48 / 8, p = 0,015; 3: −3,5 %, 24 / 43 / 10, p = 0,006; 4: +11,4 %, 25 / 40 / 12, p = 0,006
- Prueba, completo_vs_qiskit, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −2,8 %, 23 / 40 / 8, p = 0,032; 1: −3,3 %, 21 / 42 / 8, p = 0,009; 2: −3,4 %, 21 / 42 / 8, p = 0,015; 3: −3,6 %, 24 / 37 / 10, p = 0,006; 4: +11,5 %, 25 / 34 / 12, p = 0,006
- Prueba, completo_vs_qiskit_e, todos: diferencia del total, V/E/D y p por semilla: 42: +0,4 %, 8 / 60 / 9, p = 0,570; 1: −0,3 %, 8 / 61 / 8, p = 0,587; 2: +0,4 %, 9 / 59 / 9, p = 0,862; 3: +0,2 %, 6 / 61 / 10, p = 0,379; 4: +16,0 %, 7 / 57 / 13, p = 0,640
- Prueba, completo_vs_qiskit_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: +0,4 %, 8 / 54 / 9, p = 0,570; 1: −0,3 %, 8 / 55 / 8, p = 0,587; 2: +0,4 %, 9 / 53 / 9, p = 0,862; 3: +0,2 %, 6 / 55 / 10, p = 0,379; 4: +16,1 %, 7 / 51 / 13, p = 0,640
- Prueba, original_vs_fija, todos: diferencia del total, V/E/D y p por semilla: 42: +1,0 %, 20 / 48 / 9, p = 0,330; 1: +2,1 %, 17 / 50 / 10, p = 0,895; 2: +1,0 %, 19 / 47 / 11, p = 0,465; 3: +0,8 %, 22 / 45 / 10, p = 0,270; 4: +5,8 %, 21 / 37 / 19, p = 0,389
- Prueba, original_vs_fija, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: +1,0 %, 20 / 42 / 9, p = 0,330; 1: +2,1 %, 17 / 44 / 10, p = 0,895; 2: +1,0 %, 19 / 41 / 11, p = 0,465; 3: +0,8 %, 22 / 39 / 10, p = 0,270; 4: +5,9 %, 21 / 31 / 19, p = 0,389
- Prueba, qiskit_vs_fija, todos: diferencia del total, V/E/D y p por semilla: 42: −3,3 %, 28 / 41 / 8, p = 0,001; 1: −2,9 %, 26 / 42 / 9, p = 0,008; 2: −2,8 %, 25 / 42 / 10, p = 0,013; 3: −2,9 %, 27 / 41 / 9, p = 0,008; 4: −2,4 %, 26 / 40 / 11, p = 0,048
- Prueba, qiskit_vs_fija, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −3,3 %, 28 / 35 / 8, p = 0,001; 1: −2,9 %, 26 / 36 / 9, p = 0,008; 2: −2,8 %, 25 / 36 / 10, p = 0,013; 3: −2,9 %, 27 / 35 / 9, p = 0,008; 4: −2,4 %, 26 / 34 / 11, p = 0,048
- Prueba, qiskit_e_vs_fija_e, todos: diferencia del total, V/E/D y p por semilla: 42: −2,5 %, 17 / 54 / 6, p = 0,020; 1: −2,0 %, 16 / 54 / 7, p = 0,057; 2: −2,7 %, 15 / 58 / 4, p = 0,003; 3: −2,7 %, 16 / 57 / 4, p = 0,003; 4: −2,4 %, 18 / 52 / 7, p = 0,032
- Prueba, qiskit_e_vs_fija_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −2,6 %, 17 / 48 / 6, p = 0,020; 1: −2,1 %, 16 / 48 / 7, p = 0,057; 2: −2,7 %, 15 / 52 / 4, p = 0,003; 3: −2,7 %, 16 / 51 / 4, p = 0,003; 4: −2,4 %, 18 / 46 / 7, p = 0,032
- Prueba, completo_vs_fija_e, todos: diferencia del total, V/E/D y p por semilla: 42: −2,2 %, 19 / 51 / 7, p = 0,028; 1: −2,3 %, 17 / 50 / 10, p = 0,077; 2: −2,3 %, 18 / 50 / 9, p = 0,032; 3: −2,5 %, 15 / 55 / 7, p = 0,019; 4: +13,2 %, 19 / 48 / 10, p = 0,076
- Prueba, completo_vs_fija_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −2,2 %, 19 / 45 / 7, p = 0,028; 1: −2,3 %, 17 / 44 / 10, p = 0,077; 2: −2,3 %, 18 / 44 / 9, p = 0,032; 3: −2,5 %, 15 / 49 / 7, p = 0,019; 4: +13,3 %, 19 / 42 / 10, p = 0,076
- Una familia fuera, qiskit_vs_original, todos: diferencia del total, V/E/D y p por semilla: 42: −1,6 %, 85 / 215 / 49, p = 0,015; 1: −0,6 %, 74 / 200 / 75, p = 0,677; 2: +2,6 %, 51 / 238 / 60, p = 0,043; 3: −2,2 %, 100 / 203 / 46, p = < 0,001; 4: −0,3 %, 51 / 256 / 42, p = 0,727
- Una familia fuera, qiskit_vs_original, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −1,6 %, 85 / 177 / 49, p = 0,015; 1: −0,6 %, 74 / 162 / 75, p = 0,677; 2: +2,6 %, 51 / 200 / 60, p = 0,043; 3: −2,2 %, 100 / 165 / 46, p = < 0,001; 4: −0,3 %, 51 / 218 / 42, p = 0,727
- Una familia fuera, qiskit_e_vs_qiskit, todos: diferencia del total, V/E/D y p por semilla: 42: −5,2 %, 105 / 221 / 23, p = < 0,001; 1: −5,4 %, 113 / 209 / 27, p = < 0,001; 2: −7,7 %, 119 / 197 / 33, p = < 0,001; 3: −5,7 %, 121 / 202 / 26, p = < 0,001; 4: −5,2 %, 115 / 198 / 36, p = < 0,001
- Una familia fuera, qiskit_e_vs_qiskit, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −5,3 %, 105 / 183 / 23, p = < 0,001; 1: −5,5 %, 113 / 171 / 27, p = < 0,001; 2: −7,8 %, 119 / 159 / 33, p = < 0,001; 3: −5,7 %, 121 / 164 / 26, p = < 0,001; 4: −5,3 %, 115 / 160 / 36, p = < 0,001
- Una familia fuera, completo_vs_original, todos: diferencia del total, V/E/D y p por semilla: 42: −5,5 %, 116 / 192 / 41, p = < 0,001; 1: −2,4 %, 124 / 161 / 64, p = < 0,001; 2: −4,0 %, 113 / 198 / 38, p = < 0,001; 3: −6,7 %, 131 / 172 / 46, p = < 0,001; 4: −1,4 %, 99 / 199 / 51, p = < 0,001
- Una familia fuera, completo_vs_original, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −5,5 %, 116 / 154 / 41, p = < 0,001; 1: −2,4 %, 124 / 123 / 64, p = < 0,001; 2: −4,0 %, 113 / 160 / 38, p = < 0,001; 3: −6,7 %, 131 / 134 / 46, p = < 0,001; 4: −1,4 %, 99 / 161 / 51, p = < 0,001
- Una familia fuera, completo_vs_qiskit, todos: diferencia del total, V/E/D y p por semilla: 42: −4,0 %, 110 / 203 / 36, p = < 0,001; 1: −1,8 %, 113 / 194 / 42, p = < 0,001; 2: −6,4 %, 120 / 204 / 25, p = < 0,001; 3: −4,6 %, 122 / 188 / 39, p = < 0,001; 4: −1,1 %, 112 / 193 / 44, p = < 0,001
- Una familia fuera, completo_vs_qiskit, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −4,0 %, 110 / 165 / 36, p = < 0,001; 1: −1,8 %, 113 / 156 / 42, p = < 0,001; 2: −6,5 %, 120 / 166 / 25, p = < 0,001; 3: −4,6 %, 122 / 150 / 39, p = < 0,001; 4: −1,1 %, 112 / 155 / 44, p = < 0,001
- Una familia fuera, completo_vs_qiskit_e, todos: diferencia del total, V/E/D y p por semilla: 42: +1,3 %, 25 / 290 / 34, p = 0,099; 1: +3,9 %, 47 / 251 / 51, p = 0,553; 2: +1,4 %, 51 / 259 / 39, p = 0,625; 3: +1,1 %, 29 / 286 / 34, p = 0,872; 4: +4,3 %, 47 / 262 / 40, p = 0,572
- Una familia fuera, completo_vs_qiskit_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: +1,3 %, 25 / 252 / 34, p = 0,099; 1: +3,9 %, 47 / 213 / 51, p = 0,553; 2: +1,4 %, 51 / 221 / 39, p = 0,625; 3: +1,1 %, 29 / 248 / 34, p = 0,872; 4: +4,4 %, 47 / 224 / 40, p = 0,572
- Una familia fuera, original_vs_fija, todos: diferencia del total, V/E/D y p por semilla: 42: +1,2 %, 52 / 244 / 53, p = 0,251; 1: +1,6 %, 54 / 248 / 47, p = 0,661; 2: −2,5 %, 92 / 206 / 51, p = 0,002; 3: +2,4 %, 51 / 224 / 74, p = 0,002; 4: −0,3 %, 68 / 229 / 52, p = 0,214
- Una familia fuera, original_vs_fija, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: +1,2 %, 52 / 206 / 53, p = 0,251; 1: +1,6 %, 54 / 210 / 47, p = 0,661; 2: −2,5 %, 92 / 168 / 51, p = 0,002; 3: +2,4 %, 51 / 186 / 74, p = 0,002; 4: −0,3 %, 68 / 191 / 52, p = 0,214
- Una familia fuera, qiskit_vs_fija, todos: diferencia del total, V/E/D y p por semilla: 42: −0,4 %, 83 / 220 / 46, p = 0,060; 1: +0,9 %, 81 / 196 / 72, p = 0,465; 2: +0,1 %, 86 / 214 / 49, p = 0,081; 3: +0,1 %, 91 / 202 / 56, p = 0,268; 4: −0,6 %, 85 / 204 / 60, p = 0,345
- Una familia fuera, qiskit_vs_fija, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −0,4 %, 83 / 182 / 46, p = 0,060; 1: +0,9 %, 81 / 158 / 72, p = 0,465; 2: +0,1 %, 86 / 176 / 49, p = 0,081; 3: +0,1 %, 91 / 164 / 56, p = 0,268; 4: −0,6 %, 85 / 166 / 60, p = 0,345
- Una familia fuera, qiskit_e_vs_fija_e, todos: diferencia del total, V/E/D y p por semilla: 42: −1,2 %, 46 / 268 / 35, p = 0,053; 1: −0,1 %, 46 / 264 / 39, p = 0,948; 2: −3,3 %, 53 / 262 / 34, p = 0,013; 3: −1,2 %, 53 / 263 / 33, p = 0,015; 4: −1,4 %, 32 / 286 / 31, p = 0,824
- Una familia fuera, qiskit_e_vs_fija_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: −1,2 %, 46 / 230 / 35, p = 0,053; 1: −0,1 %, 46 / 226 / 39, p = 0,948; 2: −3,4 %, 53 / 224 / 34, p = 0,013; 3: −1,2 %, 53 / 225 / 33, p = 0,015; 4: −1,4 %, 32 / 248 / 31, p = 0,824
- Una familia fuera, completo_vs_fija_e, todos: diferencia del total, V/E/D y p por semilla: 42: +0,1 %, 46 / 262 / 41, p = 0,426; 1: +3,8 %, 53 / 248 / 48, p = 0,746; 2: −2,0 %, 63 / 256 / 30, p = < 0,001; 3: −0,0 %, 59 / 236 / 54, p = 0,466; 4: +2,9 %, 48 / 259 / 42, p = 0,288
- Una familia fuera, completo_vs_fija_e, sin variacionales: diferencia del total, V/E/D y p por semilla: 42: +0,1 %, 46 / 224 / 41, p = 0,426; 1: +3,8 %, 53 / 210 / 48, p = 0,746; 2: −2,0 %, 63 / 218 / 30, p = < 0,001; 3: −0,0 %, 59 / 198 / 54, p = 0,466; 4: +2,9 %, 48 / 221 / 42, p = 0,288
- Prueba, semilla 4: circuito con mayor pérdida del modelo completo frente a Qiskit + Elide: grover-v-chain_indep_qiskit_9: completo Z1 config 21, CNOT tras la extracción 1 824 (original 1 272), CNOT finales 7 054; Qiskit + Elide Z0 config 13, CNOT finales 2 035; diferencia +5 019
- Una familia fuera, opción y CNOT finales del modelo completo en qnn_indep_qiskit_19 por semilla: 42: Z0 (1 752); 1: E0 (1 511); 2: E0 (1 417); 3: Z0 (1 417); 4: Z0 (1 417)

## Capítulo 4. Valoración: fallos de las opciones ZX

- Fallos de Z1 y Z2 sobre el total: 2777 de 3160 (87,9 %)

## Capítulo 4. Comprobación de ElidePermutations por simulación

- Circuitos modificados / simulados (hasta 16 cúbits) / con la misma distribución: 88 / 68 / 68

## Anexo B. Compilaciones repetidas en el primer equipo

- Circuitos y compilaciones comparadas / con alguna diferencia: 8 circuitos; 1488 / 8
- Campos distintos en las compilaciones: {'final_depth': 8}
- Diferencia de profundidad final (capas): 1 a 3; opciones Z1, Z2
- Diferencias en la etapa ZX y las referencias: qpeexact_indep_qiskit_15 zx.Z1 equivalence: no_information (guardado) y equivalent_up_to_global_phase (nuevo)
