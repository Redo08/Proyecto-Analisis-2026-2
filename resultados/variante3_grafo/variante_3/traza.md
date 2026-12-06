# Variante 3 — nodos relacionados · caso variante_3 (versión 1.7.0)

## Caso aditivo: U_i = u_i(x_i) + γ Σ_{j vecino} p_ij h(x_j)

B = 8, γ = 1.0, h = tabla 'h' de la entrada (0 / 3 / 5 / 6). Participan todos los nodos de la entrada. Pesos: p_ij = 1 si son vecinos (sin pesos).

| Nodo | Tope | u_i(0..tope) |
|---|---|---|
| N01 | 3 | 0 / 6 / 10 / 12 |
| N02 | 3 | 0 / 5 / 8 / 9 |
| N03 | 3 | 0 / 7 / 11 / 13 |
| N04 | 3 | 0 / 4 / 7 / 8 |
| N05 | 3 | 0 / 8 / 13 / 15 |
| N06 | 3 | 0 / 3 / 5 / 6 |
| N07 | 3 | 0 / 6 / 9 / 11 |
| N08 | 3 | 0 / 5 / 7 / 8 |
| N09 | 3 | 0 / 4 / 7 / 9 |
| N10 | 3 | 0 / 9 / 13 / 15 |

| Nodo | Vecinos |
|---|---|
| N01 | N02, N03 |
| N02 | N01, N03, N05 |
| N03 | N01, N02, N04 |
| N04 | N03, N05, N06 |
| N05 | N02, N04, N06, N08 |
| N06 | N04, N05, N07 |
| N07 | N06, N08, N09 |
| N08 | N05, N07, N09 |
| N09 | N07, N08, N10 |
| N10 | N09 |

Agrupando por nodo, U = Σ_j v_j(x_j) con v_j(x) = u_j(x) + γ π_j h(x), π_j = Σ_{i vecino} p_ij:

| Nodo | π_j | Tope | x_j (voraz sobre v_j) | U_i | x_j si se ignoran los vecinos |
|---|---|---|---|---|---|
| N01 | 2 | 3 | 0 | 6 | 1 |
| N02 | 3 | 3 | 1 | 13 | 1 |
| N03 | 3 | 3 | 1 | 13 | 1 |
| N04 | 3 | 3 | 1 | 12 | 0 |
| N05 | 4 | 3 | 2 | 22 | 2 |
| N06 | 3 | 3 | 0 | 11 | 0 |
| N07 | 3 | 3 | 1 | 12 | 1 |
| N08 | 3 | 3 | 1 | 16 | 1 |
| N09 | 3 | 3 | 1 | 10 | 0 |
| N10 | 1 | 3 | 0 | 3 | 1 |

Unidades en orden (ganancia de v_j): N05 (+20), N03 (+16), N07 (+15), N02 (+14), N08 (+14), N04 (+13), N05 (+13), N09 (+13).

**U = 118** (óptimo; la programación dinámica da 118). Si se reparte ignorando a los vecinos: U = 116.

**Tiempo** del voraz sobre v_j (mediana de las repeticiones, time.perf_counter, sin traza): 0.018 ms.

## Caso de competencia: U_i = u_i(x_i) (1 − γ Σ_{j vecino} p_ij x_j / B)

B = 2, γ = 1.0. Participan todos los nodos de la entrada. Pesos: p_ij = 1 si son vecinos (sin pesos).

| Nodo | Tope | u_i(0..tope) |
|---|---|---|
| N01 | 3 | 0 / 3 / 5 / 6 |
| N02 | 3 | 0 / 3 / 5 / 6 |
| N03 | 3 | 0 / 3 / 5 / 6 |
| N04 | 3 | 0 / 3 / 5 / 6 |
| N05 | 3 | 0 / 3 / 5 / 6 |
| N06 | 3 | 0 / 3 / 5 / 6 |
| N07 | 3 | 0 / 3 / 5 / 6 |
| N08 | 3 | 0 / 3 / 5 / 6 |
| N09 | 3 | 0 / 11 / 18 / 20 |
| N10 | 3 | 0 / 12 / 16 / 17 |

| Nodo | Vecinos |
|---|---|
| N01 | N02, N03 |
| N02 | N01, N03, N05 |
| N03 | N01, N02, N04 |
| N04 | N03, N05, N06 |
| N05 | N02, N04, N06, N08 |
| N06 | N04, N05, N07 |
| N07 | N06, N08, N09 |
| N08 | N05, N07, N09 |
| N09 | N07, N08, N10 |
| N10 | N09 |

### Voraz consciente (por ganancia total: cada unidad al nodo que más aumenta U)

- Unidad 1: mejores ΔU N10 +12.000, N09 +11.000, N01 +3.000, N02 +3.000 → **N10** (U = 12.000).
- Unidad 2: mejores ΔU N10 +4.000, N01 +3.000, N02 +3.000, N03 +3.000 → **N10** (U = 16.000).

### Búsqueda local (movimientos de bloque mientras mejoren U)

| Iteración | Movimiento | Unidades | Desde | Hacia | U |
|---|---|---|---|---|---|
| 1 | transferir | 2 | N10 | N09 | 18.0000 |

### Comparación

| Método | Reparto (solo x > 0) | U | Tiempo (ms) |
|---|---|---|---|
| Voraz de la Parte 1 (ignora la competencia) | N09=1, N10=1 | 11.5 | — |
| Voraz consciente (por ganancia total) | N10=2 | 16 | 0.016 |
| Heurística entregada (búsqueda local desde varios arranques) | N09=2 | 18 | 2.036 |
| Óptimo exacto (ramificación y poda, 4 nodos) | N09=2 | 18 | 0.074 (1 ejecución) |

Tiempos: mediana de las repeticiones con time.perf_counter, sin traza ni verificación.

¿El voraz consciente es óptimo? **no**. ¿La heurística es óptima? **sí**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [aditivo] Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 8 | 8 | CUMPLE |
| [aditivo] se reparte min(B, Σ topes) | 8 | 8 | CUMPLE |
| [aditivo] U por definición (nodo por nodo) = Σ v_j(x_j) (separabilidad) | diferencia 0 | 0.00e+00 | CUMPLE |
| [aditivo] ganancias de v_j entregadas en orden no creciente | sí | sí | CUMPLE |
| [aditivo] voraz = óptimo por programación dinámica (mochila acotada, sin suponer concavidad) | 118.000000 | 118.000000 | CUMPLE |
| [aditivo] U(voraz con vecinos) >= U(reparto que ignora a los vecinos) | >= 116.0000 | 118.0000 | CUMPLE |
| [competencia] ignora la competencia: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] voraz consciente: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] heurística: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] factores 1 − γ Σ p_ij x_j / B >= 0 | >= 0 | 0.0000 | CUMPLE |
| [competencia] U acumulada por el voraz consciente = U recalculada | 16.000000 | 16.000000 | CUMPLE |
| [competencia] heurística >= voraz consciente | >= 16.0000 | 18.0000 | CUMPLE |
| [competencia] heurística en óptimo local (ningún movimiento de bloque mejora) | sí | sí | CUMPLE |
| [competencia] óptimo exacto >= todos los métodos | >= 18.0000 | 18.0000 | CUMPLE |
