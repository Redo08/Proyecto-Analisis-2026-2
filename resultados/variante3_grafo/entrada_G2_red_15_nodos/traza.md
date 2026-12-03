# Variante 3 — nodos relacionados · caso entrada_G2_red_15_nodos (versión 1.3.0)

k = 5, B = 30. Pesos p_ij = peso_influencia del grafo recibido. Parámetros de modelado del equipo: γ aditivo = 0.5, h(x) = ln(1+x), γ competencia = 0.3.

**Tiempos** (mediana de 5 repeticiones, time.perf_counter, sin traza): aditivo 0.027 ms; voraz consciente 0.087 ms; heurística 0.219 ms; óptimo exacto de competencia por enumeración (1 ejecución) 1651.0 ms.

## 1. Selección (Parte 2, sin cambios)

N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

Pesos entre los elegidos:

| p_ij | N03 | N10 | N08 | N09 | N01 |
|---|---|---|---|---|---|
| N03 | — | 0.45 | 0.40 | 0.75 | 0.60 |
| N10 | 0.45 | — | 0.45 | 0.45 | 0.45 |
| N08 | 0.40 | 0.45 | — | 0.75 | 0.40 |
| N09 | 0.75 | 0.45 | 0.75 | — | 0.75 |
| N01 | 0.60 | 0.45 | 0.40 | 0.75 | — |

## 2. Caso aditivo: U_i = u_i(x_i) + γ Σ p_ij h(x_j)

Agrupando por j, U = Σ_j v_j(x_j) con v_j(x) = u_j(x) + γ π_j h(x), π_j = Σ_{i≠j} p_ij:

| Nodo | w_j | π_j | x_j (voraz sobre v_j) | x_j si se ignoran los vecinos |
|---|---|---|---|---|
| N03 | 9.1 | 2.20 | 6 | 5 |
| N10 | 12.4 | 1.80 | 7 | 8 |
| N08 | 10.6 | 2.00 | 6 | 6 |
| N09 | 9.9 | 2.70 | 6 | 6 |
| N01 | 8.5 | 2.20 | 5 | 5 |

Orden de las unidades (ganancia de v_j): N10 (9.219), N08 (8.041), N09 (7.798), N03 (7.070), N01 (6.654), N10 (5.393), N08 (4.703), N09 (4.561), N03 (4.136), N01 (3.892), N10 (3.826), N08 (3.337), N09 (3.236), N10 (2.968), N03 (2.934), N01 (2.762), N08 (2.588), N09 (2.510), N10 (2.425), N03 (2.276), N01 (2.142), N08 (2.115), N09 (2.051), N10 (2.050), N03 (1.860), N08 (1.788), N10 (1.776), N01 (1.750), N09 (1.734), N03 (1.572).

U con el voraz sobre v_j = **109.1698**; U si se reparte ignorando a los vecinos = 109.1640. Óptimo por enumeración de los 46376 repartos con Σx = B: 109.1698 (coincide).

## 3. Caso de competencia: U_i = u_i(x_i)(1 − γ Σ p_ij x_j / B)

### 3.1 Voraz consciente (cada unidad al nodo que más aumenta U)

