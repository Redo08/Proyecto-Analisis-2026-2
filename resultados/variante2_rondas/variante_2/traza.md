# Variante 2 — 3 rondas con fallas · caso variante_2 (versión 1.6.0)

N = 10, k = 4 por ronda, T = 3, presupuesto de ruido B = 15 para las 3 rondas (presupuesto_ruido_B: total para las T rondas). Utilidad: tabla 'utilidad' de cada nodo (posición x = u(x)). Fallas: fijadas en la entrada.

Políticas (lo que una ronda no gasta pasa a la siguiente):

- **uniforme:** cuotas [5, 5, 5]; cupo de la ronda = cuotas acumuladas − gastado.
- **concentrada:** cupo de la ronda = todo lo que queda de B.

| Nodo | P_i | u_i(0..P_i) | Cubre |
|---|---|---|---|
| N01 | 1 | 0 / 9 | e1, e2, e3, e4, e5, e6, e7, e8, e9 |
| N02 | 1 | 0 / 8 | e10, e11, e12, e13, e14, e15, e16, e17 |
| N03 | 1 | 0 / 7 | e18, e19, e20, e21, e22, e23, e24 |
| N04 | 1 | 0 / 6 | e25, e26, e27, e28, e29, e30 |
| N05 | 3 | 0 / 27 / 49 / 64 | e31, e32, e33, e34, e35 |
| N06 | 3 | 0 / 26 / 45 / 59 | e36, e37, e38, e39 |
| N07 | 3 | 0 / 25 / 43 / 56 | e40, e41, e42 |
| N08 | 3 | 0 / 24 / 41 / 53 | e43, e44 |
| N09 | 3 | 0 / 4 / 7 / 9 | e45 |
| N10 | 3 | 0 / 50 / 90 / 118 | e46, e47, e48, e49, e50, e51 |

Fallas: ronda 1: N09, N10; ronda 2: N01, N02, N03, N04, N10; ronda 3: N01, N02, N03, N04.

**Tiempos** (mediana de 5 repeticiones de la simulación completa, time.perf_counter, sin traza): uniforme 0.075 ms; concentrada 0.065 ms.

Precondiciones del voraz (tablas): utilidad u_i: creciente (ganancias >= 0): sí; utilidad u_i: cóncava (ganancias no crecientes): sí.

## Política uniforme

### Ronda 1 — cupo de la ronda b = 5

Fallan: N09, N10. Disponibles (8, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+9, f=9) → N02 (+8, f=17) → N03 (+7, f=24) → N04 (+6, f=30).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N01 | 1 | 1 | 9 | 0 |
| N02 | 1 | 1 | 8 | 0 |
| N03 | 1 | 1 | 7 | 0 |
| N04 | 1 | 1 | 6 | 0 |

Unidades en orden de ganancia: N01 (+9), N02 (+8), N03 (+7), N04 (+6).

Gastado 4 de 5; pasan 1 a la siguiente ronda. Utilidad de la ronda = 30; f(A_t) = 30.

### Ronda 2 — cupo de la ronda b = 6

Fallan: N01, N02, N03, N04, N10. Disponibles (5, no fallan y les queda presupuesto): N05, N06, N07, N08, N09.

Selección voraz (orden, ganancia Δ y f acumulada): N05 (+5, f=5) → N06 (+4, f=9) → N07 (+3, f=12) → N08 (+2, f=14).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N05 | 3 | 2 | 49 | 1 |
| N06 | 3 | 2 | 45 | 1 |
| N07 | 3 | 1 | 25 | 2 |
| N08 | 3 | 1 | 24 | 2 |

Unidades en orden de ganancia: N05 (+27), N06 (+26), N07 (+25), N08 (+24), N05 (+22), N06 (+19).

Gastado 6 de 6; pasan 0 a la siguiente ronda. Utilidad de la ronda = 143; f(A_t) = 14.

### Ronda 3 — cupo de la ronda b = 5

Fallan: N01, N02, N03, N04. Disponibles (6, no fallan y les queda presupuesto): N05, N06, N07, N08, N09, N10.

