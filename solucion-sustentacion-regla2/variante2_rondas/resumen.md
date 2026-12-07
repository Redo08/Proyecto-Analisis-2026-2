# Variante 2 — T rondas con fallas (versión 1.7.0)

Cuotas: uniforme ⌊B/T⌋; concentrada ⌊B(T−t+1)/(T(T+1)/2)⌋; lo no gastado pasa a la ronda siguiente. Tiempo = mediana de las repeticiones de la simulación completa, sin traza.

| Caso | T | B total | Política | Utilidad total | Gastado | Utilidad por ronda | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|---|---|
| variante_2 | 6 | 127 | uniforme | 3439 | 127 | 216 / 763 / 697 / 600 / 588 / 575 | 38.713 | FALLAN |
| variante_2 | 6 | 127 | concentrada | 3439 | 127 | 216 / 763 / 697 / 600 / 588 / 575 | 41.663 | FALLAN |
