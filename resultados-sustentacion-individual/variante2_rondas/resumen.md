# Variante 2 — T rondas con fallas (versión 1.7.0)

Cuotas: uniforme ⌊B/T⌋; concentrada ⌊B(T−t+1)/(T(T+1)/2)⌋; lo no gastado pasa a la ronda siguiente. Tiempo = mediana de las repeticiones de la simulación completa, sin traza.

| Caso | T | B total | Política | Utilidad total | Gastado | Utilidad por ronda | Tiempo (ms) | Restricciones |
|---|---|---|---|---|---|---|---|---|
| variante_2 | 6 | 127 | uniforme | 3981 | 126 | 681 / 687 / 676 / 677 / 618 / 642 | 83.751 | OK |
| variante_2 | 6 | 127 | concentrada | 3919 | 126 | 1068 / 932 / 751 / 584 / 379 / 205 | 83.595 | OK |
