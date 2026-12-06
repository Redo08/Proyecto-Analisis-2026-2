# Variante 2 — T rondas con fallas (versión 1.7.0)

Cuotas: uniforme ⌊B/T⌋; concentrada ⌊B(T−t+1)/(T(T+1)/2)⌋; lo no gastado pasa a la ronda siguiente. Tiempo = mediana de las repeticiones de la simulación completa, sin traza.

| Caso | T | B total | Política | Utilidad total | Gastado | Utilidad por ronda | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|---|---|
| variante_2 | 3 | 15 | uniforme | 344 | 15 | 30 / 143 / 171 | 0.041 | OK |
| variante_2 | 3 | 15 | concentrada | 298 | 14 | 30 / 178 / 90 | 0.034 | OK |
