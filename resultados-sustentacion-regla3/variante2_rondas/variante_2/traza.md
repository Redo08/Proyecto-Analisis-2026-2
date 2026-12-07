# Variante 2 — 6 rondas con fallas · caso variante_2 (versión 1.7.0)

N = 50, k = 12 por ronda, T = 6, presupuesto de ruido B = 127 para las 6 rondas (presupuesto_ruido_B: total para las T rondas). Utilidad: tabla 'utilidad' de cada nodo (posición x = u(x)). Fallas: fijadas en la entrada.

Políticas (lo que una ronda no gasta pasa a la siguiente: cupo de la ronda = cuotas acumuladas − gastado):

- **uniforme:** cuota ⌊B/T⌋ por ronda = [21, 21, 21, 21, 21, 21].
- **concentrada al inicio:** cuota ⌊B(T−t+1)/(T(T+1)/2)⌋, proporcional a T−t+1 = [36, 30, 24, 18, 12, 6].

| Nodo | P_i | u_i(0..P_i) | Cubre |
|---|---|---|---|
| N01 | 1 | 0 / 17 | e1, e2, e3, e4, e5, e6, e7, e8, e9, e10, e201, e202 |
| N02 | 1 | 0 / 19 | e11, e12, e13, e14, e15, e16, e17, e18, e19, e20, e201, e202 |
| N03 | 1 | 0 / 22 | e21, e22, e23, e24, e25, e26, e27, e28, e29, e30, e201, e202 |
| N04 | 1 | 0 / 4 | e31, e32, e33, e34, e35, e36, e37, e38, e39, e40, e201, e202 |
| N05 | 1 | 0 / 31 | e41, e42, e43, e44, e45, e46, e47, e48, e49, e50, e201, e202 |
| N06 | 1 | 0 / 19 | e51, e52, e53, e54, e55, e56, e57, e58, e59, e60, e201, e202 |
| N07 | 1 | 0 / 5 | e61, e62, e63, e64, e65, e66, e67, e68, e69, e70, e201, e202 |
| N08 | 1 | 0 / 32 | e71, e72, e73, e74, e75, e76, e77, e78, e79, e80, e201, e202 |
| N09 | 1 | 0 / 9 | e81, e82, e83, e84, e85, e86, e87, e88, e89, e90, e201, e202 |
| N10 | 1 | 0 / 30 | e91, e92, e93, e94, e95, e96, e97, e98, e99, e100, e201, e202 |
| N11 | 1 | 0 / 21 | e101, e102, e103, e104, e105, e106, e107, e108, e109, e110, e201, e202 |
| N12 | 1 | 0 / 7 | e111, e112, e113, e114, e115, e116, e117, e118, e119, e120, e201, e202 |
| N13 | 7 | 0 / 35 / 66 / 84 / 96 / 104 / 111 / 114 | e121, e123, e124, e127, e128, e131, e195, e198 |
| N14 | 5 | 0 / 33 / 57 / 77 / 95 / 103 | e133, e138, e140, e142, e143, e197, e198 |
| N15 | 3 | 0 / 28 / 52 / 63 | e145, e149, e154, e155, e156, e202, e208 |
| N16 | 9 | 0 / 35 / 67 / 95 / 122 / 147 / 158 / 166 / 173 / 177 | e157, e159, e162, e164, e165, e168, e193, e204 |
| N17 | 4 | 0 / 20 / 31 / 37 / 39 | e169, e171, e172, e176, e178, e179, e180, e193, e200 |
| N18 | 4 | 0 / 26 / 40 / 53 / 59 | e182, e185, e187, e189, e191, e192, e193, e207 |
| N19 | 8 | 0 / 25 / 49 / 71 / 89 / 99 / 107 / 114 / 120 | e122, e124, e125, e127, e132, e193, e194 |
| N20 | 8 | 0 / 29 / 55 / 80 / 97 / 110 / 121 / 130 / 135 | e137, e141, e142, e144, e195, e198 |
| N21 | 4 | 0 / 31 / 38 / 42 / 44 | e145, e146, e147, e156, e195, e203 |
| N22 | 4 | 0 / 31 / 60 / 79 / 85 | e157, e161, e164, e166, e167, e195, e201 |
| N23 | 4 | 0 / 35 / 63 / 68 / 71 | e169, e171, e175, e180, e195, e199 |
| N24 | 6 | 0 / 33 / 60 / 77 / 92 / 103 / 113 | e183, e184, e186, e189, e191, e201, e204 |
| N25 | 8 | 0 / 32 / 57 / 81 / 97 / 107 / 115 / 119 / 121 | e126, e127, e129, e130, e131, e132, e200, e201 |
| N26 | 6 | 0 / 35 / 69 / 93 / 112 / 125 / 131 | e134, e136, e138, e140, e143, e144, e198, e208 |
| N27 | 3 | 0 / 24 / 43 / 55 | e146, e150, e151, e152, e156, e204, e206 |
| N28 | 4 | 0 / 31 / 49 / 60 / 70 | e157, e158, e163, e165, e166, e168, e197, e200 |
| N29 | 9 | 0 / 31 / 61 / 89 / 111 / 131 / 150 / 168 / 183 / 186 | e174, e175, e178, e179, e180, e198, e199 |
| N30 | 10 | 0 / 33 / 63 / 92 / 112 / 130 / 146 / 158 / 169 / 178 / 185 | e183, e184, e187, e188, e189, e196, e201 |
| N31 | 3 | 0 / 34 / 63 / 81 | e122, e123, e128, e131, e195, e196 |
| N32 | 4 | 0 / 32 / 59 / 70 / 76 | e133, e134, e135, e139, e140, e141, e143, e200, e208 |
| N33 | 7 | 0 / 23 / 41 / 55 / 67 / 77 / 82 / 86 | e145, e146, e148, e150, e152, e154, e155, e193, e208 |
| N34 | 10 | 0 / 34 / 62 / 88 / 109 / 124 / 135 / 141 / 146 / 150 / 152 | e159, e161, e162, e166, e168, e204, e207 |
| N35 | 5 | 0 / 20 / 29 / 37 / 44 / 50 | e172, e174, e175, e176, e177, e178, e180, e195, e203 |
| N36 | 4 | 0 / 30 / 55 / 76 / 81 | e181, e182, e184, e189, e190, e191, e192, e197, e204 |
| N37 | 9 | 0 / 34 / 65 / 93 / 115 / 132 / 147 / 160 / 172 / 182 | e122, e126, e127, e128, e194, e203 |
| N38 | 9 | 0 / 34 / 60 / 84 / 104 / 118 / 130 / 140 / 148 / 155 | e134, e137, e138, e139, e143, e144, e200, e205 |
| N39 | 6 | 0 / 29 / 55 / 67 / 77 / 83 / 86 | e146, e147, e149, e151, e152, e153, e156, e194, e200 |
| N40 | 8 | 0 / 32 / 60 / 86 / 106 / 125 / 142 / 155 / 158 | e158, e159, e160, e162, e166, e168, e199, e208 |
| N41 | 5 | 0 / 28 / 43 / 53 / 59 / 62 | e171, e174, e176, e177, e178, e203, e204 |
| N42 | 6 | 0 / 30 / 53 / 74 / 89 / 94 / 97 | e181, e182, e183, e185, e188, e196, e204 |
| N43 | 3 | 0 / 34 / 60 / 62 | e122, e123, e124, e126, e129, e195, e199 |
| N44 | 5 | 0 / 32 / 61 / 75 / 87 / 96 | e133, e135, e136, e137, e139, e140, e143, e199, e204 |
| N45 | 5 | 0 / 33 / 64 / 94 / 102 / 108 | e145, e146, e148, e149, e150, e154, e194, e208 |
| N46 | 10 | 0 / 21 / 40 / 57 / 72 / 86 / 98 / 109 / 118 / 124 / 129 | e157, e158, e163, e166, e167, e198, e205 |
| N47 | 7 | 0 / 30 / 59 / 86 / 108 / 126 / 133 / 135 | e170, e171, e172, e175, e176, e179, e180, e193, e199 |
| N48 | 6 | 0 / 19 / 34 / 44 / 52 / 59 / 64 | e181, e182, e184, e185, e186, e188, e190, e202, e207 |
| N49 | 7 | 0 / 35 / 63 / 86 / 101 / 112 / 120 / 124 | e121, e122, e124, e126, e127, e130, e132, e198, e200 |
| N50 | 6 | 0 / 35 / 68 / 92 / 106 / 119 / 127 | e135, e136, e137, e141, e144, e196, e204 |

