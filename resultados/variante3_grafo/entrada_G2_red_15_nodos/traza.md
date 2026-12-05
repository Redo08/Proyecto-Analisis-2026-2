# Variante 3 — nodos relacionados · caso entrada_G2_red_15_nodos (versión 1.4.0)

## Caso aditivo: U_i = u_i(x_i) + γ Σ_{j vecino} p_ij h(x_j)

B = 30, γ = 0.5, h = ln(1+x). Participan los k = 5 nodos de la selección voraz (Parte 2). Pesos: peso_influencia de la entrada.

Selección (Parte 2, sin cambios): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Vecinos (peso) |
|---|---|
| N03 | N10 (0.45), N08 (0.4), N09 (0.75), N01 (0.6) |
| N10 | N03 (0.45), N08 (0.45), N09 (0.45), N01 (0.45) |
| N08 | N03 (0.4), N10 (0.45), N09 (0.75), N01 (0.4) |
| N09 | N03 (0.75), N10 (0.45), N08 (0.75), N01 (0.75) |
| N01 | N03 (0.6), N10 (0.45), N08 (0.4), N09 (0.75) |

Agrupando por nodo, U = Σ_j v_j(x_j) con v_j(x) = u_j(x) + γ π_j h(x), π_j = Σ_{i vecino} p_ij:

| Nodo | π_j | Tope | x_j (voraz sobre v_j) | U_i | x_j si se ignoran los vecinos |
|---|---|---|---|---|---|
| N03 | 2.2 | 30 | 6 | 19.8321 | 5 |
| N10 | 1.8 | 30 | 7 | 27.5017 | 8 |
| N08 | 2 | 30 | 6 | 22.5718 | 6 |
| N09 | 2.7 | 30 | 6 | 21.8637 | 6 |
| N01 | 2.2 | 30 | 5 | 17.4005 | 5 |

Unidades en orden (ganancia de v_j): N10 (+9.21886), N08 (+8.04051), N09 (+7.79791), N03 (+7.0701), N01 (+6.65421), N10 (+5.39269), N08 (+4.7034), N09 (+4.56148), N03 (+4.13574), N01 (+3.89247), N10 (+3.82617), N08 (+3.33711), N09 (+3.23642), N10 (+2.96781), N03 (+2.93436), N01 (+2.76175), N08 (+2.58847), N09 (+2.51036), N10 (+2.42488), N03 (+2.27606), N01 (+2.14218), N08 (+2.11493), N09 (+2.05112), N10 (+2.0502), N03 (+1.85968), N08 (+1.78815), N10 (+1.77597), N01 (+1.75029), N09 (+1.7342), N03 (+1.57234).

**U = 109.17** (óptimo; la programación dinámica da 109.17). Si se reparte ignorando a los vecinos: U = 109.164.

## Caso de competencia: U_i = u_i(x_i) (1 − γ Σ_{j vecino} p_ij x_j / B)

B = 30, γ = 0.3. Participan los k = 5 nodos de la selección voraz (Parte 2). Pesos: peso_influencia de la entrada.

| Nodo | Vecinos (peso) |
|---|---|
| N03 | N10 (0.45), N08 (0.4), N09 (0.75), N01 (0.6) |
| N10 | N03 (0.45), N08 (0.45), N09 (0.45), N01 (0.45) |
| N08 | N03 (0.4), N10 (0.45), N09 (0.75), N01 (0.4) |
| N09 | N03 (0.75), N10 (0.45), N08 (0.75), N01 (0.75) |
| N01 | N03 (0.6), N10 (0.45), N08 (0.4), N09 (0.75) |

### Voraz consciente (por ganancia total: cada unidad al nodo que más aumenta U)

