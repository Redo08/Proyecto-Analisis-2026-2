# Proyecto Análisis de Algoritmos 2026-B — Subproyecto 2 (Grupo 2)

**Reparto de presupuesto y selección de participantes** en una red de aprendizaje colaborativo: solución base y sus tres variantes.
Universidad de Caldas · Análisis y Diseño de Algoritmos · Proyecto Semestral 2026-B.

> **Antes de modificar algo** (personas o agentes de IA): leer [AGENTS.md](AGENTS.md). Ahí están las decisiones de modelado y las reglas que salen de la evaluación de la primera entrega ([docs/observaciones_entrega1.md](docs/observaciones_entrega1.md)).

## Ejecutar

Requisito: **Python 3.10 o superior**. No hay que instalar nada: la ejecución de casos solo usa la biblioteca estándar.

```bash
git clone https://github.com/Redo08/Proyecto-Analisis-2026-2.git
cd Proyecto-Analisis-2026-2
python src/menu.py                      # menú interactivo
```

```
  1. Solución base (selección voraz + reparto voraz)
  2. Variante 1: costos de participación (Khuller et al., 1999)
  3. Variante 2: T rondas con fallas (uniforme vs. concentrada)
  4. Variante 3: nodos relacionados (aditivo y competencia)
  5. Ejecutar todo (1 a 4)
  0. Salir
```

Cada opción toma de `casos/` (y sus subcarpetas) los archivos que traen los datos de esa opción y escribe en `resultados/<opción>/`:

- **Consola:** una línea por caso con la solución (conjunto elegido o reparto), su valor, el tiempo y si se cumplen las restricciones (lista para el pantallazo).
- **`resultados/ejecucion.log`:** historial de todas las ejecuciones: fecha, comando, versión, plataforma y las mismas líneas de la consola.
- **`resultados/<opción>/resumen.md` y `resumen.csv`:** tabla con un renglón por caso (o por política / método).
- **`resultados/<opción>/<caso>/`:** `salida.json` (resultado, tiempos y verificación), `traza.json` y `traza.md` (paso a paso).

Un archivo con error o mal formado se informa en consola y en el log, y no detiene a los demás casos.

### Casos de control (un comando cada uno)

| Caso | Comando | Resultado esperado |
|---|---|---|
| Solución base | `python src/menu.py --opcion 1 casos/entrada_G2_red_15_nodos.json` | A = {N03, N10, N08, N09, N01}, f = 20 = óptimo; utilidad 98.6717 |
| Variante 1 (costos) | `python src/menu.py --opcion 2 casos/segunda_entrega/variante_1.json` | voraz modificado {N01, N08, N05, N02}, f = 12 = óptimo, costo 12 ≤ W = 12 |
| Variante 2 (rondas) | `python src/menu.py --opcion 3 casos/segunda_entrega/variante_2.json` | uniforme 344 (30 + 143 + 171); concentrada 298 (30 + 178 + 90) |
| Variante 3 (grafo) | `python src/menu.py --opcion 4 casos/segunda_entrega/variante_3.json` | aditivo U = 118 (óptimo); competencia: voraz 16, heurística 18 = óptimo |
| Control de la guía (V3, competencia) | `python src/menu.py --opcion 4 casos/controles/control_v3_competencia.json` | voraz (2, 0) con U = 7; óptimo (0, 2) con U = 9; heurística 9 |
| Todo junto | `python src/menu.py --opcion 5` | todos los anteriores; código de salida 0 |

Semillas fijas: no hay azar en los casos de control (las fallas de la Variante 2 vienen fijadas en la entrada).

**Entradas de la segunda entrega.** Están en `casos/segunda_entrega/` (`variante_1.json`, `variante_2.json`, `variante_3.json`, formato de la profesora). Para la entrada más grande de la sustentación, con la misma estructura, basta con pasar la carpeta o el archivo:

```bash
python src/menu.py --opcion 5 ruta/a/la/carpeta_nueva        # o: python src/menu.py --opcion 3 ruta/variante_2.json
```

Para ensayar antes con entradas grandes (base y variantes): `python src/generar_entrada_grande.py -n 200 --compleja --sufijo -o entradas_grandes/n200` (`--solo base 1 2 3` elige cuáles).

| Quiero... | Comando |
|---|---|
| Ejecutar una opción sin menú | `python src/menu.py --opcion 2` (código de salida 0 si todas las restricciones se cumplen) |
| Ejecutar todo sin menú | `python src/menu.py --opcion 5` |
| Un solo caso / otra carpeta / más repeticiones | `python src/menu.py --opcion 1 casos/otro.json -o mis_resultados -r 10` |
| Cada parte por separado | `python src/ejecutar_casos.py`, `python src/variante1_costos.py`, `python src/variante2_rondas.py --q 0.3 --simulaciones 500`, `python src/variante3_grafo.py` |
| Cambiar la función de utilidad (log, sqrt, saturacion, potencia) | `python src/ejecutar_casos.py --utilidad saturacion` (o la clave `funcion_utilidad` del JSON; ver manual §2.2) |
| Cambiar `q`, `γ`, `h` o el número de simulaciones | clave `parametros_variantes` del JSON (manual §4) |
| Generar entradas grandes con la estructura de la segunda entrega | `python src/generar_entrada_grande.py -n 80 -o mis_entradas` |
| Agregar categorías o costos a un caso que no los trae | `python src/generar_categorias.py caso.json -o caso2.json` y `python src/generar_costos.py caso2.json -o caso3.json` |
| Probar los exactos y las variantes | `python pruebas/probar_exacto.py` y `python pruebas/probar_variantes.py` |
| Preparar la sustentación | ver [docs/guia_sustentacion.md](docs/guia_sustentacion.md) |
| Regenerar gráficas y tablas del informe (opcional) | `pip install -r requirements.txt`, luego `python Informe/code/experimentos.py`, `python Informe/code/experimentos_variantes.py` y `python Informe/code/generar_graficos_tex.py` |

