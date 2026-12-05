# Variante 2 — 3 rondas con fallas · caso entrada_G2_red_15_nodos (versión 1.4.0)

N = 15, k = 5 por ronda, T = 3, presupuesto de ruido B = 90 para las 3 rondas (presupuesto_ruido_por_ronda_B = 30 por ronda, B = 30 × T = 90 en total). Utilidad: w_i*ln(1+x). Fallas: aleatorias, q = 0.1, semilla 2026.

Políticas (lo que una ronda no gasta pasa a la siguiente):

- **uniforme:** cuotas [30, 30, 30]; cupo de la ronda = cuotas acumuladas − gastado.
- **concentrada:** cupo de la ronda = todo lo que queda de B.

| Nodo | P_i | u_i(0..P_i) | Cubre |
|---|---|---|---|
| N01 | 18 | w_i*ln(1+x) | C11, C17, C19 |
| N02 | 18 | w_i*ln(1+x) | C08, C14, C18 |
| N03 | 18 | w_i*ln(1+x) | C01, C02, C08, C10, C15, C16, C18 |
| N04 | 18 | w_i*ln(1+x) | C04, C10, C15 |
| N05 | 18 | w_i*ln(1+x) | C07, C11, C16 |
| N06 | 18 | w_i*ln(1+x) | C03, C09, C12, C13, C18, C19 |
| N07 | 18 | w_i*ln(1+x) | C03, C10, C17, C18, C19 |
| N08 | 18 | w_i*ln(1+x) | C01, C05, C06, C10, C12, C19 |
| N09 | 18 | w_i*ln(1+x) | C03, C04, C07, C13, C14, C16 |
| N10 | 18 | w_i*ln(1+x) | C07, C09, C13, C14, C16, C17, C20 |
| N11 | 18 | w_i*ln(1+x) | C01, C03, C08, C13, C16, C17, C19 |
| N12 | 18 | w_i*ln(1+x) | C04, C14, C17 |
| N13 | 18 | w_i*ln(1+x) | C04, C05, C08, C11, C15, C16 |
| N14 | 18 | w_i*ln(1+x) | C09, C10, C13, C18, C19, C20 |
| N15 | 18 | w_i*ln(1+x) | C05, C07, C10, C13, C14, C16, C18 |

Fallas: ronda 1: ninguna; ronda 2: N15; ronda 3: N08.

**Tiempos** (mediana de 5 repeticiones de la simulación completa, time.perf_counter, sin traza): uniforme 0.112 ms; concentrada 0.094 ms.

## Política uniforme

### Ronda 1 — cupo de la ronda b = 30

