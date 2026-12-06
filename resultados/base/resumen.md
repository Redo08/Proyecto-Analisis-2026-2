# Solución base — selección voraz y reparto voraz (versión 1.7.0)

Python 3.13.18, Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39. Tiempo = mediana de 5 repeticiones (selección + reparto, sin traza).

f óptimo = óptimo exacto por programación dinámica ("no calculado" si superó el límite).

| Caso | N | k | B | A (voraz) | f(A) | f óptimo (PD) | Reparto | Utilidad | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|---|---|---|---|
| entrada_G2_red_15_nodos | 15 | 5 | 30 | [N03, N10, N08, N09, N01] | 20 | 20 | N03=5, N10=8, N08=6, N09=6, N01=5 | 98.6717 | 0.025 | OK |