| Unidad | Δ N03 | Δ N10 | Δ N08 | Δ N09 | Δ N01 | Elegido | x del nodo | U acumulada |
|---|---|---|---|---|---|---|---|---|
| 1 | 6.308 | 8.595 | 7.347 | 6.862 | 5.892 | N10 | 1 | 8.5950 |
| 2 | 6.241 | 5.028 | 7.276 | 6.793 | 5.827 | N08 | 1 | 15.8706 |
| 3 | 6.186 | 4.972 | 4.240 | 6.686 | 5.774 | N09 | 1 | 22.5567 |
| 4 | 6.087 | 4.919 | 4.156 | 3.872 | 5.678 | N03 | 1 | 28.6439 |
| 5 | 3.511 | 4.868 | 4.114 | 3.795 | 5.605 | N01 | 1 | 34.2486 |
| 6 | 3.454 | 4.818 | 4.073 | 3.720 | 3.213 | N10 | 2 | 39.0670 |
| 7 | 3.414 | 3.384 | 4.031 | 3.680 | 3.175 | N08 | 2 | 43.0981 |
| 8 | 3.382 | 3.349 | 2.813 | 3.617 | 3.144 | N09 | 2 | 46.7155 |
| 9 | 3.325 | 3.315 | 2.760 | 2.497 | 3.088 | N03 | 2 | 50.0402 |
| 10 | 2.294 | 3.282 | 2.733 | 2.448 | 3.045 | N10 | 3 | 53.3223 |
| 11 | 2.266 | 2.507 | 2.703 | 2.419 | 3.014 | N01 | 2 | 56.3361 |
| 12 | 2.229 | 2.479 | 2.677 | 2.372 | 2.061 | N08 | 3 | 59.0135 |
| 13 | 2.207 | 2.453 | 2.024 | 2.327 | 2.039 | N10 | 4 | 61.4664 |
| 14 | 2.182 | 1.967 | 2.001 | 2.302 | 2.016 | N09 | 3 | 63.7686 |
| 15 | 2.142 | 1.944 | 1.962 | 1.708 | 1.976 | N03 | 3 | 65.9101 |
| 16 | 1.592 | 1.922 | 1.942 | 1.672 | 1.946 | N01 | 3 | 67.8558 |
| 17 | 1.565 | 1.901 | 1.922 | 1.637 | 1.436 | N08 | 4 | 69.7782 |
| 18 | 1.548 | 1.880 | 1.518 | 1.603 | 1.419 | N10 | 5 | 71.6584 |
| 19 | 1.528 | 1.551 | 1.499 | 1.583 | 1.400 | N09 | 4 | 73.2413 |
| 20 | 1.497 | 1.533 | 1.468 | 1.218 | 1.369 | N10 | 6 | 74.7740 |
| 21 | 1.479 | 1.293 | 1.450 | 1.201 | 1.352 | N03 | 4 | 76.2528 |
| 22 | 1.141 | 1.277 | 1.435 | 1.173 | 1.329 | N08 | 5 | 77.6874 |
| 23 | 1.127 | 1.260 | 1.161 | 1.145 | 1.313 | N01 | 4 | 79.0006 |
| 24 | 1.105 | 1.244 | 1.147 | 1.117 | 1.001 | N10 | 7 | 80.2451 |
| 25 | 1.091 | 1.064 | 1.132 | 1.101 | 0.987 | N08 | 6 | 81.3775 |
| 26 | 1.077 | 1.050 | 0.934 | 1.075 | 0.974 | N03 | 5 | 82.4548 |
| 27 | 0.849 | 1.036 | 0.922 | 1.049 | 0.955 | N09 | 5 | 83.5042 |
| 28 | 0.825 | 1.021 | 0.898 | 0.811 | 0.930 | N10 | 8 | 84.5257 |
| 29 | 0.812 | 0.881 | 0.885 | 0.797 | 0.916 | N01 | 5 | 85.4419 |
| 30 | 0.794 | 0.868 | 0.873 | 0.774 | 0.707 | N08 | 7 | 86.3149 |

### 3.2 Búsqueda local (movimientos de una unidad mientras mejoren U)

Ningún movimiento mejora el reparto del voraz consciente: ya es un óptimo local.

### 3.3 Comparación

| Método | Reparto | U |
|---|---|---|
| Voraz de la Parte 1 (ignora la competencia) | {'N03': 5, 'N10': 8, 'N08': 6, 'N09': 6, 'N01': 5} | 86.2161 |
| Voraz consciente | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |
| Heurística (consciente + búsqueda local) | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |
| Óptimo por enumeración (324632 repartos) | {'N03': 5, 'N10': 8, 'N08': 7, 'N09': 5, 'N01': 5} | 86.3149 |

## 4. Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| selección: tamaño k, nodos distintos y f(A) recalculada | 20 | 20 | CUMPLE |
| [aditivo] Σ x = B y x_i entero >= 0 | 30 | 30 | CUMPLE |
| [aditivo] U por definición = Σ v_j(x_j) (separabilidad) | diferencia 0 | 0.00e+00 | CUMPLE |
| [aditivo] ganancias de v_j no crecientes (concavidad) | sí | sí | CUMPLE |
| [aditivo] voraz = óptimo por enumeración | 109.169794 | 109.169794 | CUMPLE |
| [aditivo] U(voraz con vecinos) >= U(reparto que ignora a los vecinos) | >= 109.1640 | 109.1698 | CUMPLE |
| [competencia] ignora la competencia: Σ x <= B y x_i entero >= 0 | <= 30 | 30 | CUMPLE |
| [competencia] voraz consciente: Σ x <= B y x_i entero >= 0 | <= 30 | 30 | CUMPLE |
| [competencia] heurística: Σ x <= B y x_i entero >= 0 | <= 30 | 30 | CUMPLE |
| [competencia] factores 1 - γ Σ p_ij x_j / B >= 0 | >= 0 | 0.8365 | CUMPLE |
| [competencia] U acumulada del voraz consciente = U recalculada | 86.314882 | 86.314882 | CUMPLE |
| [competencia] heurística >= voraz consciente | >= 86.3149 | 86.3149 | CUMPLE |
| [competencia] heurística en óptimo local (ningún movimiento de 1 unidad mejora) | sí | sí | CUMPLE |
| [competencia] óptimo exacto >= todos los métodos | >= 86.3149 | 86.3149 | CUMPLE |