- Unidad 1: mejores ΔU N10 +8.595, N08 +7.347, N09 +6.862, N03 +6.308 → **N10** (U = 8.595).
- Unidad 2: mejores ΔU N08 +7.276, N09 +6.793, N03 +6.241, N01 +5.827 → **N08** (U = 15.871).
- Unidad 3: mejores ΔU N09 +6.686, N03 +6.186, N01 +5.774, N10 +4.972 → **N09** (U = 22.557).
- Unidad 4: mejores ΔU N03 +6.087, N01 +5.678, N10 +4.919, N08 +4.156 → **N03** (U = 28.644).
- Unidad 5: mejores ΔU N01 +5.605, N10 +4.868, N08 +4.114, N09 +3.795 → **N01** (U = 34.249).
- Unidad 6: mejores ΔU N10 +4.818, N08 +4.073, N09 +3.720, N03 +3.454 → **N10** (U = 39.067).
- Unidad 7: mejores ΔU N08 +4.031, N09 +3.680, N03 +3.414, N10 +3.384 → **N08** (U = 43.098).
- Unidad 8: mejores ΔU N09 +3.617, N03 +3.382, N10 +3.349, N01 +3.144 → **N09** (U = 46.716).
- Unidad 9: mejores ΔU N03 +3.325, N10 +3.315, N01 +3.088, N08 +2.760 → **N03** (U = 50.040).
- Unidad 10: mejores ΔU N10 +3.282, N01 +3.045, N08 +2.733, N09 +2.448 → **N10** (U = 53.322).
- Unidad 11: mejores ΔU N01 +3.014, N08 +2.703, N10 +2.507, N09 +2.419 → **N01** (U = 56.336).
- Unidad 12: mejores ΔU N08 +2.677, N10 +2.479, N09 +2.372, N03 +2.229 → **N08** (U = 59.014).
- Unidad 13: mejores ΔU N10 +2.453, N09 +2.327, N03 +2.207, N01 +2.039 → **N10** (U = 61.466).
- Unidad 14: mejores ΔU N09 +2.302, N03 +2.182, N01 +2.016, N08 +2.001 → **N09** (U = 63.769).
- Unidad 15: mejores ΔU N03 +2.142, N01 +1.976, N08 +1.962, N10 +1.944 → **N03** (U = 65.910).
- Unidad 16: mejores ΔU N01 +1.946, N08 +1.942, N10 +1.922, N09 +1.672 → **N01** (U = 67.856).
- Unidad 17: mejores ΔU N08 +1.922, N10 +1.901, N09 +1.637, N03 +1.565 → **N08** (U = 69.778).
- Unidad 18: mejores ΔU N10 +1.880, N09 +1.603, N03 +1.548, N08 +1.518 → **N10** (U = 71.658).
- Unidad 19: mejores ΔU N09 +1.583, N10 +1.551, N03 +1.528, N08 +1.499 → **N09** (U = 73.241).
- Unidad 20: mejores ΔU N10 +1.533, N03 +1.497, N08 +1.468, N01 +1.369 → **N10** (U = 74.774).
- Unidad 21: mejores ΔU N03 +1.479, N08 +1.450, N01 +1.352, N10 +1.293 → **N03** (U = 76.253).
- Unidad 22: mejores ΔU N08 +1.435, N01 +1.329, N10 +1.277, N09 +1.173 → **N08** (U = 77.687).
- Unidad 23: mejores ΔU N01 +1.313, N10 +1.260, N08 +1.161, N09 +1.145 → **N01** (U = 79.001).
- Unidad 24: mejores ΔU N10 +1.244, N08 +1.147, N09 +1.117, N03 +1.105 → **N10** (U = 80.245).
- Unidad 25: mejores ΔU N08 +1.132, N09 +1.101, N03 +1.091, N10 +1.064 → **N08** (U = 81.377).
- Unidad 26: mejores ΔU N03 +1.077, N09 +1.075, N10 +1.050, N01 +0.974 → **N03** (U = 82.455).
- Unidad 27: mejores ΔU N09 +1.049, N10 +1.036, N01 +0.955, N08 +0.922 → **N09** (U = 83.504).
- Unidad 28: mejores ΔU N10 +1.021, N01 +0.930, N08 +0.898, N03 +0.825 → **N10** (U = 84.526).
- Unidad 29: mejores ΔU N01 +0.916, N08 +0.885, N10 +0.881, N03 +0.812 → **N01** (U = 85.442).
- Unidad 30: mejores ΔU N08 +0.873, N10 +0.868, N03 +0.794, N09 +0.774 → **N08** (U = 86.315).

### Búsqueda local (movimientos de bloque mientras mejoren U)

Ningún movimiento mejora el reparto del voraz consciente: ya es un óptimo local.

### Comparación

| Método | Reparto (solo x > 0) | U |
|---|---|---|
| Voraz de la Parte 1 (ignora la competencia) | {'N03': 5, 'N10': 8, 'N08': 6, 'N09': 6, 'N01': 5} | 86.2161 |
| Voraz consciente (por ganancia total) | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |
| Heurística (consciente + búsqueda local) | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |
| Óptimo exacto (ramificación y poda, 23473 nodos) | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |

¿El voraz consciente es óptimo? **sí**. ¿La heurística es óptima? **sí**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| selección: tamaño k, nodos distintos y f(A) recalculada | 20 | 20 | CUMPLE |
| [aditivo] Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 30 | 30 | CUMPLE |
| [aditivo] se reparte min(B, Σ topes) | 30 | 30 | CUMPLE |
| [aditivo] U por definición (nodo por nodo) = Σ v_j(x_j) (separabilidad) | diferencia 0 | 0.00e+00 | CUMPLE |
| [aditivo] ganancias de v_j entregadas en orden no creciente | sí | sí | CUMPLE |
| [aditivo] voraz = óptimo por programación dinámica (mochila acotada, sin suponer concavidad) | 109.169794 | 109.169794 | CUMPLE |
| [aditivo] U(voraz con vecinos) >= U(reparto que ignora a los vecinos) | >= 109.1640 | 109.1698 | CUMPLE |
| [competencia] ignora la competencia: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 30 | 30 | CUMPLE |
| [competencia] voraz consciente: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 30 | 30 | CUMPLE |
| [competencia] heurística: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 30 | 30 | CUMPLE |
| [competencia] factores 1 − γ Σ p_ij x_j / B >= 0 | >= 0 | 0.8365 | CUMPLE |
| [competencia] U acumulada por el voraz consciente = U recalculada | 86.314882 | 86.314882 | CUMPLE |
| [competencia] heurística >= voraz consciente | >= 86.3149 | 86.3149 | CUMPLE |
| [competencia] heurística en óptimo local (ningún movimiento de bloque mejora) | sí | sí | CUMPLE |
| [competencia] óptimo exacto >= todos los métodos | >= 86.3149 | 86.3149 | CUMPLE |
