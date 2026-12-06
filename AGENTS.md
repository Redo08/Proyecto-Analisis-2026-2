# Guía para agentes y colaboradores

Este archivo resume el contexto, las decisiones fijas y las observaciones de la evaluación. **Léelo completo antes de cambiar código, informe, manual o resultados.** Todo el proyecto se escribe en español.

## 1. Qué es este repositorio

Subproyecto 2 (G2 · Red) del Proyecto Semestral 2026-B de Análisis y Diseño de Algoritmos, Universidad de Caldas. Contiene la solución **base** de dos problemas y las **tres variantes** (§4). Solución base:

| Parte | Problema | Algoritmo | Dificultad |
|---|---|---|---|
| 2 · Selección (`Sel-Sub`) | Elegir `k` de `N` nodos que maximicen `f(A)` monótona y submodular | Voraz por ganancia marginal (aprox. `1 − 1/e`), que entrega el resultado; óptimo exacto por **programación dinámica** `OPT(i, j, C)` como referencia | **NP-difícil** (reducción desde Cobertura Máxima) |
| 1 · Reparto (`Rep-Pres`) | Repartir `B` unidades enteras entre los elegidos maximizando `Σ u_i(x_i)`, `u_i` creciente y cóncava | Voraz con montículo, **exacto** (prueba por intercambio) | Voraz pseudo-polinomial; problema en P (ver §3.2) |

Orden de ejecución por caso: primero la selección (usa solo `cubre`), después el reparto entre los elegidos (usa solo `coeficiente_utilidad`).

- Ejecutar: `python src/menu.py` (menú: 1 base, 2-4 variantes, 5 todo) o `python src/menu.py --opcion N`; solo biblioteca estándar, Python ≥ 3.10. La base sola: `python src/ejecutar_casos.py`.
- Documentos: `README.md`, `docs/manual_tecnico.md`, `Informe/` (fuentes en `Informe/tex/`, PDF en `Informe/main.pdf`).
- Observaciones textuales de la evaluación: `docs/observaciones_entrega1.md`.

## 2. Decisiones de modelado (no cambiarlas sin acordarlo con el equipo)

1. **Utilidad conjunta `f`.** `f(A) = |∪_{j∈A} S_j|` (cobertura de categorías). Es la **función adoptada por el equipo** para los casos recibidos: el enunciado no da una fórmula oficial. Escribirlo siempre así: "función adoptada / decisión de modelado", **nunca** como "la fórmula del enunciado" o "la función oficial".
2. **Categorías sintéticas.** La entrada base recibida no traía categorías; se generan con `src/generar_categorias.py` (semilla 2026) en la clave `cubre` (mismo nombre que en la segunda entrega) y el origen queda anotado en `_origen_categorias`. Declararlo en cada documento que muestre resultados. El JSON base (`casos/entrada_G2_red_15_nodos.json`) lleva **solo** los campos de la solución base.
3. **Utilidad individual.** `u_i(x) = w_i ln(1 + x)` por defecto, con `w_i = coeficiente_utilidad`; otras opciones en `src/utilidades.py`. También es decisión del equipo.
4. **Campos ignorados en la solución base:** `grafo`/`peso_influencia`, `numero_rondas`, `presupuesto_total_nodo`, `costo_participacion`, `presupuesto_participacion_L`. Son **activos solo en las variantes** (V1 costos y `L`; V2 rondas y presupuesto total; V3 grafo).
5. **Desempates:** siempre el nodo de menor índice (orden del archivo).
6. **Costos sintéticos.** El caso recibido no trae costos de participación; se generan con `src/generar_costos.py` (semilla 2026, enteros en [1, 5], `L = round(k · costo promedio)`) y el origen queda en `_origen_costos`. Declararlo igual que las categorías.
7. **Parámetros de las variantes** (`parametros_variantes`, valores por defecto en `src/entrada.py: PARAMETROS_VARIANTES`): `q = 0.1`, 200 simulaciones desde la semilla 2026, `γ_aditivo = 0.5` con `h = ln(1+x)`, `γ_competencia = 0.3`. Son decisiones del equipo, no datos del enunciado.

## 3. Reglas que salen de la evaluación de la primera entrega

