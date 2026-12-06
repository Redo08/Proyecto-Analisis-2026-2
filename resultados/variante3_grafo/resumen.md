# Variante 3 — nodos relacionados (versión 1.7.0)

Aditivo: voraz de la Parte 1 sobre v_j = u_j + γ π_j h (óptimo). Competencia: se entrega la heurística (búsqueda local con movimientos de bloque); el voraz por ganancia total y el óptimo exacto se reportan para comparar. Tiempo = mediana de las repeticiones, sin traza.

| Caso | Caso del grafo | Método | Reparto | U | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|
| control_v3_competencia | competencia | voraz que ignora la competencia | (1, 1) | 5.5 |  | OK |
| control_v3_competencia | competencia | voraz por ganancia total | (2, 0) | 7 | 0.004 | OK |
| control_v3_competencia | competencia | heurística (entregada) | (0, 2) | 9 | 0.075 | OK |
| control_v3_competencia | competencia | óptimo exacto | (0, 2) | 9 | 0.039 | OK |
| variante_3 | aditivo | voraz sobre v_j (óptimo) | N02=1, N03=1, N04=1, N05=2, N07=1, N08=1, N09=1 | 118 | 0.018 | OK |
| variante_3 | competencia | voraz que ignora la competencia | N09=1, N10=1 | 11.5 |  | OK |
| variante_3 | competencia | voraz por ganancia total | N10=2 | 16 | 0.016 | OK |
| variante_3 | competencia | heurística (entregada) | N09=2 | 18 | 2.036 | OK |
| variante_3 | competencia | óptimo exacto | N09=2 | 18 | 0.074 | OK |