Fallan: ninguno. Disponibles (15, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N03 | 18 | 5 | 16.305 | 13 |
| N10 | 18 | 8 | 27.2456 | 10 |
| N08 | 18 | 6 | 20.6266 | 12 |
| N09 | 18 | 6 | 19.2645 | 12 |
| N01 | 18 | 5 | 15.23 | 13 |

Unidades en orden de ganancia: N10 (+8.59503), N08 (+7.34736), N09 (+6.86216), N03 (+6.30764), N01 (+5.89175), N10 (+5.02777), N08 (+4.29793), N09 (+4.0141), N03 (+3.68973), N10 (+3.56726), N01 (+3.44645), N08 (+3.04943), N09 (+2.84805), N10 (+2.76698), N03 (+2.61791), N01 (+2.4453), N08 (+2.36532), N10 (+2.26079), N09 (+2.20912), N03 (+2.03061), N08 (+1.93261), N10 (+1.91147), N01 (+1.89672), N09 (+1.80498), N03 (+1.65913), N10 (+1.65579), N08 (+1.634), N01 (+1.54973), N09 (+1.52609), N10 (+1.46051).

Gastado 30 de 30; pasan 0 a la siguiente ronda. Utilidad de la ronda = 98.6717; f(A_t) = 20.

### Ronda 2 — cupo de la ronda b = 30

Fallan: N15. Disponibles (14, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N03 | 13 | 5 | 16.305 | 8 |
| N10 | 10 | 8 | 27.2456 | 2 |
| N08 | 12 | 6 | 20.6266 | 6 |
| N09 | 12 | 6 | 19.2645 | 6 |
| N01 | 13 | 5 | 15.23 | 8 |

Unidades en orden de ganancia: N10 (+8.59503), N08 (+7.34736), N09 (+6.86216), N03 (+6.30764), N01 (+5.89175), N10 (+5.02777), N08 (+4.29793), N09 (+4.0141), N03 (+3.68973), N10 (+3.56726), N01 (+3.44645), N08 (+3.04943), N09 (+2.84805), N10 (+2.76698), N03 (+2.61791), N01 (+2.4453), N08 (+2.36532), N10 (+2.26079), N09 (+2.20912), N03 (+2.03061), N08 (+1.93261), N10 (+1.91147), N01 (+1.89672), N09 (+1.80498), N03 (+1.65913), N10 (+1.65579), N08 (+1.634), N01 (+1.54973), N09 (+1.52609), N10 (+1.46051).

Gastado 30 de 30; pasan 0 a la siguiente ronda. Utilidad de la ronda = 98.6717; f(A_t) = 20.

### Ronda 3 — cupo de la ronda b = 30

Fallan: N08. Disponibles (14, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N06 (+3, f=16) → N13 (+3, f=19) → N01 (+0, f=19).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N03 | 8 | 7 | 18.9229 | 1 |
| N10 | 2 | 2 | 13.6228 | 0 |
| N06 | 18 | 9 | 25.5587 | 9 |
| N13 | 18 | 6 | 16.1511 | 12 |
| N01 | 8 | 6 | 16.5402 | 2 |

Unidades en orden de ganancia: N10 (+8.59503), N06 (+7.69393), N03 (+6.30764), N01 (+5.89175), N13 (+5.75312), N10 (+5.02777), N06 (+4.50066), N03 (+3.68973), N01 (+3.44645), N13 (+3.36536), N06 (+3.19327), N03 (+2.61791), N06 (+2.47689), N01 (+2.4453), N13 (+2.38776), N03 (+2.03061), N06 (+2.02377), N01 (+1.89672), N13 (+1.85209), N06 (+1.71107), N03 (+1.65913), N01 (+1.54973), N13 (+1.51327), N06 (+1.4822), N03 (+1.40277), N01 (+1.31028), N06 (+1.30739), N13 (+1.27945), N03 (+1.21514), N06 (+1.1695).

Gastado 30 de 30; pasan 0 a la siguiente ronda. Utilidad de la ronda = 90.7957; f(A_t) = 19.

**Total uniforme:** utilidad 288.139, presupuesto gastado 90 de 90.

## Política concentrada

### Ronda 1 — cupo de la ronda b = 90

Fallan: ninguno. Disponibles (15, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+7, f=7) → N10 (+6, f=13) → N08 (+4, f=17) → N09 (+2, f=19) → N01 (+1, f=20).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N03 | 18 | 18 | 26.7944 | 0 |
| N10 | 18 | 18 | 36.511 | 0 |
| N08 | 18 | 18 | 31.2111 | 0 |
| N09 | 18 | 18 | 29.1499 | 0 |
| N01 | 18 | 18 | 25.0277 | 0 |

Unidades en orden de ganancia: N10 (+8.59503), N08 (+7.34736), N09 (+6.86216), N03 (+6.30764), N01 (+5.89175), N10 (+5.02777), N08 (+4.29793), N09 (+4.0141), N03 (+3.68973), N10 (+3.56726), N01 (+3.44645), N08 (+3.04943), N09 (+2.84805), N10 (+2.76698), N03 (+2.61791), N01 (+2.4453), N08 (+2.36532), N10 (+2.26079), N09 (+2.20912), N03 (+2.03061), N08 (+1.93261), N10 (+1.91147), N01 (+1.89672), N09 (+1.80498), N03 (+1.65913), N10 (+1.65579), N08 (+1.634), N01 (+1.54973), N09 (+1.52609), N10 (+1.46051), N08 (+1.41543), N03 (+1.40277), N09 (+1.32196), N01 (+1.31028), N10 (+1.30647), N08 (+1.2485), N03 (+1.21514), N10 (+1.18185), N09 (+1.16605), N01 (+1.13502), N08 (+1.11682), N10 (+1.07894), N03 (+1.07183), N09 (+1.04307), N08 (+1.01029), N01 (+1.00116), N10 (+0.99253), N03 (+0.958781), N09 (+0.943571), N08 (+0.922321), N10 (+0.918939), N01 (+0.895564), N03 (+0.867323), N09 (+0.861413), N10 (+0.855512), N08 (+0.848453), N01 (+0.810137), N10 (+0.800278), N09 (+0.792423), N03 (+0.791804), N08 (+0.785545), N10 (+0.751745), N01 (+0.739597), N09 (+0.733669), N08 (+0.731324), N03 (+0.728389), N10 (+0.708764), N08 (+0.684108), N09 (+0.683029), N01 (+0.680363), N03 (+0.674383), N10 (+0.670434), N08 (+0.642621), N09 (+0.638931), N01 (+0.629918), N03 (+0.627835), N08 (+0.605879), N09 (+0.600184), N03 (+0.587301), N01 (+0.586439), N08 (+0.573113), N09 (+0.565868), N03 (+0.551684), N01 (+0.548577), N09 (+0.535265), N03 (+0.520142), N01 (+0.515309), N03 (+0.492012), N01 (+0.485847), N01 (+0.459571).

Gastado 90 de 90; pasan 0 a la siguiente ronda. Utilidad de la ronda = 148.694; f(A_t) = 20.

### Ronda 2 — cupo de la ronda b = 0

Fallan: N15. Disponibles (9, no fallan y les queda presupuesto): N02, N04, N05, N06, N07, N11, N12, N13, N14.

Selección voraz (orden, ganancia Δ y f acumulada): N11 (+7, f=7) → N13 (+4, f=11) → N14 (+4, f=15) → N02 (+1, f=16) → N05 (+1, f=17).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N11 | 18 | 0 | 0 | 18 |
| N13 | 18 | 0 | 0 | 18 |
| N14 | 18 | 0 | 0 | 18 |
| N02 | 18 | 0 | 0 | 18 |
| N05 | 18 | 0 | 0 | 18 |

Unidades en orden de ganancia: ninguna.

Gastado 0 de 0; pasan 0 a la siguiente ronda. Utilidad de la ronda = 0; f(A_t) = 17.

### Ronda 3 — cupo de la ronda b = 0

Fallan: N08. Disponibles (10, no fallan y les queda presupuesto): N02, N04, N05, N06, N07, N11, N12, N13, N14, N15.

Selección voraz (orden, ganancia Δ y f acumulada): N11 (+7, f=7) → N15 (+5, f=12) → N13 (+3, f=15) → N06 (+2, f=17) → N14 (+1, f=18).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N11 | 18 | 0 | 0 | 18 |
| N15 | 18 | 0 | 0 | 18 |
| N13 | 18 | 0 | 0 | 18 |
| N06 | 18 | 0 | 0 | 18 |
| N14 | 18 | 0 | 0 | 18 |

Unidades en orden de ganancia: ninguna.

Gastado 0 de 0; pasan 0 a la siguiente ronda. Utilidad de la ronda = 0; f(A_t) = 18.

**Total concentrada:** utilidad 148.694, presupuesto gastado 90 de 90.

## Comparación

| Política | Ronda 1 | Ronda 2 | Ronda 3 | Utilidad total | Gastado |
|---|---|---|---|---|---|
| uniforme | 98.6717 | 98.6717 | 90.7957 | 288.139 | 90 |
| concentrada | 148.694 | 0 | 0 | 148.694 | 90 |

Con estas fallas gana: **uniforme**.

## Comparación en 200 simulaciones de fallas aleatorias (q = 0.1, semillas 2026..2225)

| Política | Utilidad total media | Desviación | Cobertura media | Fracción gastada media |
|---|---|---|---|---|
| uniforme | 291.245 | 3.005 | 59.01 | 100.0 % |
| concentrada | 148.313 | 2.583 | 54.53 | 100.0 % |

Comparación pareada (mismas fallas): uniforme mejor en 200, concentrada mejor en 0, empates 0; diferencia media (uniforme − concentrada) = 142.932.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [uniforme] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [uniforme] tamaño de A_t = min(k, disponibles) en cada ronda | <= 5 | 5 | CUMPLE |
| [uniforme] cupo b_t de la política uniforme recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [uniforme] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [uniforme] x_i entero | sí | sí | CUMPLE |
| [uniforme] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [uniforme] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [uniforme] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [uniforme] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [uniforme] gasto total de las T rondas <= B | <= 90 | 90 | CUMPLE |
| [concentrada] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [concentrada] tamaño de A_t = min(k, disponibles) en cada ronda | <= 5 | 5 | CUMPLE |
| [concentrada] cupo b_t de la política concentrada recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [concentrada] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [concentrada] x_i entero | sí | sí | CUMPLE |
| [concentrada] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [concentrada] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [concentrada] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [concentrada] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [concentrada] gasto total de las T rondas <= B | <= 90 | 90 | CUMPLE |
