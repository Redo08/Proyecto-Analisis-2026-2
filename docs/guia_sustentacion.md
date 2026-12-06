# Guía para la sustentación (versión 1.7.0)

Comandos exactos para la etapa grupal y, para la etapa individual, dónde tocar el código según el cambio que pidan. Todo se corre desde la raíz del repositorio. Si `python` no se reconoce en Windows, usar `py`.

## 0. Antes de empezar (5 minutos)

```bash
python --version                         # 3.10 o superior; no hay dependencias para correr los casos
python pruebas/probar_exacto.py          # 320 de 320
python pruebas/probar_variantes.py       # 3444 de 3444
python src/menu.py --opcion 5            # casos de control; termina con "restricciones: OK" en todo
```

Resultados esperados de los casos de control (también en el README):

| Caso | Resultado |
|---|---|
| Base (`casos/entrada_G2_red_15_nodos.json`) | A = {N03, N10, N08, N09, N01}, f = 20 = óptimo; reparto N03=5, N10=8, N08=6, N09=6, N01=5; utilidad 98.6717 |
| V1 (`variante_1.json`, W = 12) | voraz modificado {N01, N08, N05, N02}, f = 12 = óptimo |
| V2 (`variante_2.json`) | uniforme 344 (30 / 143 / 171); concentrada 298 (30 / 178 / 90) |
| V3 (`variante_3.json`) | aditivo U = 118; competencia: voraz 16, heurística 18 = óptimo |
| Control V3 de la guía | voraz (2, 0) U = 7; óptimo y heurística (0, 2) U = 9 |

## 1. Etapa grupal: ejecutar con los datos de los evaluadores

1. Copiar los archivos que entreguen a una carpeta nueva, por ejemplo `datos_sustentacion/`. No hay que renombrarlos: el programa reconoce solo qué variante trae cada uno.
2. Ejecutar todo sobre esa carpeta, con una carpeta de salida propia para no mezclar con los resultados guardados:

   ```bash
   python src/menu.py --opcion 5 datos_sustentacion -o resultados_sustentacion
   ```

   O una variante a la vez (útil para un pantallazo por ejecución):

   ```bash
   python src/menu.py --opcion 2 datos_sustentacion/variante_1.json -o resultados_sustentacion
   python src/menu.py --opcion 3 datos_sustentacion/variante_2.json -o resultados_sustentacion
   python src/menu.py --opcion 4 datos_sustentacion/variante_3.json -o resultados_sustentacion
   ```

3. **Pantallazo:** cada caso imprime una línea con el comando arriba, la solución (conjunto o reparto), el valor, el tiempo y las restricciones. Es lo que pedían capturar el semestre pasado.
4. **Lo que se entrega ("mandar los logs y los resultados"):**
   - `resultados_sustentacion/ejecucion.log`: historial con fecha, comando, versión, plataforma y todas las líneas de la consola.
   - `resultados_sustentacion/<opción>/resumen.csv` (y `.md`): una fila por caso, lista para copiar a la tabla.
   - `resultados_sustentacion/<opción>/<caso>/traza.md`: el paso a paso si piden justificar un resultado.
5. Si un archivo trae un error de formato, la consola dice cuál y por qué, y los demás casos siguen. Los nombres de las claves están en el manual (§10.0). Si traen claves con otro nombre, el lugar para adaptarlas es `src/instancias.py` (`cargar_v1`, `cargar_v2`, `_v3_segunda`).

**Tiempos de referencia** (con entradas generadas por `src/generar_entrada_grande.py`):

| N | V1 | V2 | V3 |
|---|---|---|---|
| 10 a 60 | menos de 15 s | menos de 1 s | menos de 1 s |
| 100 | unos 40 s | menos de 1 s | menos de 1 s |
| 200 | unos 50 s | menos de 1 s | unos 35 s |

Lo que más tarda es el óptimo exacto de referencia (V1 y V3, se corta a los 30 s) y la enumeración parcial de la V1 (complemento, se corta a los 20 s). Las soluciones entregadas (voraz modificado, simulación de la V2, voraz aditivo y heurística) tardan de milisegundos a pocos segundos. Para ir más rápido: `-r 1` (una sola repetición de cada medición).

## 2. Etapa individual: dónde hacer cada cambio probable

El semestre pasado pidieron: (A) comparar contra una solución trivial con gap absoluto y relativo, (B) una métrica nueva integrada al flujo y (C) un archivo `.txt` con un formato exacto. En cada variante el flujo es el mismo:

```
ejecutar(rutas, ...)            # recorre los casos, imprime la línea con log(...) y escribe el resumen
  └─ ejecutar_caso(ruta, ...)   # carga, resuelve, mide, verifica y arma `salida` (dict -> salida.json)
```

Para mostrar un dato nuevo hay que tocar tres lugares: calcularlo en `ejecutar_caso`, guardarlo en `salida` y agregarlo a la línea `log(...)` y a la fila del resumen en `ejecutar`.

### Mapa rápido