### 3.1 Formalización y reducción (informe)
- Mantener separadas las dos partes: cada una con tamaño de la entrada, entrada, salida, objetivo y restricciones. El objetivo del reparto no se mezcla con la selección.
- La reducción va **desde** Cobertura Máxima **hacia** `Sel-Sub`. Conservar: versión de decisión con umbral `t`, construcción de la instancia y su representación, tamaño de la construcción en función de la entrada original y el caso trivial `k ≥ m`.
- Las dos direcciones de la equivalencia (⇒ y ⇐) se demuestran **por separado**, recuperando una solución de origen desde una de destino y viceversa. Un ejemplo nunca reemplaza la prueba.
- La NP-dureza se concluye para el **componente correcto** (la selección, como familia general de instancias), distinguiéndola del caso concreto ejecutado y del reparto, que es más fácil.

### 3.2 Representación de `B` (observación de la evaluación; ya corregida)
La evaluación señaló que se decía "`Rep-Pres` está en P" y a la vez "el voraz es pseudo-polinomial con `B` binario" sin precisar la representación. Regla vigente, y debe ser coherente en informe, manual y README:
- `B` se codifica en **binario**.
- El **voraz con montículo es pseudo-polinomial**: `O(N + B log N)`, polinomial en `N` y en el *valor* de `B`.
- **`Rep-Pres` está en P** por el **método del umbral** (informe, §4.1.4, Observación "Representación de B"), que es polinomial en `log B`. No se implementa porque `B` es moderado.
- Nunca escribir "el voraz es polinomial" ni "se resuelve en tiempo polinomial" a secas. Decir "polinomial en el valor de `B`" o "pseudo-polinomial".

### 3.3 Algoritmos (código)
- **Reparto:** usa siempre la siguiente ganancia marginal disponible, actualiza la prioridad en el montículo y respeta `B` y **todo tope que se declare** (si una variante agrega topes por nodo, el voraz y la verificación deben respetarlos). La justificación de optimalidad usa la concavidad. Las pruebas realizadas se documentan aparte de la justificación teórica.
- **Selección:** debe corresponder exactamente a la `f` y a las restricciones declaradas. Distinguir siempre el **exacto de referencia** (programación dinámica, `seleccion_exacta_pd`, con límite de `2·10⁶` subproblemas) del **aproximado** (voraz).
- **Programación dinámica (desde la versión 1.2.0).** Subproblema `OPT(i, j, C)`: próximo nodo `i`, `j` nodos por elegir, `C` categorías ya cubiertas (máscara de bits). Funciona porque `f` es la cobertura: el futuro solo depende de `C`. **Si cambia `f`, hay que revisar la definición del subproblema** (con otra `f` el estado puede necesitar otra información). Costo `Θ(σ + P·⌈|U|/w⌉)` (`σ = Σ|S_j| ≤ N·s`) con `(N−k+1)k ≤ P ≤ mín(N·k·2^|U|, k·C(N,k))`. La búsqueda exhaustiva queda como línea base teórica, como oráculo en `pruebas/probar_exacto.py` y para verificar la cota `1 − 1/e` en instancias pequeñas en los experimentos del informe (el enunciado pide fuerza bruta); no se usa en `src/`.
- `src/solucion.py` (`seleccion_exacta_pd`) e `Informe/code/algoritmos.py` (`seleccion_exacta`) deben dar el mismo valor y el mismo grupo (desempate: incluir el nodo, `>=`); la verificación de cada caso lo comprueba.
- **La garantía `1 − 1/e` solo vale con restricción de cardinalidad (`|A| ≤ k`).** No trasladarla a restricciones de costos o presupuesto. Para la variante con costos, citar la versión de *budgeted maximum coverage* (Khuller, Moss y Naor, 1999).
- Cualquier exacto (búsqueda exhaustiva, programación dinámica, backtracking) es **exponencial en el peor caso**, porque la selección es NP-difícil. La programación dinámica es polinomial en `N` solo si `|U|` es fijo; no escribir que "resuelve" la limitación ni que es polinomial a secas.

### 3.3b Qué va en el informe
- El informe contiene el problema, su análisis (formalización, NP-dureza, algoritmos, demostraciones, funciones de eficiencia), la validación experimental y las variantes. **No** habla del programa: nada de menú, módulos, nombres de archivos o carpetas, scripts, límites de ejecución, pruebas automáticas ni la sustentación. Tampoco lleva tablas de correspondencia pseudocódigo–Python ni anexo de código: eso está en el manual técnico (§3.12). Las instancias del curso se llaman "instancia de prueba".