En Windows, si `python` no se reconoce, usar `py`. Para agregar un caso basta con copiar su `.json` a `casos/` y volver a ejecutar; no hay que editar código.
`matplotlib` (`requirements.txt`) es únicamente para las gráficas del informe.

## Dónde está cada cosa

| Qué busco | Dónde |
|---|---|
| Reglas del proyecto y observaciones de la evaluación | [AGENTS.md](AGENTS.md), [docs/observaciones_entrega1.md](docs/observaciones_entrega1.md) |
| Manual técnico (algoritmos, código, formatos, limitaciones) | [docs/manual_tecnico.md](docs/manual_tecnico.md) |
| Informe teórico (LaTeX y PDF) | [Informe/main.pdf](Informe/main.pdf), fuentes en `Informe/tex/` (variantes en `tex/variantes.tex`). Compilar en `Informe/`: `pdflatex main`, `biber main`, `pdflatex main` dos veces |
| Casos de entrada | [casos/](casos/) |
| Resúmenes de resultados | `resultados/base/resumen.md`, `resultados/variante1_costos/resumen.md`, `resultados/variante2_rondas/resumen.md`, `resultados/variante3_grafo/resumen.md` |
| Salida, tiempo y verificación de un caso | `resultados/<opción>/<caso>/salida.json` |
| Traza legible paso a paso | `resultados/<opción>/<caso>/traza.md` (misma información en `traza.json`) |
| Código | [src/](src/): `menu.py`, `ejecutar_casos.py`, `variante1_costos.py`, `variante2_rondas.py`, `variante3_grafo.py` |
| Pruebas | [pruebas/](pruebas/) |
| Experimentos del informe | [Informe/code/](Informe/code/) |

## Resultados

**Entradas de la segunda entrega** (`casos/segunda_entrega/`, todos los datos vienen en la entrada):

| Opción | Resultado |
|---|---|
| 2 · Costos (`variante_1.json`, W = 12) | Solución entregada, **voraz modificado** (mejor entre el voraz por razón y el mejor nodo individual, garantía ½(1 − 1/e)): {N01, N08, N05, N02}, costo 12, **f = 12** = óptimo (cubre los 12 elementos). La enumeración parcial (complemento, garantía 1 − 1/e) da lo mismo. |
| 3 · Rondas (`variante_2.json`, T = 3, B = 15 total, fallas fijadas) | Cuotas de la guía: uniforme ⌊B/T⌋ = 5, 5, 5; concentrada proporcional a T − t + 1 = 7, 5, 2; lo no gastado pasa a la ronda siguiente. Uniforme 30 + 143 + 171 = **344**; concentrada 30 + 178 + 90 = **298** (llega con solo 2 unidades a la ronda 3, cuando vuelve N10, el nodo más valioso). |
| 4 · Grafo (`variante_3.json`) | Aditivo (B = 8, γ = 1): U = **118**, óptimo. Competencia (B = 2, γ = 1): voraz por ganancia total 16 (N10 = 2); heurística **18** = óptimo (N09 = 2). |
| 4 · Control de la guía (`casos/controles/control_v3_competencia.json`) | Voraz **(2, 0) con U = 7**; óptimo **(0, 2) con U = 9**; la heurística llega a **9**. |

**Caso de la solución base** (`casos/entrada_G2_red_15_nodos.json`; coeficientes recibidos; **`cubre` sintético**, semilla 2026):

| Opción | Resultado |
|---|---|
| 1 · Base | Voraz: N03, N10, N08, N09, N01 con f(A) = 20; óptimo por programación dinámica f* = 20. Reparto de B = 30: N03=5, N10=8, N08=6, N09=6, N01=5 (utilidad 98.67). |

Todas las restricciones se cumplen. Los exactos de referencia (programación dinámica, ramificación y poda) son **exponenciales en el peor caso**; tienen límites (2·10⁶ subproblemas o nodos, 30 s) y, si los superan, la salida lo indica y el resultado heurístico se entrega igual.

## Estructura

```
VERSION  README.md  AGENTS.md  CLAUDE.md  requirements.txt
casos/        entradas .json (segunda_entrega/: las tres entradas de las variantes; controles/: control V3 de la guía)
src/          menu.py, ejecutar_casos.py (base), variante1_costos.py, variante2_rondas.py, variante3_grafo.py,
              instancias.py (formatos de las variantes), entrada.py, solucion.py, utilidades.py, verificacion.py,
              comun.py, generar_categorias.py, generar_costos.py, generar_entrada_grande.py
pruebas/      probar_exacto.py, probar_variantes.py
resultados/   ejecucion.log, base/, variante1_costos/, variante2_rondas/, variante3_grafo/ (generados por menu.py)
docs/         manual_tecnico.md, guia_sustentacion.md, observaciones_entrega1.md
Informe/      informe LaTeX, code/ (algoritmos del informe, experimentos y generador de tablas)
```

## Consistencia de versión

Informe, código, manual y resultados corresponden a la versión de `VERSION`; cada `salida.json`, `traza.*` y `resumen.md` la incluye. Al cambiar el código o los casos, se actualiza `VERSION` y se regeneran los resultados con `python src/menu.py --opcion 5`.
