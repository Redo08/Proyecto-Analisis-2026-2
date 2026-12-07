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

**Tiempos** (mediana de 5 repeticiones de la simulación completa, time.perf_counter, sin traza): uniforme 83.751 ms; concentrada 83.595 ms.

Precondiciones del voraz (tablas): utilidad u_i: creciente (ganancias >= 0): sí; utilidad u_i: cóncava (ganancias no crecientes): sí.

## Política uniforme

### Ronda 1 — cupo de la ronda b = 21

Fallan: N44, N45, N46, N47, N48, N49, N50. Disponibles (43, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N25, N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N08 (+10, f=82) → N09 (+10, f=92) → N10 (+10, f=102) → N11 (+10, f=112) → N12 (+10, f=122).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N29 | 9 | 3 | 89 | 6 |
| N16 | 9 | 2 | 67 | 7 |
| N37 | 9 | 2 | 65 | 7 |
| N26 | 6 | 2 | 69 | 4 |
| N30 | 10 | 3 | 92 | 7 |
| N13 | 7 | 2 | 66 | 5 |
| N23 | 4 | 1 | 35 | 3 |
| N31 | 3 | 2 | 63 | 1 |
| N34 | 10 | 1 | 34 | 9 |
| N38 | 9 | 1 | 34 | 8 |
| N43 | 3 | 1 | 34 | 2 |
| N14 | 5 | 1 | 33 | 4 |

Unidades en orden de ganancia: N16 (+35), N26 (+35), N13 (+35), N23 (+35), N37 (+34), N26 (+34), N31 (+34), N34 (+34), N38 (+34), N43 (+34), N30 (+33), N14 (+33), N16 (+32), N29 (+31), N37 (+31), N13 (+31), N29 (+30), N30 (+30), N30 (+29), N31 (+29), N29 (+28).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 681; f(A_t) = 53.

### Ronda 2 — cupo de la ronda b = 21

Fallan: N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46. Disponibles (32, no fallan y les queda presupuesto): N13, N14, N17, N18, N19, N21, N22, N23, N24, N25, N26, N27, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N43, N44, N45, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N17 (+9, f=9) → N36 (+9, f=18) → N13 (+8, f=26) → N32 (+8, f=34) → N39 (+8, f=42) → N40 (+7, f=49) → N22 (+5, f=54) → N33 (+5, f=59) → N48 (+5, f=64) → N25 (+4, f=68) → N35 (+4, f=72) → N38 (+4, f=76).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N45 | 5 | 3 | 94 | 2 |
| N26 | 4 | 2 | 69 | 2 |
| N37 | 7 | 2 | 65 | 5 |
| N50 | 6 | 2 | 68 | 4 |
| N30 | 7 | 3 | 92 | 4 |
| N13 | 5 | 2 | 66 | 3 |
| N29 | 6 | 2 | 61 | 4 |
| N23 | 3 | 1 | 35 | 2 |
| N49 | 7 | 1 | 35 | 6 |
| N31 | 1 | 1 | 34 | 0 |
| N34 | 9 | 1 | 34 | 8 |
| N38 | 8 | 1 | 34 | 7 |

Unidades en orden de ganancia: N26 (+35), N50 (+35), N13 (+35), N23 (+35), N49 (+35), N26 (+34), N37 (+34), N31 (+34), N34 (+34), N38 (+34), N45 (+33), N50 (+33), N30 (+33), N45 (+31), N37 (+31), N13 (+31), N29 (+31), N45 (+30), N30 (+30), N29 (+30), N30 (+29).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 687; f(A_t) = 55.

### Ronda 3 — cupo de la ronda b = 21

Fallan: N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40. Disponibles (36, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N25, N26, N27, N28, N29, N30, N32, N33, N34, N35, N36, N37, N38, N39, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N08 (+10, f=82) → N09 (+10, f=92) → N10 (+10, f=102) → N11 (+10, f=112) → N12 (+10, f=122).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N34 | 8 | 1 | 34 | 7 |
| N37 | 5 | 2 | 65 | 3 |
| N47 | 7 | 2 | 59 | 5 |
| N30 | 4 | 3 | 92 | 1 |
| N50 | 4 | 2 | 68 | 2 |
| N26 | 2 | 2 | 69 | 0 |
| N29 | 4 | 2 | 61 | 2 |
| N45 | 2 | 2 | 64 | 0 |
| N49 | 6 | 1 | 35 | 5 |
| N38 | 7 | 1 | 34 | 6 |
| N43 | 2 | 1 | 34 | 1 |
| N44 | 5 | 2 | 61 | 3 |

Unidades en orden de ganancia: N50 (+35), N26 (+35), N49 (+35), N34 (+34), N37 (+34), N26 (+34), N38 (+34), N43 (+34), N30 (+33), N50 (+33), N45 (+33), N44 (+32), N37 (+31), N29 (+31), N45 (+31), N47 (+30), N30 (+30), N29 (+30), N47 (+29), N30 (+29), N44 (+29).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 676; f(A_t) = 59.

### Ronda 4 — cupo de la ronda b = 21

Fallan: N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33. Disponibles (35, no fallan y les queda presupuesto): N02, N04, N06, N08, N10, N12, N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N25, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43, N44, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N02 (+12, f=12) → N04 (+10, f=22) → N06 (+10, f=32) → N08 (+10, f=42) → N10 (+10, f=52) → N12 (+10, f=62) → N17 (+9, f=71) → N36 (+9, f=80) → N13 (+8, f=88) → N39 (+8, f=96) → N40 (+8, f=104) → N38 (+7, f=111).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N16 | 7 | 3 | 95 | 4 |
| N37 | 3 | 3 | 93 | 0 |
| N50 | 2 | 2 | 68 | 0 |
| N23 | 2 | 2 | 63 | 0 |
| N49 | 5 | 2 | 63 | 3 |
| N34 | 7 | 1 | 34 | 6 |
| N43 | 1 | 1 | 34 | 0 |
| N14 | 4 | 1 | 33 | 3 |
| N13 | 3 | 2 | 66 | 1 |
| N24 | 6 | 1 | 33 | 5 |
| N44 | 3 | 2 | 61 | 1 |
| N38 | 6 | 1 | 34 | 5 |

Unidades en orden de ganancia: N16 (+35), N50 (+35), N23 (+35), N49 (+35), N13 (+35), N37 (+34), N34 (+34), N43 (+34), N38 (+34), N50 (+33), N14 (+33), N24 (+33), N16 (+32), N44 (+32), N37 (+31), N13 (+31), N44 (+29), N16 (+28), N37 (+28), N23 (+28), N49 (+28).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 677; f(A_t) = 53.

### Ronda 5 — cupo de la ronda b = 21

Fallan: N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43. Disponibles (31, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N14, N15, N17, N18, N19, N21, N22, N25, N27, N28, N29, N30, N32, N33, N44, N46, N47, N48, N49.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N08 (+10, f=82) → N09 (+10, f=92) → N10 (+10, f=102) → N11 (+10, f=112) → N12 (+10, f=122).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N46 | 10 | 0 | 0 | 10 |
| N47 | 5 | 3 | 86 | 2 |
| N25 | 8 | 3 | 81 | 5 |
| N49 | 3 | 3 | 86 | 0 |
| N22 | 4 | 2 | 60 | 2 |
| N29 | 2 | 2 | 61 | 0 |
| N32 | 4 | 2 | 59 | 2 |
| N14 | 3 | 2 | 57 | 1 |
| N30 | 1 | 1 | 33 | 0 |
| N08 | 1 | 1 | 32 | 0 |
| N44 | 1 | 1 | 32 | 0 |
| N05 | 1 | 1 | 31 | 0 |

Unidades en orden de ganancia: N49 (+35), N14 (+33), N30 (+33), N25 (+32), N32 (+32), N08 (+32), N44 (+32), N22 (+31), N29 (+31), N05 (+31), N47 (+30), N29 (+30), N47 (+29), N22 (+29), N49 (+28), N47 (+27), N32 (+27), N25 (+25), N25 (+24), N14 (+24), N49 (+23).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 618; f(A_t) = 73.

### Ronda 6 — cupo de la ronda b = 21

Fallan: N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47. Disponibles (26, no fallan y les queda presupuesto): N03, N04, N07, N11, N12, N13, N14, N15, N16, N19, N20, N22, N24, N27, N28, N32, N33, N34, N35, N36, N38, N39, N40, N41, N42, N48.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+12, f=12) → N04 (+10, f=22) → N07 (+10, f=32) → N11 (+10, f=42) → N12 (+10, f=52) → N32 (+9, f=61) → N35 (+9, f=70) → N36 (+9, f=79) → N33 (+8, f=87) → N13 (+7, f=94) → N40 (+7, f=101) → N39 (+6, f=107).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N16 | 4 | 4 | 122 | 0 |
| N34 | 6 | 3 | 88 | 3 |
| N38 | 5 | 1 | 34 | 4 |
| N22 | 2 | 2 | 60 | 0 |
| N24 | 5 | 2 | 60 | 3 |
| N32 | 2 | 2 | 59 | 0 |
| N14 | 1 | 1 | 33 | 0 |
| N28 | 4 | 1 | 31 | 3 |
| N36 | 4 | 1 | 30 | 3 |
| N13 | 1 | 1 | 35 | 0 |
| N40 | 8 | 2 | 60 | 6 |
| N42 | 6 | 1 | 30 | 5 |

Unidades en orden de ganancia: N16 (+35), N13 (+35), N34 (+34), N38 (+34), N24 (+33), N14 (+33), N16 (+32), N32 (+32), N40 (+32), N22 (+31), N28 (+31), N36 (+30), N42 (+30), N22 (+29), N16 (+28), N34 (+28), N40 (+28), N16 (+27), N24 (+27), N32 (+27), N34 (+26).

Gastado 21 de 21; pasan 0 a la siguiente ronda. Utilidad de la ronda = 642; f(A_t) = 52.

**Total uniforme:** utilidad 3981, presupuesto gastado 126 de 127. Por el piso de las cuotas, 1 unidad(es) de B no se asignan a ninguna ronda.

## Política concentrada

### Ronda 1 — cupo de la ronda b = 36

Fallan: N44, N45, N46, N47, N48, N49, N50. Disponibles (43, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N25, N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N08 (+10, f=82) → N09 (+10, f=92) → N10 (+10, f=102) → N11 (+10, f=112) → N12 (+10, f=122).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N29 | 9 | 4 | 111 | 5 |
| N30 | 10 | 3 | 92 | 7 |
| N37 | 9 | 4 | 115 | 5 |
| N16 | 9 | 5 | 147 | 4 |
| N40 | 8 | 3 | 86 | 5 |
| N26 | 6 | 3 | 93 | 3 |
| N34 | 10 | 3 | 88 | 7 |
| N13 | 7 | 2 | 66 | 5 |
| N38 | 9 | 3 | 84 | 6 |
| N23 | 4 | 2 | 63 | 2 |
| N31 | 3 | 2 | 63 | 1 |
| N22 | 4 | 2 | 60 | 2 |

Unidades en orden de ganancia: N16 (+35), N26 (+35), N13 (+35), N23 (+35), N37 (+34), N26 (+34), N34 (+34), N38 (+34), N31 (+34), N30 (+33), N16 (+32), N40 (+32), N29 (+31), N37 (+31), N13 (+31), N22 (+31), N29 (+30), N30 (+30), N30 (+29), N31 (+29), N22 (+29), N29 (+28), N37 (+28), N16 (+28), N40 (+28), N34 (+28), N23 (+28), N16 (+27), N40 (+26), N34 (+26), N38 (+26), N16 (+25), N26 (+24), N38 (+24), N29 (+22), N37 (+22).

Gastado 36 de 36; pasan 0 a la siguiente ronda. Utilidad de la ronda = 1068; f(A_t) = 52.

### Ronda 2 — cupo de la ronda b = 30

Fallan: N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46. Disponibles (32, no fallan y les queda presupuesto): N13, N14, N17, N18, N19, N21, N22, N23, N24, N25, N26, N27, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N40, N41, N43, N44, N45, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N17 (+9, f=9) → N36 (+9, f=18) → N13 (+8, f=26) → N32 (+8, f=34) → N39 (+8, f=42) → N40 (+7, f=49) → N22 (+5, f=54) → N33 (+5, f=59) → N48 (+5, f=64) → N25 (+4, f=68) → N35 (+4, f=72) → N38 (+4, f=76).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N37 | 5 | 3 | 93 | 2 |
| N45 | 5 | 3 | 94 | 2 |
| N26 | 3 | 2 | 69 | 1 |
| N30 | 7 | 3 | 92 | 4 |
| N50 | 6 | 2 | 68 | 4 |
| N29 | 5 | 3 | 89 | 2 |
| N34 | 7 | 3 | 88 | 4 |
| N13 | 5 | 2 | 66 | 3 |
| N23 | 2 | 2 | 63 | 0 |
| N49 | 7 | 2 | 63 | 5 |
| N40 | 5 | 3 | 86 | 2 |
| N44 | 5 | 2 | 61 | 3 |

Unidades en orden de ganancia: N26 (+35), N50 (+35), N13 (+35), N23 (+35), N49 (+35), N37 (+34), N26 (+34), N34 (+34), N45 (+33), N30 (+33), N50 (+33), N40 (+32), N44 (+32), N37 (+31), N45 (+31), N29 (+31), N13 (+31), N45 (+30), N30 (+30), N29 (+30), N30 (+29), N44 (+29), N37 (+28), N29 (+28), N34 (+28), N23 (+28), N49 (+28), N40 (+28), N34 (+26), N40 (+26).

Gastado 30 de 30; pasan 0 a la siguiente ronda. Utilidad de la ronda = 932; f(A_t) = 57.

### Ronda 3 — cupo de la ronda b = 24

Fallan: N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40. Disponibles (37, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N25, N26, N27, N28, N29, N30, N31, N32, N33, N34, N35, N36, N37, N38, N39, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N08 (+10, f=82) → N09 (+10, f=92) → N10 (+10, f=102) → N11 (+10, f=112) → N12 (+10, f=122).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N47 | 7 | 3 | 86 | 4 |
| N38 | 6 | 2 | 60 | 4 |
| N30 | 4 | 3 | 92 | 1 |
| N34 | 4 | 2 | 62 | 2 |
| N50 | 4 | 2 | 68 | 2 |
| N49 | 5 | 2 | 63 | 3 |
| N37 | 2 | 2 | 65 | 0 |
| N45 | 2 | 2 | 64 | 0 |
| N29 | 2 | 2 | 61 | 0 |
| N44 | 3 | 2 | 61 | 1 |
| N26 | 1 | 1 | 35 | 0 |
| N31 | 1 | 1 | 34 | 0 |

Unidades en orden de ganancia: N50 (+35), N49 (+35), N26 (+35), N38 (+34), N34 (+34), N37 (+34), N31 (+34), N30 (+33), N50 (+33), N45 (+33), N44 (+32), N37 (+31), N45 (+31), N29 (+31), N47 (+30), N30 (+30), N29 (+30), N47 (+29), N30 (+29), N44 (+29), N34 (+28), N49 (+28), N47 (+27), N38 (+26).

Gastado 24 de 24; pasan 0 a la siguiente ronda. Utilidad de la ronda = 751; f(A_t) = 59.

### Ronda 4 — cupo de la ronda b = 18

Fallan: N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33. Disponibles (33, no fallan y les queda presupuesto): N02, N04, N06, N08, N10, N12, N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N24, N25, N34, N35, N36, N38, N39, N40, N41, N42, N43, N44, N46, N47, N48, N49, N50.

Selección voraz (orden, ganancia Δ y f acumulada): N02 (+12, f=12) → N04 (+10, f=22) → N06 (+10, f=32) → N08 (+10, f=42) → N10 (+10, f=52) → N12 (+10, f=62) → N17 (+9, f=71) → N36 (+9, f=80) → N13 (+8, f=88) → N39 (+8, f=96) → N40 (+8, f=104) → N38 (+7, f=111).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N16 | 4 | 3 | 95 | 1 |
| N50 | 2 | 2 | 68 | 0 |
| N49 | 3 | 2 | 63 | 1 |
| N34 | 2 | 1 | 34 | 1 |
| N43 | 3 | 1 | 34 | 2 |
| N14 | 5 | 1 | 33 | 4 |
| N24 | 6 | 1 | 33 | 5 |
| N08 | 1 | 1 | 32 | 0 |
| N13 | 3 | 2 | 66 | 1 |
| N22 | 2 | 2 | 60 | 0 |
| N40 | 2 | 1 | 32 | 1 |
| N38 | 4 | 1 | 34 | 3 |

Unidades en orden de ganancia: N16 (+35), N50 (+35), N49 (+35), N13 (+35), N34 (+34), N43 (+34), N38 (+34), N50 (+33), N14 (+33), N24 (+33), N16 (+32), N08 (+32), N40 (+32), N13 (+31), N22 (+31), N22 (+29), N16 (+28), N49 (+28).

Gastado 18 de 18; pasan 0 a la siguiente ronda. Utilidad de la ronda = 584; f(A_t) = 62.

### Ronda 5 — cupo de la ronda b = 12

Fallan: N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43. Disponibles (28, no fallan y les queda presupuesto): N01, N02, N03, N04, N05, N06, N07, N09, N10, N11, N12, N14, N15, N17, N18, N19, N21, N25, N27, N28, N30, N32, N33, N44, N46, N47, N48, N49.

Selección voraz (orden, ganancia Δ y f acumulada): N01 (+12, f=12) → N02 (+10, f=22) → N03 (+10, f=32) → N04 (+10, f=42) → N05 (+10, f=52) → N06 (+10, f=62) → N07 (+10, f=72) → N09 (+10, f=82) → N10 (+10, f=92) → N11 (+10, f=102) → N12 (+10, f=112) → N17 (+9, f=121).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N47 | 4 | 2 | 59 | 2 |
| N25 | 8 | 1 | 32 | 7 |
| N32 | 4 | 1 | 32 | 3 |
| N14 | 4 | 1 | 33 | 3 |
| N49 | 1 | 1 | 35 | 0 |
| N30 | 1 | 1 | 33 | 0 |
| N44 | 1 | 1 | 32 | 0 |
| N05 | 1 | 1 | 31 | 0 |
| N21 | 4 | 1 | 31 | 3 |
| N28 | 4 | 1 | 31 | 3 |
| N10 | 1 | 1 | 30 | 0 |
| N17 | 4 | 0 | 0 | 4 |

Unidades en orden de ganancia: N49 (+35), N14 (+33), N30 (+33), N25 (+32), N32 (+32), N44 (+32), N05 (+31), N21 (+31), N28 (+31), N47 (+30), N10 (+30), N47 (+29).

Gastado 12 de 12; pasan 0 a la siguiente ronda. Utilidad de la ronda = 379; f(A_t) = 76.

### Ronda 6 — cupo de la ronda b = 6

Fallan: N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47. Disponibles (26, no fallan y les queda presupuesto): N03, N04, N07, N11, N12, N13, N14, N15, N16, N19, N20, N24, N27, N28, N32, N33, N34, N35, N36, N38, N39, N40, N41, N42, N43, N48.

Selección voraz (orden, ganancia Δ y f acumulada): N03 (+12, f=12) → N04 (+10, f=22) → N07 (+10, f=32) → N11 (+10, f=42) → N12 (+10, f=52) → N32 (+9, f=61) → N35 (+9, f=70) → N36 (+9, f=79) → N33 (+8, f=87) → N13 (+7, f=94) → N40 (+7, f=101) → N39 (+6, f=107).

| Nodo | Le quedaba (tope) | x en la ronda | u_i(x) | Le queda |
|---|---|---|---|---|
| N16 | 1 | 1 | 35 | 0 |
| N34 | 1 | 1 | 34 | 0 |
| N38 | 3 | 1 | 34 | 2 |
| N43 | 2 | 1 | 34 | 1 |
| N14 | 3 | 1 | 33 | 2 |
| N32 | 3 | 0 | 0 | 3 |
| N35 | 5 | 0 | 0 | 5 |
| N36 | 4 | 0 | 0 | 4 |
| N33 | 7 | 0 | 0 | 7 |
| N13 | 1 | 1 | 35 | 0 |
| N40 | 1 | 0 | 0 | 1 |
| N39 | 6 | 0 | 0 | 6 |

Unidades en orden de ganancia: N16 (+35), N13 (+35), N34 (+34), N38 (+34), N43 (+34), N14 (+33).

Gastado 6 de 6; pasan 0 a la siguiente ronda. Utilidad de la ronda = 205; f(A_t) = 68.

**Total concentrada:** utilidad 3919, presupuesto gastado 126 de 127. Por el piso de las cuotas, 1 unidad(es) de B no se asignan a ninguna ronda.

## Comparación

| Política | Ronda 1 | Ronda 2 | Ronda 3 | Ronda 4 | Ronda 5 | Ronda 6 | Utilidad total | Gastado |
|---|---|---|---|---|---|---|---|---|
| uniforme | 681 | 687 | 676 | 677 | 618 | 642 | 3981 | 126 |
| concentrada | 1068 | 932 | 751 | 584 | 379 | 205 | 3919 | 126 |

Con estas fallas gana: **uniforme**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [uniforme] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [uniforme] tamaño de A_t = min(k, disponibles) en cada ronda | <= 12 | 12 | CUMPLE |
| [uniforme] cupo b_t de la política uniforme recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [uniforme] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [uniforme] x_i entero | sí | sí | CUMPLE |
| [uniforme] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [uniforme] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [uniforme] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [uniforme] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [uniforme] gasto total de las T rondas <= B | <= 127 | 126 | CUMPLE |
| [concentrada] elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir | sí | sí | CUMPLE |
| [concentrada] tamaño de A_t = min(k, disponibles) en cada ronda | <= 12 | 12 | CUMPLE |
| [concentrada] cupo b_t de la política concentrada recalculado y Σ x_t <= b_t | sí | sí | CUMPLE |
| [concentrada] 0 <= x_i <= presupuesto que le queda al nodo (R_i) | sí | sí | CUMPLE |
| [concentrada] x_i entero | sí | sí | CUMPLE |
| [concentrada] se gasta el cupo o ya no hay unidades con ganancia positiva | sí | sí | CUMPLE |
| [concentrada] ninguna transferencia de 1 unidad mejora una ronda (Lema de topes) | sí | sí | CUMPLE |
| [concentrada] f(A_t) y utilidad de cada ronda recalculadas | sí | sí | CUMPLE |
| [concentrada] gasto total de cada nodo <= presupuesto_total_nodo | sí | sí | CUMPLE |
| [concentrada] gasto total de las T rondas <= B | <= 127 | 126 | CUMPLE |
