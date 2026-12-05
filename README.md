# Proyecto Análisis de Algoritmos 2026-2 — Subproyecto 2 (Grupo 2)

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

Cada opción toma de `casos/` (y sus subcarpetas) los archivos que traen los datos de esa opción y escribe en `resultados/<opción>/`. Luego abrir `resultados/<opción>/resumen.md` y `resultados/<opción>/<caso>/traza.md`.

**Entradas de la segunda entrega.** Están en `casos/segunda_entrega/` (`variante_1.json`, `variante_2.json`, `variante_3.json`, formato de la profesora). Para la entrada más grande de la sustentación, con la misma estructura, basta con pasar la carpeta o el archivo:

```bash
python src/menu.py --opcion 5 ruta/a/la/carpeta_nueva        # o: python src/menu.py --opcion 3 ruta/variante_2.json
```

Para ensayar antes con entradas grandes de esa misma estructura: `python src/generar_entrada_grande.py -n 50 -o casos/sinteticas/n50`.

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
| Regenerar gráficas y tablas del informe (opcional) | `pip install -r requirements.txt`, luego `python Informe/code/experimentos.py`, `python Informe/code/experimentos_variantes.py` y `python Informe/code/generar_graficos_tex.py` |

En Windows, si `python` no se reconoce, usar `py`. Para agregar un caso basta con copiar su `.json` a `casos/` y volver a ejecutar; no hay que editar código.
`matplotlib` (`requirements.txt`) es únicamente para las gráficas del informe.

## Dónde está cada cosa

| Qué busco | Dónde |
|---|---|
| Reglas del proyecto y observaciones de la evaluación | [AGENTS.md](AGENTS.md), [docs/observaciones_entrega1.md](docs/observaciones_entrega1.md) |
| Manual técnico (algoritmos, código, formatos, limitaciones) | [docs/manual_tecnico.md](docs/manual_tecnico.md) |
| Informe teórico (LaTeX y PDF) | [Informe/main.pdf](Informe/main.pdf), fuentes en `Informe/tex/` (variantes en `tex/variantes.tex`) |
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
| 2 · Costos (`variante_1.json`, W = 12) | Enumeración parcial y voraz modificado: {N01, N02, N05, N08}, costo 12, f = 12 = óptimo (cubre los 12 elementos). |
| 3 · Rondas (`variante_2.json`, T = 3, B = 15 total, fallas fijadas) | Uniforme 30 + 143 + 171 = **344**; concentrada 30 + 220 + 0 = 250 (se queda sin presupuesto cuando vuelve N10, el nodo más valioso). |
| 4 · Grafo (`variante_3.json`) | Aditivo (B = 8, γ = 1): U = **118**, óptimo. Competencia (B = 2, γ = 1): voraz por ganancia total 16 (N10 = 2); heurística **18** = óptimo (N09 = 2). |

**Caso de la primera entrega** (`casos/entrada_G2_red_15_nodos.json`; coeficientes, rondas, presupuesto por nodo y grafo recibidos; **categorías y costos sintéticos**, semilla 2026; `q`, `γ` y `h` son decisiones del equipo):

| Opción | Resultado |
|---|---|
| 1 · Base | Voraz: N03, N10, N08, N09, N01 con f(A) = 20; óptimo por programación dinámica f* = 20. Reparto de B = 30: N03=5, N10=8, N08=6, N09=6, N01=5 (utilidad 98.67). |
| 2 · Costos (L = 20) | Voraz modificado f = 19, enumeración parcial f = 20, óptimo f* = 20. |
| 3 · Rondas (T = 3, B = 30 × 3, q = 0.1) | Uniforme 288.14, concentrada 148.69 en la simulación trazada; en 200 simulaciones gana la uniforme las 200 veces. |
| 4 · Grafo | Aditivo: U = 109.17, óptimo. Competencia: ignorar la competencia 86.22; voraz consciente y heurística 86.31 = óptimo. |

Todas las restricciones se cumplen. Los exactos de referencia (programación dinámica, ramificación y poda) son **exponenciales en el peor caso**; tienen límites (2·10⁶ subproblemas o nodos, 30 s) y, si los superan, la salida lo indica y el resultado heurístico se entrega igual.

## Estructura

```
VERSION  README.md  AGENTS.md  CLAUDE.md  requirements.txt
casos/        entradas .json (segunda_entrega/: las tres entradas de las variantes)
src/          menu.py, ejecutar_casos.py (base), variante1_costos.py, variante2_rondas.py, variante3_grafo.py,
              instancias.py (formatos de las variantes), entrada.py, solucion.py, utilidades.py, verificacion.py,
              comun.py, generar_categorias.py, generar_costos.py, generar_entrada_grande.py
pruebas/      probar_exacto.py, probar_variantes.py
resultados/   base/, variante1_costos/, variante2_rondas/, variante3_grafo/ (generados por menu.py)
docs/         manual_tecnico.md, observaciones_entrega1.md
Informe/      informe LaTeX, code/ (algoritmos del informe, experimentos y generador de tablas)
```

## Consistencia de versión

Informe, código, manual y resultados corresponden a la versión de `VERSION`; cada `salida.json`, `traza.*` y `resumen.md` la incluye. Al cambiar el código o los casos, se actualiza `VERSION` y se regeneran los resultados con `python src/menu.py --opcion 5`.