Fallas: ronda 1: N44, N45, N46, N47, N48, N49, N50; ronda 2: N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46; ronda 3: N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40; ronda 4: N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33; ronda 5: N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43; ronda 6: N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47.

**Tiempos** (mediana de 5 repeticiones de la simulación completa, time.perf_counter, sin traza): uniforme 2.946 ms; concentrada 3.589 ms.

Precondiciones del voraz (tablas): utilidad u_i: creciente (ganancias >= 0): sí; utilidad u_i: cóncava (ganancias no crecientes): sí.

## Política uniforme

### Ronda 1 — cupo de la ronda b = 10

Fallan: N44, N45, N46, N47, N48, N49, N50. Disponibles (18, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N33 (+8, f=35) → N40 (+7, f=42) → N39 (+6, f=48) → N30 (+5, f=53) → N43 (+5, f=58) → N26 (+4, f=62) → N28 (+3, f=65) → N31 (+2, f=67) → N34 (+2, f=69).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 4 | 1 | 32 | 3 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 4 | 1 | 30 | 3 |
| N33 | 7 | 0 | 0 | 7 |
| N40 | 8 | 1 | 32 | 7 |
| N39 | 6 | 0 | 0 | 6 |
| N30 | 10 | 1 | 33 | 9 |
| N43 | 3 | 1 | 34 | 2 |
| N26 | 6 | 2 | 69 | 4 |
| N28 | 4 | 1 | 31 | 3 |
| N31 | 3 | 1 | 34 | 2 |
| N34 | 10 | 1 | 34 | 9 |

Unidades en orden de ganancia: N26 (+35), N43 (+34), N26 (+34), N31 (+34), N34 (+34), N30 (+33), N32 (+32), N40 (+32), N28 (+31), N36 (+30).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 329; f(A_t) = 69.

### Ronda 2 — cupo de la ronda b = 10

Fallan: N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46. Disponibles (22, no fallan y les queda presupuesto): N26, N27, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N43, N44, N45, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N33 (+8, f=35) → N49 (+8, f=43) → N40 (+7, f=50) → N39 (+6, f=56) → N30 (+5, f=61) → N38 (+4, f=65) → N48 (+4, f=69) → N31 (+3, f=72) → N47 (+3, f=75).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 3 | 1 | 32 | 2 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 3 | 1 | 30 | 2 |
| N33 | 7 | 0 | 0 | 7 |
| N49 | 7 | 1 | 35 | 6 |
| N40 | 7 | 1 | 32 | 6 |
| N39 | 6 | 1 | 29 | 5 |
| N30 | 9 | 2 | 63 | 7 |
| N38 | 9 | 1 | 34 | 8 |
| N48 | 6 | 0 | 0 | 6 |
| N31 | 2 | 1 | 34 | 1 |
| N47 | 7 | 1 | 30 | 6 |

Unidades en orden de ganancia: N49 (+35), N38 (+34), N31 (+34), N30 (+33), N32 (+32), N40 (+32), N36 (+30), N30 (+30), N47 (+30), N39 (+29).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 319; f(A_t) = 75.

### Ronda 3 — cupo de la ronda b = 10

Fallan: N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40. Disponibles (24, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N33 (+8, f=35) → N49 (+8, f=43) → N28 (+6, f=49) → N39 (+6, f=55) → N30 (+5, f=60) → N34 (+4, f=64) → N38 (+4, f=68) → N47 (+4, f=72) → N31 (+3, f=75).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 2 | 1 | 32 | 1 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 2 | 1 | 30 | 1 |
| N33 | 7 | 0 | 0 | 7 |
| N49 | 6 | 1 | 35 | 5 |
| N28 | 3 | 1 | 31 | 2 |
| N39 | 5 | 0 | 0 | 5 |
| N30 | 7 | 2 | 63 | 5 |
| N34 | 9 | 1 | 34 | 8 |
| N38 | 8 | 1 | 34 | 7 |
| N47 | 6 | 1 | 30 | 5 |
| N31 | 1 | 1 | 34 | 0 |

Unidades en orden de ganancia: N49 (+35), N34 (+34), N38 (+34), N31 (+34), N30 (+33), N32 (+32), N28 (+31), N36 (+30), N30 (+30), N47 (+30).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 323; f(A_t) = 75.

### Ronda 4 — cupo de la ronda b = 10

Fallan: N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33. Disponibles (17, no fallan y les queda presupuesto): N34, N35, N36, N37, N38, N39, N40, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N35 (+9, f=9) → N36 (+9, f=18) → N39 (+9, f=27) → N40 (+8, f=35) → N49 (+8, f=43) → N38 (+7, f=50) → N48 (+5, f=55) → N44 (+4, f=59) → N45 (+4, f=63) → N47 (+4, f=67) → N46 (+3, f=70) → N42 (+2, f=72).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N35 | 5 | 0 | 0 | 5 |
| N36 | 1 | 1 | 30 | 0 |
| N39 | 5 | 0 | 0 | 5 |
| N40 | 6 | 1 | 32 | 5 |
| N49 | 5 | 1 | 35 | 4 |
| N38 | 7 | 1 | 34 | 6 |
| N48 | 6 | 0 | 0 | 6 |
| N44 | 5 | 1 | 32 | 4 |
| N45 | 5 | 3 | 94 | 2 |
| N47 | 5 | 1 | 30 | 4 |
| N46 | 10 | 0 | 0 | 10 |
| N42 | 6 | 1 | 30 | 5 |

Unidades en orden de ganancia: N49 (+35), N38 (+34), N45 (+33), N40 (+32), N44 (+32), N45 (+31), N36 (+30), N45 (+30), N47 (+30), N42 (+30).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 317; f(A_t) = 72.

### Ronda 5 — cupo de la ronda b = 10

Fallan: N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43. Disponibles (14, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N32, N33, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N47 (+9, f=18) → N48 (+9, f=27) → N49 (+8, f=35) → N27 (+7, f=42) → N28 (+7, f=49) → N30 (+5, f=54) → N45 (+5, f=59) → N26 (+3, f=62) → N29 (+2, f=64) → N46 (+2, f=66) → N33 (+1, f=67).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 1 | 1 | 32 | 0 |
| N47 | 4 | 1 | 30 | 3 |
| N48 | 6 | 0 | 0 | 6 |
| N49 | 4 | 1 | 35 | 3 |
| N27 | 3 | 0 | 0 | 3 |
| N28 | 2 | 1 | 31 | 1 |
| N30 | 5 | 1 | 33 | 4 |
| N45 | 2 | 2 | 64 | 0 |
| N26 | 4 | 2 | 69 | 2 |
| N29 | 9 | 1 | 31 | 8 |
| N46 | 10 | 0 | 0 | 10 |
| N33 | 7 | 0 | 0 | 7 |

Unidades en orden de ganancia: N49 (+35), N26 (+35), N26 (+34), N30 (+33), N45 (+33), N32 (+32), N28 (+31), N45 (+31), N29 (+31), N47 (+30).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 325; f(A_t) = 67.

### Ronda 6 — cupo de la ronda b = 10

Fallan: N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47. Disponibles (17, no fallan y les queda presupuesto): N26, N27, N28, N29, N33, N34, N35, N37, N38, N39, N40, N41, N42, N43, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N33 (+9, f=9) → N35 (+9, f=18) → N48 (+9, f=27) → N49 (+9, f=36) → N28 (+7, f=43) → N38 (+7, f=50) → N39 (+6, f=56) → N50 (+5, f=61) → N40 (+4, f=65) → N43 (+2, f=67) → N26 (+1, f=68) → N27 (+1, f=69).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N33 | 7 | 0 | 0 | 7 |
| N35 | 5 | 0 | 0 | 5 |
| N48 | 6 | 0 | 0 | 6 |
| N49 | 3 | 1 | 35 | 2 |
| N28 | 1 | 1 | 31 | 0 |
| N38 | 6 | 1 | 34 | 5 |
| N39 | 5 | 1 | 29 | 4 |
| N50 | 6 | 2 | 68 | 4 |
| N40 | 5 | 1 | 32 | 4 |
| N43 | 2 | 1 | 34 | 1 |
| N26 | 2 | 2 | 69 | 0 |
| N27 | 3 | 0 | 0 | 3 |

Unidades en orden de ganancia: N49 (+35), N50 (+35), N26 (+35), N38 (+34), N43 (+34), N26 (+34), N50 (+33), N40 (+32), N28 (+31), N39 (+29).

Gastado 10 de 10; pasan 0 a la siguiente ronda. Utilidad de la ronda = 332; f(A_t) = 69.

**Total uniforme:** utilidad 1945, presupuesto gastado 60 de 127. Por el piso de las cuotas, 1 unidad(es) de B no se asignan a ninguna ronda.

## Política concentrada

### Ronda 1 — cupo de la ronda b = 18

Fallan: N44, N45, N46, N47, N48, N49, N50. Disponibles (18, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N33 (+8, f=35) → N40 (+7, f=42) → N39 (+6, f=48) → N30 (+5, f=53) → N43 (+5, f=58) → N26 (+4, f=62) → N28 (+3, f=65) → N31 (+2, f=67) → N34 (+2, f=69).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 4 | 2 | 59 | 2 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 4 | 1 | 30 | 3 |
| N33 | 7 | 0 | 0 | 7 |
| N40 | 8 | 3 | 86 | 5 |
| N39 | 6 | 1 | 29 | 5 |
| N30 | 10 | 3 | 92 | 7 |
| N43 | 3 | 1 | 34 | 2 |
| N26 | 6 | 2 | 69 | 4 |
| N28 | 4 | 1 | 31 | 3 |
| N31 | 3 | 2 | 63 | 1 |
| N34 | 10 | 2 | 62 | 8 |

Unidades en orden de ganancia: N26 (+35), N43 (+34), N26 (+34), N31 (+34), N34 (+34), N30 (+33), N32 (+32), N40 (+32), N28 (+31), N36 (+30), N30 (+30), N39 (+29), N30 (+29), N31 (+29), N40 (+28), N34 (+28), N32 (+27), N40 (+26).

Gastado 18 de 18; pasan 0 a la siguiente ronda. Utilidad de la ronda = 555; f(A_t) = 69.

### Ronda 2 — cupo de la ronda b = 15

Fallan: N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46. Disponibles (22, no fallan y les queda presupuesto): N26, N27, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N43, N44, N45, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N32 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N33 (+8, f=35) → N49 (+8, f=43) → N40 (+7, f=50) → N39 (+6, f=56) → N30 (+5, f=61) → N38 (+4, f=65) → N48 (+4, f=69) → N31 (+3, f=72) → N47 (+3, f=75).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N32 | 2 | 2 | 59 | 0 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 3 | 1 | 30 | 2 |
| N33 | 7 | 0 | 0 | 7 |
| N49 | 7 | 2 | 63 | 5 |
| N40 | 5 | 2 | 60 | 3 |
| N39 | 5 | 1 | 29 | 4 |
| N30 | 7 | 3 | 92 | 4 |
| N38 | 9 | 1 | 34 | 8 |
| N48 | 6 | 0 | 0 | 6 |
| N31 | 1 | 1 | 34 | 0 |
| N47 | 7 | 2 | 59 | 5 |

Unidades en orden de ganancia: N49 (+35), N38 (+34), N31 (+34), N30 (+33), N32 (+32), N40 (+32), N36 (+30), N30 (+30), N47 (+30), N39 (+29), N30 (+29), N47 (+29), N49 (+28), N40 (+28), N32 (+27).

Gastado 15 de 15; pasan 0 a la siguiente ronda. Utilidad de la ronda = 460; f(A_t) = 75.

### Ronda 3 — cupo de la ronda b = 12

Fallan: N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40. Disponibles (22, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N33, N34, N35, N36, N37, N38, N39, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N33 (+9, f=9) → N35 (+9, f=18) → N36 (+9, f=27) → N49 (+9, f=36) → N44 (+8, f=44) → N28 (+6, f=50) → N39 (+6, f=56) → N30 (+5, f=61) → N34 (+4, f=65) → N38 (+4, f=69) → N47 (+3, f=72) → N48 (+3, f=75).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N33 | 7 | 0 | 0 | 7 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 2 | 1 | 30 | 1 |
| N49 | 5 | 1 | 35 | 4 |
| N44 | 5 | 2 | 61 | 3 |
| N28 | 3 | 1 | 31 | 2 |
| N39 | 4 | 1 | 29 | 3 |
| N30 | 4 | 3 | 92 | 1 |
| N34 | 8 | 1 | 34 | 7 |
| N38 | 8 | 1 | 34 | 7 |
| N47 | 5 | 1 | 30 | 4 |
| N48 | 6 | 0 | 0 | 6 |

Unidades en orden de ganancia: N49 (+35), N34 (+34), N38 (+34), N30 (+33), N44 (+32), N28 (+31), N36 (+30), N30 (+30), N47 (+30), N44 (+29), N39 (+29), N30 (+29).

Gastado 12 de 12; pasan 0 a la siguiente ronda. Utilidad de la ronda = 376; f(A_t) = 75.

### Ronda 4 — cupo de la ronda b = 9

Fallan: N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33. Disponibles (17, no fallan y les queda presupuesto): N34, N35, N36, N37, N38, N39, N40, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N35 (+9, f=9) → N36 (+9, f=18) → N39 (+9, f=27) → N40 (+8, f=35) → N49 (+8, f=43) → N38 (+7, f=50) → N48 (+5, f=55) → N44 (+4, f=59) → N45 (+4, f=63) → N47 (+4, f=67) → N46 (+3, f=70) → N42 (+2, f=72).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N35 | 5 | 0 | 0 | 5 |
| N36 | 1 | 1 | 30 | 0 |
| N39 | 3 | 0 | 0 | 3 |
| N40 | 3 | 1 | 32 | 2 |
| N49 | 4 | 1 | 35 | 3 |
| N38 | 7 | 1 | 34 | 6 |
| N48 | 6 | 0 | 0 | 6 |
| N44 | 3 | 1 | 32 | 2 |
| N45 | 5 | 3 | 94 | 2 |
| N47 | 4 | 1 | 30 | 3 |
| N46 | 10 | 0 | 0 | 10 |
| N42 | 6 | 0 | 0 | 6 |

Unidades en orden de ganancia: N49 (+35), N38 (+34), N45 (+33), N40 (+32), N44 (+32), N45 (+31), N36 (+30), N45 (+30), N47 (+30).

Gastado 9 de 9; pasan 0 a la siguiente ronda. Utilidad de la ronda = 287; f(A_t) = 72.

### Ronda 5 — cupo de la ronda b = 6

Fallan: N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43. Disponibles (13, no fallan y les queda presupuesto): N26, N27, N28, N29, N30, N33, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N33 (+9, f=9) → N44 (+9, f=18) → N48 (+9, f=27) → N49 (+9, f=36) → N28 (+7, f=43) → N47 (+7, f=50) → N30 (+5, f=55) → N26 (+3, f=58) → N27 (+3, f=61) → N29 (+2, f=63) → N45 (+2, f=65) → N46 (+2, f=67).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N33 | 7 | 0 | 0 | 7 |
| N44 | 2 | 1 | 32 | 1 |
| N48 | 6 | 0 | 0 | 6 |
| N49 | 3 | 1 | 35 | 2 |
| N28 | 2 | 0 | 0 | 2 |
| N47 | 3 | 0 | 0 | 3 |
| N30 | 1 | 1 | 33 | 0 |
| N26 | 4 | 2 | 69 | 2 |
| N27 | 3 | 0 | 0 | 3 |
| N29 | 9 | 0 | 0 | 9 |
| N45 | 2 | 1 | 33 | 1 |
| N46 | 10 | 0 | 0 | 10 |

Unidades en orden de ganancia: N49 (+35), N26 (+35), N26 (+34), N30 (+33), N45 (+33), N44 (+32).

Gastado 6 de 6; pasan 0 a la siguiente ronda. Utilidad de la ronda = 202; f(A_t) = 67.

### Ronda 6 — cupo de la ronda b = 3

Fallan: N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47. Disponibles (17, no fallan y les queda presupuesto): N26, N27, N28, N29, N33, N34, N35, N37, N38, N39, N40, N41, N42, N43, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N33 (+9, f=9) → N35 (+9, f=18) → N48 (+9, f=27) → N49 (+9, f=36) → N28 (+7, f=43) → N38 (+7, f=50) → N39 (+6, f=56) → N50 (+5, f=61) → N40 (+4, f=65) → N43 (+2, f=67) → N26 (+1, f=68) → N27 (+1, f=69).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N33 | 7 | 0 | 0 | 7 |
| N35 | 5 | 0 | 0 | 5 |
| N48 | 6 | 0 | 0 | 6 |
| N49 | 2 | 1 | 35 | 1 |
| N28 | 2 | 0 | 0 | 2 |
| N38 | 6 | 0 | 0 | 6 |
| N39 | 3 | 0 | 0 | 3 |
| N50 | 6 | 1 | 35 | 5 |
| N40 | 2 | 0 | 0 | 2 |
| N43 | 2 | 0 | 0 | 2 |
| N26 | 2 | 1 | 35 | 1 |
| N27 | 3 | 0 | 0 | 3 |

Unidades en orden de ganancia: N49 (+35), N50 (+35), N26 (+35).

Gastado 3 de 3; pasan 0 a la siguiente ronda. Utilidad de la ronda = 105; f(A_t) = 69.

**Total concentrada:** utilidad 1985, presupuesto gastado 63 de 127. Por el piso de las cuotas, 1 unidad(es) de B no se asignan a ninguna ronda.

## Comparación

| Política | Ronda 1 | Ronda 2 | Ronda 3 | Ronda 4 | Ronda 5 | Ronda 6 | Utilidad total | Gastado |
|---|---|---|---|---|---|---|---|---|
| uniforme | 329 | 319 | 323 | 317 | 325 | 332 | 1945 | 60 |
| concentrada | 555 | 460 | 376 | 287 | 202 | 105 | 1985 | 63 |

Con estas fallas gana: **concentrada**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [uniforme] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [uniforme] tamaño de A_t = min(k, disponibles) en cada ronda | <= 12 | 12 | CUMPLE |
| [uniforme] cupo b_t de la política uniforme recalculado y Σ x_t <= b_t | sí | no | NO CUMPLE |
| [uniforme] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [uniforme] x_i entero | sí | sí | CUMPLE |
| [uniforme] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | no | NO CUMPLE |
| [uniforme] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [uniforme] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [uniforme] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [uniforme] gasto total de las T rondas <= B | <= 127 | 60 | CUMPLE |
| [concentrada] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [concentrada] tamaño de A_t = min(k, disponibles) en cada ronda | <= 12 | 12 | CUMPLE |
| [concentrada] cupo b_t de la política concentrada recalculado y Σ x_t <= b_t | sí | no | NO CUMPLE |
| [concentrada] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [concentrada] x_i entero | sí | sí | CUMPLE |
| [concentrada] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | no | NO CUMPLE |
| [concentrada] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [concentrada] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [concentrada] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [concentrada] gasto total de las T rondas <= B | <= 127 | 63 | CUMPLE |
