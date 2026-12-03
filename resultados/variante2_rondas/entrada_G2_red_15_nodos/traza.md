# Variante 2 — 3 rondas con fallas · caso entrada_G2_red_15_nodos (versión 1.3.0)

N = 15, k = 5, B = 30 por ronda, T = 3 rondas, presupuesto total por nodo P_i = [18], probabilidad de falla q = 0.1 (semilla 2026).

Fallas de la simulación trazada (las mismas para las dos políticas): ronda 1: ninguna; ronda 2: N15; ronda 3: N08.

**Tiempos** (mediana de 5 repeticiones de la simulación completa, time.perf_counter, sin traza): uniforme 0.143 ms; concentrada 0.137 ms.

## Política uniforme

Tope por ronda: ⌈R_i / rondas que faltan⌉ (reparte lo que queda por igual).

### Ronda 1

Disponibles (15): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 6 | 6 | 6 | 12 |
| N10 | 6 | 6 | 6 | 12 |
| N08 | 6 | 6 | 6 | 12 |
| N09 | 6 | 6 | 6 | 12 |
| N01 | 6 | 6 | 6 | 12 |

Orden de las 30 unidades: N10, N08, N09, N03, N01, N10, N08, N09, N03, N10, N01, N08, N09, N10, N03, N01, N08, N10, N09, N03, N08, N10, N01, N09, N03, N08, N01, N09, N03, N01.

Utilidad de la ronda = 98.2685; f(A_t) = 20.

### Ronda 2

Disponibles (14): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 6 | 6 | 12 | 6 |
| N10 | 6 | 6 | 12 | 6 |
| N08 | 6 | 6 | 12 | 6 |
| N09 | 6 | 6 | 12 | 6 |
| N01 | 6 | 6 | 12 | 6 |

Orden de las 30 unidades: N10, N08, N09, N03, N01, N10, N08, N09, N03, N10, N01, N08, N09, N10, N03, N01, N08, N10, N09, N03, N08, N10, N01, N09, N03, N08, N01, N09, N03, N01.

Utilidad de la ronda = 98.2685; f(A_t) = 20.

### Ronda 3

Disponibles (14): N01, N02, N03, N04, N05, N06, N07, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N06 (+3, f=16) → N13 (+3, f=19) → N01 (+0, f=19).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 6 | 6 | 18 | 0 |
| N10 | 6 | 6 | 18 | 0 |
| N06 | 18 | 7 | 7 | 11 |
| N13 | 18 | 5 | 5 | 13 |
| N01 | 6 | 6 | 18 | 0 |

Orden de las 30 unidades: N10, N06, N03, N01, N13, N10, N06, N03, N10, N01, N13, N06, N10, N03, N06, N01, N13, N10, N03, N06, N10, N01, N13, N06, N03, N01, N13, N06, N03, N01.

Utilidad de la ronda = 96.3307; f(A_t) = 19.

**Total uniforme:** utilidad 292.8676, cobertura acumulada 59, presupuesto gastado 33.3 %.

## Política concentrada

Tope por ronda: R_i (puede gastar todo lo que le queda).

### Ronda 1

Disponibles (15): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 18 | 5 | 5 | 13 |
| N10 | 18 | 8 | 8 | 10 |
| N08 | 18 | 6 | 6 | 12 |
| N09 | 18 | 6 | 6 | 12 |
| N01 | 18 | 5 | 5 | 13 |

Orden de las 30 unidades: N10, N08, N09, N03, N01, N10, N08, N09, N03, N10, N01, N08, N09, N10, N03, N01, N08, N10, N09, N03, N08, N10, N01, N09, N03, N10, N08, N01, N09, N10.

Utilidad de la ronda = 98.6717; f(A_t) = 20.

### Ronda 2

Disponibles (14): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 13 | 5 | 10 | 8 |
| N10 | 10 | 8 | 16 | 2 |
| N08 | 12 | 6 | 12 | 6 |
| N09 | 12 | 6 | 12 | 6 |
| N01 | 13 | 5 | 10 | 8 |

Orden de las 30 unidades: N10, N08, N09, N03, N01, N10, N08, N09, N03, N10, N01, N08, N09, N10, N03, N01, N08, N10, N09, N03, N08, N10, N01, N09, N03, N10, N08, N01, N09, N10.

Utilidad de la ronda = 98.6717; f(A_t) = 20.

### Ronda 3

Disponibles (14): N01, N02, N03, N04, N05, N06, N07, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N06 (+3, f=16) → N13 (+3, f=19) → N01 (+0, f=19).

| Nodo | Tope en la ronda | x asignado | Gastado acumulado | Restante R_i |
|---|---|---|---|---|
| N03 | 8 | 7 | 17 | 1 |
| N10 | 2 | 2 | 18 | 0 |
| N06 | 18 | 9 | 9 | 9 |
| N13 | 18 | 6 | 6 | 12 |
| N01 | 8 | 6 | 16 | 2 |

Orden de las 30 unidades: N10, N06, N03, N01, N13, N10, N06, N03, N01, N13, N06, N03, N06, N01, N13, N03, N06, N01, N13, N06, N03, N01, N13, N06, N03, N01, N06, N13, N03, N06.

Utilidad de la ronda = 90.7957; f(A_t) = 19.

**Total concentrada:** utilidad 288.1391, cobertura acumulada 59, presupuesto gastado 33.3 %.

## Comparación de políticas en 200 simulaciones (q = 0.1, semillas 2026..2225)

| Política | Utilidad total media | Desviación | Cobertura media | Fracción gastada media |
|---|---|---|---|---|
| uniforme | 294.142 | 2.946 | 59.01 | 33.3 % |
| concentrada | 291.245 | 3.005 | 59.01 | 33.3 % |

Comparación pareada (mismas fallas): uniforme mejor en 154, concentrada mejor en 46, empates 0; diferencia media (uniforme − concentrada) = 2.897.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [uniforme] elegidos ⊆ disponibles (no fallaron y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [uniforme] tamaño de A_t <= k en cada ronda | <= 5 | 5 | CUMPLE |
| [uniforme] Σ x <= B en cada ronda | <= 30 | 30 | CUMPLE |
| [uniforme] 0 <= x_i <= tope_i (política uniforme) en cada ronda | sí | sí | CUMPLE |
| [uniforme] x_i entero | sí | sí | CUMPLE |
| [uniforme] se agota B o todos los elegidos llegan a su tope | sí | sí | CUMPLE |
| [uniforme] ninguna transferencia de 1 unidad mejora una ronda (optimalidad con topes) | sí | sí | CUMPLE |
| [uniforme] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [uniforme] gasto total de cada nodo <= presupuesto_total_nodo | <= 18 | 18 | CUMPLE |
| [concentrada] elegidos ⊆ disponibles (no fallaron y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [concentrada] tamaño de A_t <= k en cada ronda | <= 5 | 5 | CUMPLE |
| [concentrada] Σ x <= B en cada ronda | <= 30 | 30 | CUMPLE |
| [concentrada] 0 <= x_i <= tope_i (política concentrada) en cada ronda | sí | sí | CUMPLE |
| [concentrada] x_i entero | sí | sí | CUMPLE |
| [concentrada] se agota B o todos los elegidos llegan a su tope | sí | sí | CUMPLE |
| [concentrada] ninguna transferencia de 1 unidad mejora una ronda (optimalidad con topes) | sí | sí | CUMPLE |
| [concentrada] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [concentrada] gasto total de cada nodo <= presupuesto_total_nodo | <= 18 | 18 | CUMPLE |