### 3.4 README, dependencias y manual
- El README identifica el trabajo y da pasos de entorno, ejecución y ubicación de artefactos, de modo que se sigan **sin editar la lógica**.
- Dependencias: los casos usan solo la biblioteca estándar (declararlo). `requirements.txt` solo para las gráficas del informe (`matplotlib`).
- El manual técnico identifica módulos y responsabilidades, explica el flujo real y los algoritmos de **ambas** partes, los campos de entrada, el significado de las salidas y los pasos concretos de ejecución, y siempre **en correspondencia con el código actual**.
- En el manual se separan los supuestos de modelado, los límites operativos y las garantías (del exacto y de la heurística). Las limitaciones se declaran como limitaciones, no como resultados demostrados.

### 3.5 Evidencia por caso (`resultados/<opción>/<caso>/`)
Cada caso de la profesora debe tener, en `traza.md` y `salida.json`:
- **Resultados identificados:** relación entre entrada, selección y objetivos de las dos partes.
- **Tiempo** numérico con unidad, asociado al caso, y explicación del cronometraje: mediana de `-r` repeticiones con `time.perf_counter`, solo selección + reparto, sin traza ni verificación, y plataforma registrada.
- **Orden y decisiones de la selección**, vinculadas al método, no solo el conjunto final.
- **Ganancias marginales por nodo y por paso**, y `f(A)` acumulada para contrastar con las decisiones.
- **Asignación del presupuesto paso a paso** con su acumulado, el reparto final y las ganancias que la justifican.
- **Verificaciones calculadas** (no afirmaciones genéricas): cupo, nodos distintos y válidos, `Σx = B`, `x_i` enteros ≥ 0 y cualquier restricción que el modelo declare activa.

### 3.6 Versiones y resultados guardados
- Informe, código, manual y resultados corresponden a la versión de `VERSION`, que se estampa en cada salida (la portada del informe la lee del mismo archivo al compilar).
- **No mezclar resultados guardados con resultados nuevos.** Si cambia el código o los casos: subir `VERSION`, regenerar `resultados/` con `python src/menu.py --opcion 5` en la máquina del equipo, regenerar las tablas del informe (`experimentos.py`, `experimentos_variantes.py` y `generar_graficos_tex.py`; **no** editar a mano `Informe/tex/graficos.tex`) y recompilar `Informe/main.pdf`. Para pruebas locales, usar otra carpeta (`-o otra_carpeta`) y no tocar `resultados/`.
- No versionar archivos auxiliares de LaTeX (ver `.gitignore`).

## 4. Variantes (versión 1.7.0)

| Opción | Módulo | Qué se entrega | Garantía / tipo | Referencia de comparación |
|---|---|---|---|---|
| 2 · costos | `src/variante1_costos.py` | **voraz modificado** (mejor entre voraz por razón y mejor nodo individual), como pide la guía; reparto base solo en el formato de la primera entrega | `½(1 − 1/e)` (Khuller, Moss y Naor 1999) | PD `OPT(i, b, C)`; si supera su límite, ramificación y poda |
| | | enumeración parcial (complemento, límite 20 s) | `1 − 1/e` (Khuller et al.; Sviridenko 2004) | |
| 3 · rondas | `src/variante2_rondas.py` | las dos políticas de la guía para gastar el `B` **total**: cuota uniforme `⌊B/T⌋` y concentrada `⌊B(T−t+1)/(T(T+1)/2)⌋`, con arrastre de lo no gastado | reparto de cada ronda óptimo (Lema de topes); costo `O(T(Nkτ + N + B log N))` (cota de la guía) | fallas fijadas: resultado único; aleatorias: números aleatorios comunes |
| 4 · grafo aditivo | `src/variante3_grafo.py` | voraz con topes sobre `v_j = u_j + γ π_j h` | exacto (separabilidad) | programación dinámica (mochila acotada) |
| 4 · grafo competencia | `src/variante3_grafo.py` | heurística = búsqueda local con movimientos de bloque desde varios arranques (voraz consciente, voraz que ignora, todo en uno de los 10 nodos más valiosos) | **sin garantía** (contraejemplos demostrados) | ramificación y poda |