Selección voraz (orden, ganancia Δ y f acumulada): N10 (+6, f=6) → N05 (+5, f=11) → N06 (+4, f=15) → N07 (+3, f=18).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N10 | 3 | 3 | 118 | 0 |
| N05 | 1 | 1 | 27 | 0 |
| N06 | 1 | 1 | 26 | 0 |
| N07 | 2 | 0 | 0 | 2 |

Unidades en orden de ganancia: N10 (+50), N10 (+40), N10 (+28), N05 (+27), N06 (+26).

Gastado 5 de 5; pasan 0 a la siguiente ronda. Utilidad de la ronda = 171; f(A_t) = 18.

**Total uniforme:** utilidad 344, presupuesto gastado 15 de 15.

## Política concentrada

### Ronda 1 — cupo de la ronda b = 15

Fallan: N09, N10. Disponibles (8, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+9, f=9) → N02 (+8, f=17) → N03 (+7, f=24) → N04 (+6, f=30).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N01 | 1 | 1 | 9 | 0 |
| N02 | 1 | 1 | 8 | 0 |
| N03 | 1 | 1 | 7 | 0 |
| N04 | 1 | 1 | 6 | 0 |

Unidades en orden de ganancia: N01 (+9), N02 (+8), N03 (+7), N04 (+6).

Gastado 4 de 15; pasan 11 a la siguiente ronda. Utilidad de la ronda = 30; f(A_t) = 30.

### Ronda 2 — cupo de la ronda b = 11

Fallan: N01, N02, N03, N04, N10. Disponibles (5, no fallan y les queda presupuesto): N05, N06, N07, N08, N09.

Selección voraz (orden, ganancia Δ y f acumulada): N05 (+5, f=5) → N06 (+4, f=9) → N07 (+3, f=12) → N08 (+2, f=14).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N05 | 3 | 3 | 64 | 0 |
| N06 | 3 | 3 | 59 | 0 |
| N07 | 3 | 3 | 56 | 0 |
| N08 | 3 | 2 | 41 | 1 |

Unidades en orden de ganancia: N05 (+27), N06 (+26), N07 (+25), N08 (+24), N05 (+22), N06 (+19), N07 (+18), N08 (+17), N05 (+15), N06 (+14), N07 (+13).

Gastado 11 de 11; pasan 0 a la siguiente ronda. Utilidad de la ronda = 220; f(A_t) = 14.

### Ronda 3 — cupo de la ronda b = 0

Fallan: N01, N02, N03, N04. Disponibles (3, no fallan y les queda presupuesto): N08, N09, N10.

Selección voraz (orden, ganancia Δ y f acumulada): N10 (+6, f=6) → N08 (+2, f=8) → N09 (+1, f=9).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N10 | 3 | 0 | 0 | 3 |
| N08 | 1 | 0 | 0 | 1 |
| N09 | 3 | 0 | 0 | 3 |

Unidades en orden de ganancia: ninguna.

Gastado 0 de 0; pasan 0 a la siguiente ronda. Utilidad de la ronda = 0; f(A_t) = 9.

**Total concentrada:** utilidad 250, presupuesto gastado 15 de 15.

## Comparación

| Política | Ronda 1 | Ronda 2 | Ronda 3 | Utilidad total | Gastado |
|---|---|---|---|---|---|
| uniforme | 30 | 143 | 171 | 344 | 15 |
| concentrada | 30 | 220 | 0 | 250 | 15 |

Con estas fallas gana: **uniforme**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [uniforme] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [uniforme] tamaño de A_t = min(k, disponibles) en cada ronda | <= 4 | 4 | CUMPLE |
| [uniforme] cupo b_t de la política uniforme recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [uniforme] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [uniforme] x_i entero | sí | sí | CUMPLE |
| [uniforme] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [uniforme] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [uniforme] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [uniforme] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [uniforme] gasto total de las T rondas <= B | <= 15 | 15 | CUMPLE |
| [concentrada] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [concentrada] tamaño de A_t = min(k, disponibles) en cada ronda | <= 4 | 4 | CUMPLE |
| [concentrada] cupo b_t de la política concentrada recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [concentrada] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [concentrada] x_i entero | sí | sí | CUMPLE |
| [concentrada] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [concentrada] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [concentrada] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [concentrada] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [concentrada] gasto total de las T rondas <= B | <= 15 | 15 | CUMPLE |
