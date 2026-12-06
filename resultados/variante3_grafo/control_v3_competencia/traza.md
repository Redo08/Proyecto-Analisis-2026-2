# Variante 3 — nodos relacionados · caso control_v3_competencia (versión 1.7.0)

## Caso de competencia: U_i = u_i(x_i) (1 − γ Σ_{j vecino} p_ij x_j / B)

B = 2, γ = 1.0. Participan todos los nodos de la entrada. Pesos: p_ij = 1 si son vecinos (sin pesos).

| Nodo | Tope | u_i(0..tope) |
|---|---|---|
| A | 2 | 0 / 6 / 7 |
| B | 2 | 0 / 5 / 9 |

| Nodo | Vecinos |
|---|---|
| A | B |
| B | A |

### Voraz consciente (por ganancia total: cada unidad al nodo que más aumenta U)

- Unidad 1: mejores ΔU A +6.000, B +5.000 → **A** (U = 6.000).
- Unidad 2: mejores ΔU A +1.000, B -0.500 → **A** (U = 7.000).

### Búsqueda local (movimientos de bloque mientras mejoren U)

| Iteración | Movimiento | Unidades | Desde | Hacia | U |
|---|---|---|---|---|---|
| 1 | transferir | 2 | A | B | 9.0000 |

### Comparación

| Método | Reparto (solo x > 0) | U | Tiempo (ms) |
|---|---|---|---|
| Voraz de la Parte 1 (ignora la competencia) | A=1, B=1 | 5.5 | — |
| Voraz consciente (por ganancia total) | A=2 | 7 | 0.004 |
| Heurística entregada (búsqueda local desde varios arranques) | B=2 | 9 | 0.075 |
| Óptimo exacto (ramificación y poda, 4 nodos) | B=2 | 9 | 0.039 (1 ejecución) |

Tiempos: mediana de las repeticiones con time.perf_counter, sin traza ni verificación.

¿El voraz consciente es óptimo? **no**. ¿La heurística es óptima? **sí**.

## Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| [competencia] ignora la competencia: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] voraz consciente: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] heurística: Σ x <= B, x_i entero, 0 <= x_i <= tope_i | <= 2 | 2 | CUMPLE |
| [competencia] factores 1 − γ Σ p_ij x_j / B >= 0 | >= 0 | 0.0000 | CUMPLE |
| [competencia] U acumulada por el voraz consciente = U recalculada | 7.000000 | 7.000000 | CUMPLE |
| [competencia] heurística >= voraz consciente | >= 7.0000 | 9.0000 | CUMPLE |
| [competencia] heurística en óptimo local (ningún movimiento de bloque mejora) | sí | sí | CUMPLE |
| [competencia] óptimo exacto >= todos los métodos | >= 9.0000 | 9.0000 | CUMPLE |
