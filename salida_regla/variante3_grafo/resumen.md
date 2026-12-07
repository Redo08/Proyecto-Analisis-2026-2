# Variante 3 — nodos relacionados (versión 1.7.0)

Aditivo: voraz de la Parte 1 sobre v_j = u_j + γ π_j h (óptimo). Competencia: se entrega la heurística (búsqueda local con movimientos de bloque); el voraz por ganancia total y el óptimo exacto se reportan para comparar. Tiempo = mediana de las repeticiones, sin traza.

| Caso | Caso del grafo | Método | Reparto | U | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|
| variante_3 | aditivo | voraz sobre v_j (óptimo) | N01=1, N02=2, N04=3, N05=2, N06=2, N07=2, N08=2, N11=2, N12=2, N13=1, N14=1, N15=1, N17=1, N18=4, N19=1, N21=1, N22=2, N24=1, N25=2, N26=1, N28=1, N29=1, N31=2, N32=2, N33=2, N34=1, N36=1, N37=2, N38=1, N39=3, N40=1, N41=2, N42=2, N43=2, N44=2, N46=1, N47=2, N49=1 | 5797 | 0.252 | OK |
| variante_3 | competencia | voraz que ignora la competencia | N01=1, N02=2, N03=3, N05=1, N06=1, N08=1, N11=1, N13=1, N14=1, N15=2, N16=1, N18=1, N19=1, N21=1, N22=2, N26=2, N28=1, N29=1, N35=2, N41=1, N49=1 | 814.429 |  | OK |
| variante_3 | competencia | voraz por ganancia total | N01=1, N02=2, N03=3, N05=1, N09=1, N13=1, N15=2, N16=1, N19=2, N21=1, N22=2, N26=2, N35=2, N39=1, N41=3, N45=1, N49=2 | 871.393 | 89.547 | OK |
| variante_3 | competencia | heurística (entregada) | N01=1, N03=4, N05=1, N09=1, N13=1, N15=2, N19=2, N22=2, N27=1, N29=1, N35=2, N39=2, N41=4, N45=2, N49=2 | 890.286 | 2647.272 | OK |