| Variante | Solución que se reporta | Dónde se calcula | Línea de consola / resumen |
|---|---|---|---|
| Base | `A`, `f(A)`, reparto `x`, utilidad | `src/ejecutar_casos.py: ejecutar_caso` (`res`) | `ejecutar_casos.py: ejecutar` |
| V1 | voraz modificado `mod` (`A`, `f`, `costo`) | `src/variante1_costos.py: ejecutar_caso` | `variante1_costos.py: ejecutar` |
| V2 | por política: `utilidad_total`, rondas | `src/variante2_rondas.py: simular` y `ejecutar_caso` | `variante2_rondas.py: ejecutar` |
| V3 aditivo | `x`, `U` | `src/variante3_grafo.py: ejecutar_aditivo` | `variante3_grafo.py: ejecutar` |
| V3 competencia | `x_he` (heurística), `x_cv`, `x_ign`, exacto | `src/variante3_grafo.py: ejecutar_competencia` | `variante3_grafo.py: ejecutar` |

Utilidades comunes en `src/comun.py`: `log(texto)` (consola + historial), `escribir_resumen(...)` (md + csv), `ms(segundos)`, `conjunto_txt(lista)`, `reparto_txt(dict)`.

### (A) Gap contra una solución trivial

```
gap_absoluto = valor_algoritmo − valor_trivial        (problemas de maximizar: > 0 si el algoritmo mejora)
gap_relativo = 100 · (valor_algoritmo − valor_trivial) / valor_trivial    (si valor_trivial ≠ 0)
```

Ojo con el signo: el semestre pasado se minimizaba una pérdida; aquí se maximiza `f` o `U`, así que la resta va al revés. Soluciones triviales razonables (usar la que digan):

| Variante | Trivial sugerida | Cómo calcularla |
|---|---|---|
| Base / V1 | los primeros nodos del archivo que quepan (cupo `k` o presupuesto `W`) | recorrer `range(N)` y agregar mientras quepa; `f_cobertura(S, A)` |
| V2 | gastar todo en la primera ronda, o repartir por igual entre los elegidos | una política nueva en `cuotas` o un reparto propio en `simular` |
| V3 | reparto uniforme: una unidad por nodo en orden hasta agotar `B` (respetando topes) | vector `x`; `utilidad_aditiva_definicion` o `utilidad_competencia` |

Ejemplo para la V1, dentro de `ejecutar_caso` (después de calcular `mod`):

```python
trivial, gasto = [], 0
for j in range(len(S)):                       # primeros nodos del archivo que quepan en W
    if gasto + c[j] <= L:
        trivial.append(j)
        gasto += c[j]
f_triv = f_cobertura(S, trivial)
gap_abs = mod["f"] - f_triv
gap_rel = 100 * gap_abs / f_triv if f_triv else None
salida["gap"] = dict(trivial=ids(inst, trivial), f_trivial=f_triv, gap_absoluto=gap_abs, gap_relativo=gap_rel)
```

y en `ejecutar`, agregar `salida['gap']` a la línea de `log(...)` y a la fila del resumen.

### (B) Una métrica nueva

Ideas que encajan con el proyecto: porcentaje de cobertura `100 · f(A) / |U|`; porcentaje del presupuesto usado; cuántos nodos reciben presupuesto; concentración del reparto (participación del nodo que más recibe, `max x_i / Σ x_i`); en V2, utilidad por ronda o rondas sin gasto; en V3, cuántos pares de vecinos reciben presupuesto a la vez. Se calcula en `ejecutar_caso` y se muestra igual que el gap.

### (C) Exportar un `.txt` con formato exacto

Lo más simple es escribirlo al final de `ejecutar`, donde ya están todos los casos:

```python
with open(os.path.join(salida_dir, "resultados.txt"), "w", encoding="utf-8") as fh:
    fh.write("Encabezado exacto que pidan\n")
    for fila in lineas_txt:                    # armadas en el ciclo con f-strings: f"...={valor:.4f}..."
        fh.write(fila + "\n")
```

Respetar exactamente la nomenclatura, los decimales (`:.4f`) y las unidades (segundos: `t` ya está en segundos en `salida["tiempo"]`).

### (D) Cambiar un parámetro o una regla

| Cambio | Dónde |
|---|---|
| Cuotas de la V2 (otra política, otro redondeo) | `src/variante2_rondas.py: cuotas` (y `POLITICAS` si es una política nueva) |
| Desempate del voraz | selección: `src/solucion.py: seleccion_voraz_traza`; V1: `voraz_razon` y `_voraz_razon_rapido` (deben dar lo mismo; `python pruebas/probar_variantes.py` lo comprueba) |
| `γ`, `h`, `B` de la V3 | en el JSON (`parametros.gamma`, `h`, `presupuesto_ruido_B`) |
| Probabilidad de falla `q` (V2 con fallas aleatorias) | quitar `fallas` del JSON y usar `python src/variante2_rondas.py archivo.json --q 0.3` |
| Arranques de la heurística (V3) | `src/variante3_grafo.py: ARRANQUES_CONCENTRADOS` |

Después de cualquier cambio: `python pruebas/probar_variantes.py` y `python src/menu.py --opcion 5 -o otra_carpeta` para confirmar que lo demás sigue igual.

## 3. Uso de agentes de IA

La guía del semestre pasado permite usar agentes (Claude Code, Copilot, etc.) en la sustentación individual, pero **hay que declararlo al empezar** y explicar para qué se usó.
