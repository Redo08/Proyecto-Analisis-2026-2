# Variante 1 — costos de participación · caso entrada_G2_red_15_nodos (versión 1.4.0)

N = 15, presupuesto de participación L = 20, universo de 20 elementos. Costos: sintéticos: semilla 2026, costos enteros en [1, 5], L = 20 = round(k * costo promedio) (src/generar_costos.py). f(A) = número de elementos distintos que cubren los nodos de A.

| Nodo | Costo c_j | Cubre | |S_j| |
|---|---|---|---|
| N01 | 1 | C11, C17, C19 | 3 |
| N02 | 3 | C08, C14, C18 | 3 |
| N03 | 5 | C01, C02, C08, C10, C15, C16, C18 | 7 |
| N04 | 5 | C04, C10, C15 | 3 |
| N05 | 1 | C07, C11, C16 | 3 |
| N06 | 2 | C03, C09, C12, C13, C18, C19 | 6 |
| N07 | 5 | C03, C10, C17, C18, C19 | 5 |
| N08 | 5 | C01, C05, C06, C10, C12, C19 | 6 |
| N09 | 5 | C03, C04, C07, C13, C14, C16 | 6 |
| N10 | 4 | C07, C09, C13, C14, C16, C17, C20 | 7 |
| N11 | 5 | C01, C03, C08, C13, C16, C17, C19 | 7 |
| N12 | 5 | C04, C14, C17 | 3 |
| N13 | 4 | C04, C05, C08, C11, C15, C16 | 6 |
| N14 | 5 | C09, C10, C13, C18, C19, C20 | 6 |
| N15 | 4 | C05, C07, C10, C13, C14, C16, C18 | 7 |

**Tiempos** (mediana de 5 repeticiones, time.perf_counter, sin traza): voraz modificado 0.035 ms; enumeración parcial + reparto 2.506 ms; óptimo exacto (PD, 1 ejecución) 2.532 ms.

## 1. Voraz modificado (Khuller et al., 1999, Algoritmo 1) — garantía (1/2)(1−1/e)

Voraz por razón Δ/c: en cada paso se toma el candidato de mayor razón; si no cabe en L se descarta y se sigue con los demás. Termina cuando ningún candidato aporta elementos nuevos.

| Paso | 3 mejores razones Δ/c | Nodo | Δ | c | Δ/c | Acción | c(G) | f(G) |
|---|---|---|---|---|---|---|---|---|
| 1 | N01 (3/1=3.00), N05 (3/1=3.00), N06 (6/2=3.00) | N01 | 3 | 1 | 3.000 | agregado | 1 | 3 |
| 2 | N06 (5/2=2.50), N05 (2/1=2.00), N15 (7/4=1.75) | N06 | 5 | 2 | 2.500 | agregado | 3 | 8 |
| 3 | N05 (2/1=2.00), N13 (5/4=1.25), N15 (5/4=1.25) | N05 | 2 | 1 | 2.000 | agregado | 4 | 10 |
| 4 | N03 (5/5=1.00), N13 (4/4=1.00), N08 (4/5=0.80) | N03 | 5 | 5 | 1.000 | agregado | 9 | 15 |
| 5 | N10 (2/4=0.50), N13 (2/4=0.50), N15 (2/4=0.50) | N10 | 2 | 4 | 0.500 | agregado | 13 | 17 |
| 6 | N13 (2/4=0.50), N08 (2/5=0.40), N15 (1/4=0.25) | N13 | 2 | 4 | 0.500 | agregado | 17 | 19 |
| 7 | N08 (1/5=0.20), N02 (0/3=0.00), N04 (0/5=0.00) | N08 | 1 | 5 | 0.200 | descartado: no cabe | 17 | 19 |

Voraz por razón: ['N01', 'N06', 'N05', 'N03', 'N10', 'N13'], f = 19, c = 17. Mejor nodo individual: N03 con f = 7. **Gana: voraz por razón** → A = ['N01', 'N06', 'N05', 'N03', 'N10', 'N13'], f(A) = 19.

## 2. Enumeración parcial (Khuller et al., 1999, Algoritmo 2) — garantía 1−1/e (selección entregada)

Se evaluaron 120 grupos factibles de 1 o 2 nodos y se completó con el voraz por razón cada uno de los 455 grupos factibles de 3 nodos (8193 evaluaciones de f/Δ).

Gana el grupo inicial ['N01', 'N09', 'N10']; su voraz por razón:

| Paso | 3 mejores razones Δ/c | Nodo | Δ | c | Δ/c | Acción | c(G) | f(G) |
|---|---|---|---|---|---|---|---|---|
| 1 | N03 (6/5=1.20), N06 (2/2=1.00), N08 (5/5=1.00) | N03 | 6 | 5 | 1.200 | agregado | 15 | 17 |
| 2 | N08 (3/5=0.60), N06 (1/2=0.50), N13 (1/4=0.25) | N08 | 3 | 5 | 0.600 | agregado | 20 | 20 |

**A = ['N01', 'N09', 'N10', 'N03', 'N08'], f(A) = 20, c(A) = 20 ≤ L = 20.**

**Óptimo exacto (programación dinámica OPT(i, b, C)):** A* = ['N01', 'N03', 'N08', 'N09', 'N10'], f* = 20, c(A*) = 20; 6972 subproblemas o nodos. Razones: voraz modificado 0.9500 (cota 0.3161), enumeración parcial 1.0000 (cota 0.6321).

## 3. Reparto de B entre los elegidos (Parte 1, sin cambios)

| Unidad | Nodo | Ganancia | x del nodo | Siguiente ganancia |
|---|---|---|---|---|
| 1 | N10 | 8.5950 | 1 | 5.0278 |
| 2 | N08 | 7.3474 | 1 | 4.2979 |
| 3 | N09 | 6.8622 | 1 | 4.0141 |
| 4 | N03 | 6.3076 | 1 | 3.6897 |
| 5 | N01 | 5.8918 | 1 | 3.4465 |
| 6 | N10 | 5.0278 | 2 | 3.5673 |
| 7 | N08 | 4.2979 | 2 | 3.0494 |
| 8 | N09 | 4.0141 | 2 | 2.8481 |
| 9 | N03 | 3.6897 | 2 | 2.6179 |
| 10 | N10 | 3.5673 | 3 | 2.7670 |
| 11 | N01 | 3.4465 | 2 | 2.4453 |
| 12 | N08 | 3.0494 | 3 | 2.3653 |
| 13 | N09 | 2.8481 | 3 | 2.2091 |
| 14 | N10 | 2.7670 | 4 | 2.2608 |
| 15 | N03 | 2.6179 | 3 | 2.0306 |
| 16 | N01 | 2.4453 | 3 | 1.8967 |
| 17 | N08 | 2.3653 | 4 | 1.9326 |
| 18 | N10 | 2.2608 | 5 | 1.9115 |
| 19 | N09 | 2.2091 | 4 | 1.8050 |
| 20 | N03 | 2.0306 | 4 | 1.6591 |
| 21 | N08 | 1.9326 | 5 | 1.6340 |
| 22 | N10 | 1.9115 | 6 | 1.6558 |
| 23 | N01 | 1.8967 | 4 | 1.5497 |
| 24 | N09 | 1.8050 | 5 | 1.5261 |
| 25 | N03 | 1.6591 | 5 | 1.4028 |
| 26 | N10 | 1.6558 | 7 | 1.4605 |
| 27 | N08 | 1.6340 | 6 | 1.4154 |
| 28 | N01 | 1.5497 | 5 | 1.3103 |
| 29 | N09 | 1.5261 | 6 | 1.3220 |
| 30 | N10 | 1.4605 | 8 | 1.3065 |

Reparto final: N01=5, N09=6, N10=8, N03=5, N08=6; utilidad total = 98.6717.

## 4. Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| voraz modificado: costo de participación c(A) <= L | <= 20 | 17 | CUMPLE |
| voraz modificado: nodos distintos y válidos | sí | sí | CUMPLE |
| voraz modificado: f(A) recalculada desde cero | 19 | 19 | CUMPLE |
| enumeración parcial: costo de participación c(A) <= L | <= 20 | 20 | CUMPLE |
| enumeración parcial: nodos distintos y válidos | sí | sí | CUMPLE |
| enumeración parcial: f(A) recalculada desde cero | 20 | 20 | CUMPLE |
| voraz modificado = máx(voraz por razón, mejor individual) | 19 | 19 | CUMPLE |
| Σ x = B (reparto entre los elegidos) | 30 | 30 | CUMPLE |
| x_i entero >= 0 | sí | sí | CUMPLE |
| ganancias del reparto no crecientes | sí | sí | CUMPLE |
| óptimo exacto: c(A*) <= L y f(A*) recalculada = f* | 20 | 20 | CUMPLE |
| f* >= f(enumeración parcial) y f* >= f(voraz modificado) | >= 20 | 20 | CUMPLE |
| garantía voraz modificado: f >= (1/2)(1-1/e) f* | >= 6.321 | 19 | CUMPLE |
| garantía enumeración parcial: f >= (1-1/e) f* | >= 12.642 | 20 | CUMPLE |
