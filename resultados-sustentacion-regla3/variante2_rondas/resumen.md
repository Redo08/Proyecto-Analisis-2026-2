# Variante 2 — T rondas con fallas (versión 1.7.0)

Cuotas: uniforme ⌊B/T⌋; concentrada ⌊B(T−t+1)/(T(T+1)/2)⌋; lo no gastado pasa a la ronda siguiente. Tiempo = mediana de las repeticiones de la simulación completa, sin traza.

| Caso | T | B total | Política | Utilidad total | Gastado | Utilidad por ronda | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|---|---|
| variante_2 | 6 | 127 | uniforme | 1945 | 60 | 329 / 319 / 323 / 317 / 325 / 332 | 2.946 | FALLAN |
| variante_2 | 6 | 127 | concentrada | 1985 | 63 | 555 / 460 / 376 / 287 / 202 / 105 | 3.589 | FALLAN |