**Entradas.** Hay dos formatos y `src/instancias.py` reconoce cuál tiene cada archivo:
- **Segunda entrega** (`casos/segunda_entrega/variante_{1,2,3}.json`, formato de la profesora; la entrada grande de la sustentación tendrá esta estructura). Usa `cubre` (no `categorias`), utilidades en **tabla** (`utilidad[x] = u(x)`), `W` en V1, `B` **total** de las `T` rondas y fallas fijadas en V2, y en V3 dos entradas (`aditivo`, `competencia`) con grafo **sin pesos** (`p_ij = 1`, la fórmula del enunciado), `gamma`, tabla `h` y `presupuesto_total_nodo` como tope por nodo. Participan todos los nodos. Resultados verificados a mano: V1 f = 12; V2 uniforme 344, concentrada 298; V3 aditivo 118, competencia voraz 16 / óptimo 18; control de la guía (V3) voraz (2, 0) = 7, óptimo y heurística (0, 2) = 9. Están en `pruebas/probar_variantes.py`: si cambian, algo se rompió.
- **Primera entrega** (formato antiguo con todos los campos; ejemplo en `pruebas/datos/entrada_primera_entrega_completa.json`): se sigue aceptando (costos y categorías sintéticos, `B` total = `B` por ronda × `T`, grafo con `peso_influencia`). El caso base de `casos/` ya no trae esos campos, así que las variantes se ejecutan solo con `casos/segunda_entrega/`.
- No cambiar el modelo de la Variante 2 sin leer `casos/segunda_entrega/LEEME.md`: "lo que una ronda no gasta pasa a la siguiente" y "el reparto de cada ronda usa solo los nodos elegidos".
- Para ensayar entradas grandes: `python src/generar_entrada_grande.py -n 50 -o <carpeta>`.

**La guía de la segunda entrega manda** (resumen en `docs/guia_sustentacion.md`): entregar el voraz modificado en V1, las cuotas `⌊B/T⌋` y proporcional a `T − t + 1` en V2 con la cota `O(T(Nkτ + N + B log N))`, y reproducir el control de V3 (`casos/controles/control_v3_competencia.json`). "El total, el subconjunto y la duración deben ser los de la guía; cambiar el desempate para forzar el número no cuenta."

Reglas:
- **Salidas para la sustentación.** Cada caso imprime una línea con solución, valor, tiempo y restricciones, que también queda en `resultados/ejecucion.log` (historial) y en `resumen.csv`. Un caso con error no detiene a los demás. Si se agrega una métrica, agregarla en esa línea, en `salida.json` y en el resumen.
- **Cotas con costos.** Para el voraz modificado escribir solo `½(1 − 1/e)`, que el informe demuestra. Khuller et al. enunciaron `1 − 1/√e`, pero esa prueba tenía un vacío (Tang et al., 2021); no usar esa cifra como garantía. La enumeración parcial sí tiene `1 − 1/e`.
- **Variante 2.** No decir que una política "es mejor" en general: depende de `q` y de la relación entre `P_i`, `B` y `k` (ver informe §7). La utilidad puede crecer con `q` en instancias donde la política uniforme deja presupuesto de ronda sin usar; está explicado en el informe.
- **Variante 3.** Nunca afirmar que el voraz es óptimo en el caso de competencia (ni el que calcula la ganancia total), ni dar una garantía para la heurística. Con la entrada sin pesos, decir que las fórmulas son exactamente las del enunciado; los pesos `p_ij` son solo una generalización para entradas que los traigan.
- Los exactos de las variantes (PD con `L`, ramificaciones y podas) son referencias exponenciales o pseudo-polinomiales, con límite de `2·10⁶` y 30 s.
- La versión perezosa de `voraz_razon` (sin traza) debe tomar las mismas decisiones que la directa; las pruebas lo comprueban.
- Pruebas: `python pruebas/probar_variantes.py` (incluye el contraejemplo del informe).

**Siguiente fase acordada:** interfaz visual (React) que muestre gráficos, el reparto, las métricas, los logs y la simulación paso a paso. Debe leer las salidas de `resultados/<opción>/<caso>/` (`salida.json`, `traza.json`) en lugar de reimplementar los algoritmos.

## 5. Antes de dar por terminado un cambio

- [ ] `python src/ejecutar_casos.py -o <carpeta_de_prueba>` termina con código 0.
- [ ] `python pruebas/probar_exacto.py` y `python pruebas/probar_variantes.py` terminan con código 0.
- [ ] `python src/menu.py --opcion 5 -o <carpeta_de_prueba>` termina con código 0.
- [ ] Informe, manual y README dicen lo mismo, en especial sobre §2 y §3.2.
- [ ] Si cambió algo entregable: `VERSION` actualizado, `resultados/` regenerado y PDF recompilado.
