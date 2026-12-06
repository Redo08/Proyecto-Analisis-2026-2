# Variante 1 — costos de participación · caso variante_1 (versión 1.7.0)

N = 10, presupuesto de participación W = 12, universo de 12 elementos. Costos: dados en la entrada. f(A) = número de elementos distintos que cubren los nodos de A.

| Nodo | Costo c_j | Cubre | |S_j| |
|---|---|---|---|
| N01 | 2 | e1, e2, e3 | 3 |
| N02 | 3 | e2, e4, e5 | 3 |
| N03 | 4 | e5, e6, e7 | 3 |
| N04 | 1 | e1 | 1 |
| N05 | 5 | e7, e8, e9, e10 | 4 |
| N06 | 3 | e3, e8 | 2 |
| N07 | 6 | e4, e9, e11 | 3 |
| N08 | 2 | e6, e11, e12 | 3 |
| N09 | 4 | e10, e12 | 2 |
| N10 | 5 | e1, e5, e9, e12 | 4 |

**Solución entregada (voraz modificado): A = ['N01', 'N08', 'N05', 'N02'], f(A) = 12, c(A) = 12 ≤ W = 12.**

**Tiempos** (mediana de hasta 5 repeticiones, time.perf_counter, sin traza): voraz modificado 0.017 ms; enumeración parcial 0.226 ms; óptimo exacto (1 ejecución) 0.261 ms.

## 1. Voraz modificado (Khuller et al., 1999, Algoritmo 1) — garantía (1/2)(1−1/e) · SOLUCIÓN ENTREGADA

Voraz por razón Δ/c: en cada paso se toma el candidato de mayor razón; si no cabe en W se descarta y se sigue con los demás. Termina cuando ningún candidato aporta elementos nuevos.

| Paso | 3 mejores razones Δ/c | Nodo | Δ | c | Δ/c | Acción | c(G) | f(G) |
|---|---|---|---|---|---|---|---|---|
| 1 | N01 (3/2=1.50), N08 (3/2=1.50), N02 (3/3=1.00) | N01 | 3 | 2 | 1.500 | agregado | 2 | 3 |
| 2 | N08 (3/2=1.50), N05 (4/5=0.80), N03 (3/4=0.75) | N08 | 3 | 2 | 1.500 | agregado | 4 | 6 |
| 3 | N05 (4/5=0.80), N02 (2/3=0.67), N03 (2/4=0.50) | N05 | 4 | 5 | 0.800 | agregado | 9 | 10 |
| 4 | N02 (2/3=0.67), N03 (1/4=0.25), N10 (1/5=0.20) | N02 | 2 | 3 | 0.667 | agregado | 12 | 12 |

Voraz por razón: ['N01', 'N08', 'N05', 'N02'], f = 12, c = 12. Mejor nodo individual: N05 con f = 4. **Gana: voraz por razón** → A = ['N01', 'N08', 'N05', 'N02'], f(A) = 12.

## 2. Enumeración parcial (Khuller et al., 1999, Algoritmo 2) — garantía 1−1/e · complemento

Se evaluaron 55 grupos factibles de 1 o 2 nodos y se completó con el voraz por razón cada uno de los 96 grupos factibles de 3 nodos (377 evaluaciones de f/Δ).

Gana el grupo inicial ['N01', 'N02', 'N05']; su voraz por razón:

| Paso | 3 mejores razones Δ/c | Nodo | Δ | c | Δ/c | Acción | c(G) | f(G) |
|---|---|---|---|---|---|---|---|---|
| 1 | N08 (3/2=1.50), N03 (1/4=0.25), N09 (1/4=0.25) | N08 | 3 | 2 | 1.500 | agregado | 12 | 12 |

Enumeración parcial: A = ['N01', 'N02', 'N05', 'N08'], f(A) = 12, c(A) = 12.

**Óptimo exacto (programación dinámica OPT(i, b, C)):** A* = ['N01', 'N02', 'N05', 'N08'], f* = 12, c(A*) = 12; 469 subproblemas o nodos. Razones: voraz modificado 1.0000 (cota 0.3161), enumeración parcial 1.0000 (cota 0.6321).

## 3. Verificación de restricciones

| Chequeo | Esperado | Obtenido | Estado |
|---|---|---|---|
| voraz modificado (entregado): costo de participación c(A) <= W | <= 12 | 12 | CUMPLE |
| voraz modificado (entregado): nodos distintos y válidos | sí | sí | CUMPLE |
| voraz modificado (entregado): f(A) recalculada desde cero | 12 | 12 | CUMPLE |
| enumeración parcial (complemento): costo de participación c(A) <= W | <= 12 | 12 | CUMPLE |
| enumeración parcial (complemento): nodos distintos y válidos | sí | sí | CUMPLE |
| enumeración parcial (complemento): f(A) recalculada desde cero | 12 | 12 | CUMPLE |
| voraz modificado = máx(voraz por razón, mejor individual) | 12 | 12 | CUMPLE |
| óptimo exacto: c(A*) <= W y f(A*) recalculada = f* | 12 | 12 | CUMPLE |
| f* >= f(voraz modificado) y f* >= f(enumeración parcial) | >= 12 | 12 | CUMPLE |
| garantía voraz modificado: f >= (1/2)(1-1/e) f* | >= 3.793 | 12 | CUMPLE |
| garantía enumeración parcial: f >= (1-1/e) f* | >= 7.585 | 12 | CUMPLE |
