# Manual técnico — Subproyecto 2, solución base y variantes (versión 1.7.0)

Contenido: 1. Problema · 2. Algoritmos · 3. Explicación del código · 4. Formato de entrada · 5. Formato de salida y traza · 6. Pasos de ejecución · 7. Verificación de restricciones · 8. Limitaciones · 9. Correspondencia con el informe · 10. Variantes y menú

## 1. Problema

Se tiene una red de `N` nodos. Hay dos decisiones:

1. **Selección (Parte 2).** Elegir un grupo `A` de `k` nodos entre `N` candidatos que maximice la utilidad conjunta `f(A)`. Es NP-difícil (el informe lo demuestra por reducción desde Cobertura Máxima, *Max-Coverage*). Se resuelve con un **voraz** de aproximación (es el resultado que se entrega) y se compara con el **óptimo exacto**, calculado por **programación dinámica** (§2.3).
2. **Reparto (Parte 1).** Repartir `B` unidades enteras de presupuesto de ruido entre los nodos de `A` para maximizar `Σ u_i(x_i)`, con `u_i` creciente y cóncava. Se resuelve de forma exacta con un voraz que es **pseudo-polinomial**: polinomial en `N` y en el *valor* de `B`. Con `B` en binario, el problema está en P por el método del umbral del informe (§4.1.4), que no se implementó porque `B` es moderado.

Las secciones 1 a 9 describen la **solución base**: un único `B` global, todos los nodos con el mismo costo de participación, una sola ejecución y sin relaciones entre nodos. Las tres variantes (costos de participación distintos, repetición en `T` rondas con fallas, nodos relacionados por un grafo) están en módulos aparte y se describen en la **sección 10**. Todo se ejecuta desde el menú `python src/menu.py`.

## 2. Algoritmos

### 2.1 Selección voraz (Algoritmo 3 del informe)

Cada nodo `j` tiene un conjunto `S_j` de **categorías de datos**. La utilidad conjunta es la cobertura:

```
f(A) = | ∪_{j ∈ A} S_j |      (cuántas categorías distintas cubre el grupo)
```

Ejemplo: con `S_1 = {a,b,c}` y `S_2 = {c,d}`, `f({1,2}) = 4`.

```
A ← ∅;  cubierto ← ∅
repetir k veces:
    para cada j ∉ A:  Δ_j = |S_j \ cubierto|           # categorías NUEVAS que aporta j
    agregar a A el j con mayor Δ_j                      # empate → menor índice
    cubierto ← cubierto ∪ S_j
```

`Δ_j` es la ganancia marginal `f(A ∪ {j}) − f(A)`. Se **recalcula en cada iteración**: un nodo con muchas categorías puede dejar de ser atractivo cuando las categorías que tenía ya están cubiertas por los nodos elegidos antes. Por eso la traza muestra, por iteración, las categorías nuevas del elegido y cómo cambió el `Δ` del mejor descartado.

Garantía: `f(A) ≥ (1 − 1/e) · f(óptimo)`, porque `f` es monótona y submodular.
Costo: `k·N` evaluaciones de `Δ`, cada una `O(s)` con `s = máx |S_j|` → **`O(k·N·s)`**.

### 2.2 Reparto voraz (Algoritmo 1 del informe)

La utilidad individual `u_i` es **configurable** (`src/utilidades.py`); `w_i` = `coeficiente_utilidad`. La ganancia marginal es `g_i(x) = u_i(x+1) − u_i(x)`. Todas las opciones cumplen lo que exige el problema (`u(0)=0`, creciente, cóncava):

| `tipo` | `u_i(x)` | Parámetro |
|---|---|---|
| `log` (por defecto) | `w_i·ln(1+x)` | — |
| `sqrt` | `w_i·(√(1+x) − 1)` | — |
| `saturacion` | `w_i·x/(1+x)` (tiende a `w_i`) | — |
| `potencia` | `w_i·((1+x)^p − 1)` | `exponente` p, `0 < p < 1` |

Se elige con la clave opcional `"funcion_utilidad": {"tipo": "saturacion"}` del JSON, o con `--utilidad saturacion` (y `--exponente 0.5` para `potencia`) en la línea de comandos, que tiene prioridad. Una función como `w_i/x` **no es válida**: es decreciente y no está definida en 0. Para otra función se agrega una entrada a `FUNCIONES` en `utilidades.py`; la validación rechaza tipos desconocidos y exponentes que rompan la concavidad.

```
x_i ← 0 para todo i;  H ← montículo de máximos con g_i(0)
repetir B veces:
    i ← extraer el máximo de H;  x_i ← x_i + 1;  insertar g_i(x_i)
```

Es **exacto** (teorema de optimalidad del informe). Costo `O(k + B·log k)` sobre los `k` nodos seleccionados (pseudo-polinomial en `B`).

### 2.3 Selección exacta por programación dinámica (Algoritmo 2 del informe)

Calcula el **óptimo** de la selección. No entrega el resultado del caso (eso lo hace el voraz): sirve de **referencia** para medir qué tan cerca queda el voraz y verificar la garantía `1 − 1/e`.

**Idea.** Para completar un grupo parcial no importa *qué* nodos se eligieron, sino *qué categorías* ya cubren. Dos grupos parciales distintos con la misma cobertura tienen el mismo futuro, así que comparten el subproblema:

```
OPT(i, j, C) = mejor cobertura posible si ya se cubre C, el próximo nodo por decidir es i
               y faltan j nodos por elegir

OPT(i, j, C) = |C|                                           si j = 0         (cupo lleno)
             = −∞                                            si N − i + 1 < j (no alcanzan los nodos)
             = máx( OPT(i+1, j−1, C ∪ S_i),  OPT(i+1, j, C) ) en otro caso    (incluir i / no incluirlo)

óptimo = OPT(1, k, ∅)
```

Cada subproblema `(i, j, C)` se resuelve una vez y se guarda en una tabla (**memorización**). `C` se representa como un entero de bits (un bit por categoría): la unión es un `|` y `|C|` es `C.bit_count()`. Después se **reconstruye** el grupo óptimo recorriendo los nodos y siguiendo, en cada uno, la rama que conserva el óptimo; en empate se incluye el nodo, así que `A*` es el óptimo de menores índices.

Ejemplo de subproblema repetido: con `S_1={1,2,3}`, `S_2={3,4}`, `S_3={1,4}`, `S_4={4,5,6}` y `k=3`, los grupos parciales `{1,2}` y `{1,3}` cubren lo mismo, `{1,2,3,4}`, y les falta un nodo: los dos llegan a `OPT(4, 1, {1,2,3,4})`, que se resuelve una sola vez.

**Costo.** Sea `P` el número de subproblemas distintos que se resuelven. El tiempo es `Θ(σ + P·⌈|U|/64⌉)` ⊆ `O(N·s + P·⌈|U|/64⌉)`, con `σ = Σ |S_j|` el tamaño total de los conjuntos, y la memoria `Θ(P)`, con

```
(N − k + 1)·k  ≤  P  ≤  mín( N·k·2^|U| ,  k·C(N,k) )
```

- **Mejor caso** (todos los `S_j` iguales): `P = (N − k + 1)·k`.
- **Peor caso** (conjuntos disjuntos): ningún subproblema se repite; `P` crece como `C(N,k)`, exponencial en `N`.
- **Con pocas categorías** (`|U|` fijo): `P ≤ N·k·2^|U|`, polinomial en `N`. Por ejemplo, con `|U| = 10`, `N = 40` y `k = 20` se resuelven 12 541 subproblemas, frente a `C(40,20) ≈ 1.4·10¹¹` grupos de la búsqueda exhaustiva.

Sigue siendo **exponencial en el peor caso**, como corresponde a un problema NP-difícil: traslada la parte exponencial de `N` a `|U|`, igual que la programación dinámica de la mochila la traslada al valor de `W`. Por eso la implementación acepta un **límite de subproblemas** (`2·10⁶` por defecto); si se supera, no calcula el óptimo y lo informa en la salida.

## 3. Explicación del código

Esta sección recorre el código real, en el orden en que se ejecuta, y lo conecta con los algoritmos de la sección 2. Los números de los ejemplos salen del caso incluido (`casos/entrada_G2_red_15_nodos.json`) y se pueden comprobar en `resultados/base/entrada_G2_red_15_nodos/traza.md`.

### 3.1 Qué hace cada archivo

| Archivo | Responsabilidad |
|---|---|
| `src/menu.py` | **Punto de entrada.** Menú (1 base, 2-4 variantes, 5 todo, 0 salir) o `--opcion N` sin preguntas. Ver §10. |
| `src/ejecutar_casos.py` | **Programa de la solución base** (opción 1). Lee los argumentos, recorre los casos, mide el tiempo, llama a la solución y escribe `resultados/base/`. |
| `src/entrada.py` | Lee y valida el JSON; construye el objeto `Caso`. Lanza `ValueError` con mensaje claro si algo es inválido. |
| `src/solucion.py` | **El núcleo.** Los dos algoritmos voraces (`seleccion_voraz_traza`, `reparto_voraz_traza`), la utilidad `f_cobertura`, el óptimo exacto de referencia `seleccion_exacta_pd` (programación dinámica, con límite de `2·10⁶` subproblemas) y `resolver`, que los une. |
| `src/utilidades.py` | Catálogo de funciones `u_i(x)` y su validación. |
| `src/verificacion.py` | Chequeos de restricciones (§7), incluida la comparación con `Informe/code/algoritmos.py`. |
| `pruebas/probar_exacto.py` | Prueba aparte: compara la programación dinámica con la búsqueda exhaustiva en 300 instancias aleatorias y comprueba las cotas de subproblemas. |
| `src/variante1_costos.py`, `src/variante2_rondas.py`, `src/variante3_grafo.py` | Variantes 1, 2 y 3 (§10). |
| `src/instancias.py` | Lee las entradas de las variantes en sus dos formatos (segunda y primera entrega), las valida y las convierte en una instancia por variante; decide qué archivos sirven para cada opción del menú. |
| `src/generar_entrada_grande.py` | Genera entradas sintéticas con la estructura de la segunda entrega y el número de nodos que se pida (ensayo de la sustentación). |
| `src/comun.py` | Utilidades compartidas por las variantes: versión, entorno, medición, chequeos, escritura de salidas, consola UTF-8. |
| `src/generar_costos.py` | Herramienta aparte: agrega costos de participación sintéticos reproducibles y `L`. |
| `pruebas/probar_variantes.py` | Pruebas de las variantes contra métodos exhaustivos y el contraejemplo del informe. |
| `src/generar_categorias.py` | Herramienta aparte: agrega categorías sintéticas reproducibles a un caso que no las trae. |
| `Informe/code/algoritmos.py` | Implementación del informe. No la usa la solución; solo se contrasta con ella en cada ejecución. |

La lógica del algoritmo no se edita para ejecutar un caso: los datos se cambian en el JSON y la salida con las opciones de la línea de comandos.

### 3.2 Flujo completo de una ejecución

```
python src/ejecutar_casos.py
        │
        ▼
 main()                          lee argumentos y lista los .json de casos/
        │   (por cada caso)
        ▼
 ejecutar_caso(ruta)
   ├─ cargar(ruta)               entrada.py   → objeto Caso (valida todo)
   ├─ medir(caso)                resolver() varias veces SIN traza → mediana de tiempo
   ├─ seleccion_exacta_pd()      óptimo exacto por programación dinámica (si no supera el límite)
   ├─ resolver(caso, trazas)     solucion.py  → selección + reparto, CON traza
   │     ├─ seleccion_voraz_traza(S, k)          elige los k nodos
   │     └─ reparto_voraz_traza(w, B, spec)      reparte B entre los elegidos
   └─ verificar(...)             verificacion.py → lista de chequeos
        │
        ▼
 escribir(...)                   salida.json, traza.json, traza.md
        │
        ▼
 resumen.md  +  código de salida (0 si todo cumple, 1 si no)
```

La **medición de tiempo** usa `resolver` sin traza ni verificación: así el tiempo es el del algoritmo y no el de escribir la traza. La **traza** se obtiene en una ejecución aparte con las mismas entradas; como el algoritmo es determinista, produce las mismas decisiones.

### 3.3 Los datos: del JSON a las estructuras de Python

`cargar` convierte el JSON en un `Caso` (dataclass en `entrada.py`). Los nodos se identifican **por su posición** 0..N−1 en el archivo; los ids (`"N01"`) solo se usan para mostrar resultados.

| En el informe | En el código | Contenido |
|---|---|---|
| `N`, `k`, `B` | `caso.N`, `caso.k`, `caso.B` | enteros |
| `S_j` (categorías del nodo j) | `caso.S[j]` | `set` de textos, p. ej. `{"C11","C17","C19"}` |
| `w_i` (coeficiente de utilidad) | `caso.coef[i]` | `float` |
| `u_i` | `caso.utilidad` | especificación, p. ej. `{"tipo": "log"}` |
| id del nodo j | `caso.ids[j]` | `"N01"`, ... |

Se usa `set` para las categorías porque la operación central, «qué categorías de `S_j` aún no están cubiertas», es una resta de conjuntos (`S[j] - cubierto`) que cuesta `O(|S_j|)`.

### 3.4 Selección: `seleccion_voraz_traza` (`src/solucion.py`)

Implementa el Algoritmo 3 del informe. Sin las líneas de traza, el núcleo es:

```python
N = len(S)
A, en_A, cubierto = [], [False] * N, set()
for it in range(1, k + 1):                  # una vuelta por cada lugar del cupo
    mejor, mejor_delta = None, -1
    for j in range(N):
        if not en_A[j]:                     # solo es candidato quien aún no está elegido
            delta = len(S[j] - cubierto)    # Δ_j: categorías de j que faltan por cubrir
            if delta > mejor_delta:         # '>' estricto: en empate gana el menor índice
                mejor, mejor_delta = j, delta
    A.append(mejor)
    en_A[mejor] = True
    cubierto |= S[mejor]                    # ahora esas categorías ya están cubiertas
return A, len(cubierto)                     # f(A) = categorías cubiertas
```

| Variable | Significado |
|---|---|
| `A` | nodos elegidos hasta ahora, en orden de elección |
| `en_A[j]` | `True` si el nodo j ya está en `A` (consulta en `O(1)`) |
| `cubierto` | unión de las categorías de los nodos de `A`; su tamaño es `f(A)` |
| `delta` | ganancia marginal `Δ_j = f(A ∪ {j}) − f(A)` |

Por qué `len(S[j] - cubierto)` es la ganancia marginal: `f(A ∪ {j}) − f(A)` es la cantidad de categorías que `j` agrega, y esas son exactamente las de `S[j]` que no están en `cubierto`.

**Ejemplo con el caso incluido.** Iteración 1, con `cubierto` vacío, el Δ de cada nodo es simplemente `|S_j|`. Cuatro nodos empatan con 7: N03, N10, N11 y N15. Como la comparación es `>` estricto, el primero que se recorre (N03) se queda y los demás no lo superan. N03 aporta C01, C02, C08, C10, C15, C16 y C18, y `cubierto` pasa a tener 7 categorías.

Iteración 2: ahora Δ cuenta solo lo que falta. N10 tiene 7 categorías pero C16 ya está cubierta, así que Δ = 6. N11 también tenía 7 y ahora solo aporta 4, porque C01, C08 y C16 ya estaban. Gana N10 con 6. Por eso un nodo con muchas categorías puede dejar de ser atractivo: lo que cuenta es lo que **aporta de nuevo**.

**Trazabilidad.** Si se pasa una lista `traza`, en cada iteración se guarda un diccionario con el Δ de **todos** los candidatos (`deltas`), el elegido, su Δ (`ganancia`), las categorías que aporta (`nuevas`) y `f(A)` acumulada. Esas líneas solo leen; no cambian ninguna decisión. Eso es lo que se imprime en la tabla de selección de `traza.md`.

**Costo.** Hay `k` vueltas, `N` candidatos por vuelta y cada resta de conjuntos cuesta `O(s)`, con `s = máx |S_j|`: **`O(k·N·s)`**.

### 3.5 Reparto: `reparto_voraz_traza` (`src/solucion.py`)

Implementa el Algoritmo 1 del informe: entrega el presupuesto **de una unidad en una unidad** al nodo elegido cuya siguiente unidad aporta más.

```python
u = construir(spec, w)                       # u(i, x): utilidad del nodo i con x unidades
g = lambda i, x: u(i, x + 1) - u(i, x)       # ganancia marginal de darle su unidad x+1
x = [0] * n                                  # unidades de cada nodo elegido
H = [(-g(i, 0), i) for i in range(n)]        # montículo con la 1.ª ganancia de cada nodo
heapq.heapify(H)
for paso in range(1, B + 1):                 # una vuelta por cada unidad de presupuesto
    neg, i = heapq.heappop(H)                # nodo con mayor ganancia (guardada con signo -)
    x[i] += 1                                # se le entrega una unidad
    heapq.heappush(H, (-g(i, x[i]), i))      # entra su siguiente ganancia, que es menor
return x
```

- **Por qué `-g`:** `heapq` de Python es un montículo de **mínimos**; al guardar la ganancia con signo negativo, `heappop` entrega la mayor ganancia.
- **Por qué la tupla `(-g, i)`:** si dos nodos empatan en ganancia, Python compara el segundo elemento y gana el de menor índice, como en la selección.
- **Por qué es óptimo:** cada `u_i` es cóncava, así que las ganancias de un mismo nodo solo bajan; tomar siempre la mayor disponible nunca se arrepiente (teorema de optimalidad del informe).
- **Por qué el montículo:** sacar el máximo cuesta `O(log k)` y no hay que revisar a todos los nodos en cada paso.

**Ejemplo con el caso incluido.** Los 5 elegidos son N03, N10, N08, N09 y N01, con `w` = 9.1, 12.4, 10.6, 9.9 y 8.5. Con `u = w·ln(1+x)`, la primera unidad de cada uno vale `w·ln 2`: 8.595 para N10, 7.347 para N08, 6.862 para N09, 6.308 para N03 y 5.892 para N01. Los pasos 1 a 5 entregan una unidad a cada uno, de mayor a menor ganancia. Al dar la primera unidad a N10, su siguiente ganancia baja a 5.028 (`12.4·(ln 3 − ln 2)`). En el paso 6 esa ganancia sigue siendo la mayor disponible (la siguiente es 4.298, de N08), así que N10 recibe su segunda unidad. Al terminar las 30 unidades, el reparto es N03=5, N10=8, N08=6, N09=6, N01=5.

**Costo.** Construir el montículo cuesta `O(k)` y cada una de las `B` vueltas `O(log k)`: **`O(k + B·log k)`**. Es pseudo-polinomial: depende del **valor** de `B`.

### 3.6 Óptimo exacto: `seleccion_exacta_pd` (`src/solucion.py`)

Implementa el Algoritmo 2 del informe (§2.3). Solo se usa como referencia: el resultado del caso es el del voraz.

```python
bit = {c: b for b, c in enumerate(sorted(set().union(*S), key=str))}  # cada categoría → un bit
M = [sum(1 << bit[c] for c in S[j]) for j in range(N)]               # S_j como máscara de bits
memo = {}                                                            # tabla de subproblemas

def opt(i, j, C):
    if j == 0:                                  # caso 1: cupo lleno
        return C.bit_count()                    # |C|
    if N - i < j:                               # caso 2: no alcanzan los nodos (i empieza en 0)
        return -math.inf
    v = memo.get((i, j, C))
    if v is None:                               # caso 3: subproblema nuevo
        v = max(opt(i + 1, j - 1, C | M[i]),    # incluir el nodo i
                opt(i + 1, j, C))               # no incluir el nodo i
        memo[(i, j, C)] = v
    return v

f_opt = opt(0, k, 0)
# reconstrucción: para i = 0..N-1, incluir i si opt(i+1, j-1, C | M[i]) >= opt(i+1, j, C)
```

- **Por qué la clave es `(i, j, C)` y no el grupo:** el futuro solo depende de lo ya cubierto. Grupos distintos con la misma cobertura comparten la entrada de `memo`; ahí está el ahorro frente a la búsqueda exhaustiva.
- **Por qué máscaras de bits:** la unión `C | M[i]` y el conteo `C.bit_count()` son operaciones sobre un entero, y el entero sirve directamente como parte de la clave del diccionario.
- **Por qué `>=` en la reconstrucción:** en empate se incluye el nodo, así que `A*` es el óptimo de menores índices; es determinista y coincide con `Informe/code/algoritmos.py`.
- **Límite.** Si `memo` llega a `limite` subproblemas (`2·10⁶` por defecto), se lanza `LimiteExcedido` y la función devuelve `None`: el programa informa que no calculó el óptimo y omite los chequeos que lo necesitan.
- **Devuelve** `(f*, A*, P)`, con `P = len(memo)`, el número de subproblemas resueltos, que se reporta en la traza y en `resumen.md`.

**Ejemplo con el caso incluido** (`N = 15`, `k = 5`, 20 categorías): `P = 3 391` subproblemas (la búsqueda exhaustiva evaluaría `C(15,5) = 3 003` grupos, cada uno uniendo 5 conjuntos desde cero) y el óptimo es `f* = 20`, igual al del voraz.

### 3.7 Funciones de utilidad: `src/utilidades.py`

`u_i(x)` no está escrita dentro del algoritmo: el reparto la recibe como una función `u(i, x)`.

```python
def _saturacion(w, spec):
    return lambda i, x: w[i] * x / (1 + x)

FUNCIONES = {"log": _log, "sqrt": _sqrt, "saturacion": _saturacion, "potencia": _potencia}
```

- Cada tipo es una **fábrica**: recibe los coeficientes `w` y devuelve la función `u(i, x)`, que cuesta `O(1)` por llamada.
- `validar(spec)` rechaza tipos desconocidos y, para `potencia`, exponentes fuera de (0, 1), porque con `p ≥ 1` la función dejaría de ser cóncava y el voraz ya no sería óptimo.
- `construir(spec, w)` valida y devuelve la función. `solucion.py` solo llama a `construir`, así que agregar una función nueva no toca el algoritmo.

### 3.8 Entrada y validación: `src/entrada.py`

`cargar(ruta, utilidad=None)` hace tres cosas, en este orden:

1. Lee el JSON y comprueba que existan `parametros` y `nodos`, y los tres parámetros obligatorios.
2. Valida los valores: `numero_nodos` igual a la cantidad de nodos, ids únicos, `1 ≤ k < N`, `B` entero ≥ 0, coeficientes > 0 y categorías presentes y no vacías.
3. Convierte las categorías a conjuntos y devuelve el `Caso`.

Todo error es un `ValueError` que **nombra el caso**; `main` lo atrapa y lo muestra como una línea, sin traceback. Las claves que no conoce (`grafo`, `numero_rondas`, costos...) se ignoran.

### 3.9 Verificación: `src/verificacion.py`

`verificar(...)` recibe el resultado y las trazas y devuelve una lista de chequeos `{nombre, esperado, obtenido, cumple}`. Hay dos clases:

- **Consistencia interna.** Por ejemplo, `f(A)` de la traza se compara con `f_cobertura(S, A)` recalculada desde cero, y las ganancias de la traza deben ser no crecientes.
- **Contraste con el informe.** Se ejecutan `algoritmos.seleccion_voraz` y `algoritmos.reparto_voraz` de `Informe/code/algoritmos.py` con las mismas entradas y se exige el mismo resultado. Es la evidencia automática de que el código entregado corresponde al algoritmo del informe.

La optimalidad del reparto se comprueba probando todas las transferencias de **una** unidad de un nodo a otro: si alguna mejorara la utilidad, el reparto no sería óptimo.

### 3.10 Ejecución y salida: `src/ejecutar_casos.py`

| Función | Qué hace |
|---|---|
| `main` | Interpreta los argumentos (`-r`, `-o`, `--utilidad`, `--exponente`), recorre los casos y escribe `resumen.md`. Termina con código 0 o 1. |
| `ejecutar_caso` | Orquesta un caso (diagrama de §3.2) y cambia los índices por ids para la salida. |
| `medir` | Ejecuta `resolver` `-r` veces y devuelve la mediana con `time.perf_counter`. |
| `escribir` | Escribe `salida.json` y `traza.json`, y llama a `traza_md`. |
| `traza_md` | Construye el Markdown legible de la traza. |
| `version` | Lee el archivo `VERSION` para estampar la versión en todas las salidas. |

### 3.11 Cómo modificar o ampliar

| Quiero... | Qué tocar |
|---|---|
| Otra utilidad `u_i(x)` | Agregar una fábrica a `FUNCIONES` y `DESCRIPCION` en `utilidades.py`. No se toca el algoritmo. |
| Otra definición de `f(A)` | Cambiar `f_cobertura` y la línea `delta = len(S[j] - cubierto)` de `seleccion_voraz_traza`; adaptar `nuevas` y `f_acumulada` de la traza. |
| Otro campo de entrada | Leerlo y validarlo en `cargar` y guardarlo en `Caso`. |
| Otro chequeo | Agregar un `cs.append(_chk(...))` en `verificar`. |
| Otro formato de salida | `escribir` y `traza_md`. |

### 3.12 Del pseudocódigo del informe al código

El informe solo trae el pseudocódigo y su análisis; esta sección conecta cada algoritmo con el código. `Informe/code/algoritmos.py` es una versión corta y sin traza de los tres algoritmos de la solución base, pensada para leerla junto al informe; `src/` es la implementación que ejecuta los casos. Las dos dan los mismos resultados (lo comprueba la verificación de cada caso).

**Reparto voraz (Algoritmo 1 del informe)** — `reparto_voraz` en `Informe/code/algoritmos.py` (`reparto_voraz_traza` en `src/solucion.py` es la misma con traza):

| Línea del pseudocódigo | Python |
|---|---|
| 1 | `x = [0] * N` |
| 2–3 | `H = [(-g(i, 0), i) for i in range(N)]` |
| 4 | `heapq.heapify(H)` |
| 5 | `for _ in range(B):` |
| 6 | `_, i = heapq.heappop(H)` |
| 7 | `x[i] += 1` |
| 8 | `heapq.heappush(H, (-g(i, x[i]), i))` |

`heapq` es un montículo de **mínimos**, así que las ganancias se guardan con signo negativo: la mayor ganancia queda como el número más pequeño y sale primero. La tupla `(-g, i)` hace que, en empate, salga el nodo de menor índice.

**Selección exacta por programación dinámica (Algoritmo 2)** — `seleccion_exacta_pd` en `src/solucion.py` y `seleccion_exacta` en `Informe/code/algoritmos.py`:

| Líneas del pseudocódigo | Python |
|---|---|
| 2 | `if j == 0: return C.bit_count()` |
| 3 | `if N - i < j: return -math.inf` (en Python los índices empiezan en 0) |
| 4, 8 | `v = memo.get((i, j, C))` |
| 5–7 | `v = max(opt(i+1, j-1, C | M[i]), opt(i+1, j, C)); memo[...] = v` |
| 9 | `f_opt = opt(0, k, 0)` |
| 10–13 | ciclo de reconstrucción con la misma comparación `>=` (en empate incluye el nodo) |

`M[i]` es `S_i` como máscara de bits (`int` de Python con un bit por categoría). Como el problema es NP-difícil, la función acepta un límite de subproblemas (`2·10⁶` por defecto); si se supera, lanza `LimiteExcedido` y la salida informa que no se calculó el óptimo, en lugar de quedarse sin memoria.

**Selección voraz (Algoritmo 3)** — `seleccion_voraz` en `Informe/code/algoritmos.py` (`seleccion_voraz_traza` en `src/solucion.py`): en lugar de guardar `f(A)` se guarda el conjunto `cubierto` = `C(A)`; la ganancia de la línea 6 es `delta = len(S[j] - cubierto)`, es decir `Δ_j(A) = |S_j \ C(A)|` (Lema de la ganancia del informe), y al agregar el nodo se hace `cubierto |= S[mejor]`. El desempate por menor índice sale de la comparación estricta `>`.

**Variantes.** La correspondencia de los algoritmos de las variantes (voraz modificado, enumeración parcial, programación dinámica `OPT(i, b, C)`, reparto con topes, voraz consciente, búsqueda local y ramificación y poda) con sus funciones está en §10 y en la tabla de §9. La única diferencia entre informe y código es de rendimiento: sin traza, `voraz_razon` usa la versión perezosa descrita en §10.2, que toma las mismas decisiones.

**Experimentos del informe.** `Informe/code/experimentos.py` (solución base) y `Informe/code/experimentos_variantes.py` (variantes) generan los datos (`Informe/code/resultados*.json`) y las gráficas (`Informe/img/`); `Informe/code/generar_graficos_tex.py` escribe `Informe/tex/graficos.tex` desde esos datos, así que las tablas de la validación experimental nunca se copian a mano.

## 4. Formato de entrada (JSON)

```json
{
  "parametros": {
    "numero_nodos": 15,                         // debe ser igual a len(nodos)
    "cupo_participantes_por_ronda_k": 5,        // entero, 1 <= k < N
    "presupuesto_ruido_por_ronda_B": 30         // entero >= 0
  },
  "funcion_utilidad": {"tipo": "log"},          // opcional; ver §2.2 (log, sqrt, saturacion, potencia)
  "nodos": [
    {"id": "N01",
     "coeficiente_utilidad": 8.5,               // > 0 (es w_i; interviene solo en el reparto)
     "cubre": ["C11", "C17", "C19"]},           // no vacío; interviene solo en la selección
    ...
  ]
}
```

- Los ids de nodo no pueden repetirse; las categorías son textos cualesquiera (`"C11"`, `"datos_imagen"`, ...).
- **Formato de la segunda entrega (variantes).** Las entradas de `casos/segunda_entrega/` (`variante_1.json`, `variante_2.json`, `variante_3.json`) tienen otro formato, descrito en §10.0; el programa reconoce solo qué formato tiene cada archivo.
- **Campos de las variantes en el formato de la primera entrega** (la solución base los ignora; cada variante exige los suyos y, si faltan, se detiene con un mensaje que dice cómo generarlos):

  | Campo | Dónde | Variante |
  |---|---|---|
  | `costo_participacion` (entero > 0) | en cada nodo | 1 |
  | `presupuesto_participacion_L` (entero ≥ 0) | `parametros` | 1 |
  | `numero_rondas` (`T`, entero ≥ 1) | `parametros` | 2 |
  | `presupuesto_total_nodo` (`P_i`, entero ≥ 0) | en cada nodo | 2 |
  | `grafo`: lista de `{"u": id, "v": id, "peso_influencia": p}` con `0 ≤ p ≤ 1`, sin lazos (se toma simétrico) | raíz | 3 |
  | `parametros_variantes` (opcional): `probabilidad_falla_q` (0.1), `semilla_fallas` (2026), `simulaciones` (200), `gamma_aditivo` (0.5), `h_aditivo` (`"log"` o `"sqrt"`), `gamma_competencia` (0.3) | raíz | 2 y 3 |

  Cualquier otra clave se ignora sin error.
- **Costos sintéticos.** Si un caso en este formato no trae costos: `python src/generar_costos.py caso.json -o caso_con_costos.json` (opciones `--min`, `--max`, `--semilla`, `--L`) los genera enteros en `[1, 5]` con semilla 2026 y `L = round(k · costo promedio)`, y deja el origen en `_origen_costos`.
- **Categorías de cada nodo: clave `cubre`**, el mismo nombre que en las entradas de la segunda entrega (el nombre anterior, `categorias`, se sigue aceptando). Si el caso no la trae, la ejecución se detiene con un mensaje que lo indica. Para generarlas: `python src/generar_categorias.py caso.json -o caso_con_categorias.json` (opciones `--universo`, `--min`, `--max`, `--semilla`). Es reproducible: misma semilla, mismas categorías, y deja anotado el origen en la clave `_origen_categorias`.
- **Caso incluido** (`casos/entrada_G2_red_15_nodos.json`): trae solo lo que usa la solución base (`numero_nodos`, `k`, `B` y, por nodo, `id`, `coeficiente_utilidad` y `cubre`). Los nodos y coeficientes vienen de la entrada recibida; el contenido de `cubre` es **sintético** (semilla 2026, universo de 20 categorías, entre 3 y 7 por nodo), porque la entrada recibida no lo traía.

El nombre del caso es el nombre del archivo sin `.json`.

## 5. Formato de salida y traza

**Entradas muy grandes (límites operativos).** Con `N > 2000` la traza de la selección guarda solo los 20 mejores candidatos de cada iteración (las decisiones no cambian). El óptimo por programación dinámica no se intenta con `N > 5000` o si sus máscaras no caben en 1 GB aproximado, y con universos enormes admite menos subproblemas; en esos casos la salida dice que no se calculó y no se verifica la garantía contra el óptimo.

Por caso, en `resultados/base/<caso>/`:

| Archivo | Contenido |
|---|---|
| `salida.json` | versión, parámetros, entorno (Python/SO), **tiempo** (mediana, repeticiones, todas las mediciones), `referencia_exacta` (método, si se calculó, `f*`, `A*`, subproblemas, su tiempo y la razón voraz/óptimo), bandera `restricciones_ok` y `resultado`: selección, `f(A)`, reparto, utilidad y verificación. |
| `traza.md` | Traza legible: **(1)** tabla de selección con elegido, Δ, categorías nuevas que aporta, `f(A)` acumulada, 3 mejores candidatos y el seguimiento del mejor candidato descartado en la iteración anterior (Δ antes → Δ ahora); **(2)** tabla de reparto, una fila por unidad de presupuesto con nodo, ganancia marginal, `x` del nodo y siguiente ganancia; **(3)** tabla de verificación de restricciones. |
| `traza.json` | La misma traza completa en formato máquina (en selección, Δ de **todos** los candidatos en cada iteración). |

`traza.md` incluye además, al final de la sección 1, el **óptimo exacto de referencia** por programación dinámica: `A*`, `f*`, número de subproblemas, su tiempo y la razón voraz/óptimo.

Además, `resultados/base/resumen.md` tiene una fila por caso: N, k, B, tiempo, `f(A)`, óptimo exacto, subproblemas de la programación dinámica y estado de restricciones.

**Tiempo.** Mediana de `-r` repeticiones (por defecto 5) de resolver el caso (selección + reparto) **sin traza ni verificación**, con `time.perf_counter`. El tiempo de carga del archivo, de la referencia exacta y de la verificación no se incluye (el de la referencia exacta se reporta aparte en `referencia_exacta.tiempo_s`). Los tiempos varían de una máquina a otra; las decisiones no.

## 6. Pasos de ejecución

```bash
git clone https://github.com/Redo08/Proyecto-Analisis-2026-2.git && cd Proyecto-Analisis-2026-2
python --version                              # 3.10 o superior
python src/menu.py                            # menú; o: python src/menu.py --opcion 5 (todo, sin preguntas)
python src/ejecutar_casos.py                  # solo la base, en resultados/base/
```

No se requieren dependencias para estos pasos (solo biblioteca estándar).

Código de salida: `0` si las restricciones se cumplen en todos los casos; `1` si alguna falla. Para casos de la profesora: copiar sus `.json` a `casos/` y ejecutar el mismo comando; para uno solo, `python src/ejecutar_casos.py ruta/al/caso.json`.
Con otra utilidad: `python src/ejecutar_casos.py --utilidad saturacion -o resultados_saturacion`.
Para regenerar gráficas y tablas del informe (opcional): `pip install -r requirements.txt`, `python Informe/code/experimentos.py`, `python Informe/code/experimentos_variantes.py` y `python Informe/code/generar_graficos_tex.py` (este último reescribe `Informe/tex/graficos.tex` con los números nuevos); después recompilar el PDF.
Para probar las variantes: `python pruebas/probar_variantes.py` (3 444 comprobaciones, incluidos los resultados calculados a mano de las tres entradas de la segunda entrega; código 0 si todo se cumple).
El informe verifica la cota `1 − 1/e` en instancias pequeñas con el óptimo por **fuerza bruta** (`Informe/code/experimentos.py: exp_razon`, que usa `algoritmos.py: seleccion_exhaustiva`) y comprueba que la programación dinámica coincide con él.
Para probar la programación dinámica contra la búsqueda exhaustiva: `python pruebas/probar_exacto.py` (300 instancias aleatorias con semillas fijas más los casos extremos de la cota de subproblemas; código de salida 0 si todo coincide).

## 7. Verificación de restricciones

Todos los chequeos son obligatorios; si alguno falla, la ejecución termina con código 1 y la traza lo marca como `NO CUMPLE`.

| Chequeo | Qué comprueba |
|---|---|
| Tamaño de `A` = `k`, nodos distintos y válidos | Selección bien formada |
| `f(A)` de la traza = `f(A)` recalculada desde cero | La acumulación incremental es correcta |
| Ganancias de la selección no crecientes | Consecuencia de la submodularidad |
| Selección idéntica a `Informe/code/algoritmos.py` | La solución coincide con la implementación del informe |
| `Σ x = B`, `x_i` entero ≥ 0 | Reparto factible |
| Ganancias del reparto no crecientes | Concavidad observada |
| Reparto idéntico a `Informe/code/algoritmos.py` | Ídem para el reparto |
| Ninguna transferencia de 1 unidad mejora | Optimalidad local del reparto (equivale a optimalidad global por concavidad) |
| Óptimo exacto: tamaño de `A*` = `k`, nodos válidos y `f(A*)` recalculada = `f*` | El óptimo de la programación dinámica es un grupo factible con el valor que dice |
| Óptimo idéntico (valor y grupo) a `Informe/code/algoritmos.py` | La programación dinámica coincide con la implementación del informe |
| `f(óptimo) ≥ f(voraz)` | El óptimo no puede ser peor que una solución factible |
| `f(voraz) ≥ (1−1/e)·f(óptimo)` | Garantía de aproximación |

Los cuatro últimos chequeos solo se hacen si la programación dinámica no superó su límite de subproblemas.

## 8. Limitaciones

- **Solución base: costo uniforme, una sola ejecución y nodos independientes.** Los costos distintos, las rondas con fallas y el grafo de influencia se tratan solo en las variantes (§10), cuyas limitaciones están en §10.5.
- **Categorías del caso incluido sintéticas.** La entrada recibida no traía categorías; si la profesora entrega otra definición de `f`, hay que cambiar `f_cobertura` y `seleccion_voraz_traza`; el resto no cambia. `f` no usa `coeficiente_utilidad` (que solo interviene en el reparto), y los desempates dependen del orden de los nodos en el archivo.
- **Elección por defecto de `u_i` (`log`)** es una decisión de modelado del grupo; cambiable con `--utilidad` o `funcion_utilidad`.
- **Óptimo exacto por programación dinámica: exponencial en el peor caso.** `seleccion_exacta_pd` resuelve `P` subproblemas, con `P ≤ mín(N·k·2^|U|, k·C(N,k))`. Es rápida cuando hay pocas categorías (muchos grupos cubren lo mismo), pero si las categorías casi no se repiten entre nodos, `P` crece como `C(N,k)`: exponencial en `N`. Es una limitación **inherente**, no de la implementación: la selección es NP-difícil, así que no se conoce ningún algoritmo exacto polinomial. Por eso la referencia se detiene al llegar a `2·10⁶` subproblemas; en ese caso no se calcula el óptimo, no se verifica la garantía `(1−1/e)` y la salida lo indica. El voraz, que es el que entrega el resultado, no tiene esta limitación.
- **Memoria del exacto.** La tabla guarda un valor por subproblema: `Θ(P)` memoria. La recursión tiene profundidad `N + 1` (el código ajusta el límite de recursión de Python).
- **Escala.** `O(k·N·s)` en selección y `O(k + B log k)` en reparto. El óptimo exacto de referencia se omite cuando supera el límite de subproblemas.
- **Precisión.** Utilidades en `float`; las comparaciones usan tolerancia `1e-9`.
- **Representación de `B`.** `B` se lee como un entero (en binario). El reparto hace `B` pasos, `O(k + B log k)`: es pseudo-polinomial, eficiente para `B` moderado pero no para `B` astronómico. La pertenencia del reparto a P se apoya en el método del umbral del informe, no en este voraz.
- **Tiempos** de una sola máquina, con ruido del sistema operativo; con casos de fracciones de milisegundo la desviación relativa es grande.

## 9. Correspondencia con el informe

| Informe | Código |
|---|---|
| Algoritmo 1, reparto voraz | `reparto_voraz_traza` (`Informe/code/algoritmos.py: reparto_voraz`) |
| Algoritmo 2, selección exacta por programación dinámica | `seleccion_exacta_pd` (`Informe/code/algoritmos.py: seleccion_exacta`) |
| Teorema de la recurrencia `OPT(i, j, C)` y cotas de subproblemas | `pruebas/probar_exacto.py` (lo comprueba contra la búsqueda exhaustiva) |
| Algoritmo 3, selección voraz | `seleccion_voraz_traza` (`Informe/code/algoritmos.py: seleccion_voraz`) |
| Utilidad de cobertura `f(A)=\|∪ S_j\|` | `f_cobertura` |
| §6.1, Algoritmos 6 y 7, Teoremas de garantía (Khuller et al., 1999) | `variante1_costos.py`: `voraz_razon`, `voraz_modificado`, `enumeracion_parcial` |
| §6.1.3, `OPT(i, b, C)` y ramificación y poda | `seleccion_exacta_pd_costos`, `seleccion_exacta_rp_costos`, `referencia_exacta` |
| §6.2, Algoritmo 8 y Lema de topes | `solucion.py: reparto_voraz_general`; `variante2_rondas.py: simular`, `comparar` |
| §6.3, Teorema de separabilidad | `variante3_grafo.py: reparto_aditivo`, verificación con `optimo_separable` |
| §6.3, contraejemplos y heurística | `voraz_consciente`, `busqueda_local`, `arranques`, `heuristica_competencia`, `exacto_competencia`; contraejemplos en `pruebas/probar_variantes.py` |
| §7, validación experimental | `Informe/code/experimentos.py`, `experimentos_variantes.py`, `generar_graficos_tex.py` |

## 10. Variantes y menú

### 10.0 Formatos de entrada de las variantes

El programa acepta dos formatos y reconoce solo cuál tiene cada archivo (`src/instancias.py: formato`, `aplica`):

**Segunda entrega** (formato de la profesora; un archivo por variante, en `casos/segunda_entrega/`). Es el formato de la entrada grande que se recibirá en la sustentación.

| Archivo | Claves | Significado |
|---|---|---|
| `variante_1.json` | `parametros.variante = "costos_participacion"`, `parametros.presupuesto_participacion_W`; por nodo `id`, `costo_participacion`, `cubre` | Selección con presupuesto `W`: maximizar `f(A) = |unión de cubre|` con `Σ c_j ≤ W`. No hay reparto. |
| `variante_2.json` | `parametros.variante = "rondas_con_fallas"`, `numero_rondas`, `cupo_participantes_por_ronda_k`, `presupuesto_ruido_B`; `fallas.modo = "fijadas"` y `fallas.por_ronda` (lista de `T` listas de ids); por nodo `presupuesto_total_nodo`, `utilidad`, `cubre` | `B` es el presupuesto **total** de las `T` rondas. `utilidad` es una tabla: la posición `x` es `u_i(x)` (utilidad de recibir `x` unidades en una ronda). Si `fallas` no viene, se sortean con `parametros_variantes.probabilidad_falla_q` (0.1). |
| `variante_3.json` | dos entradas, `aditivo` y `competencia`, cada una con `parametros` (`presupuesto_ruido_B`, `gamma`), `grafo` (aristas `{"u", "v"}`, no dirigido) y nodos con `presupuesto_total_nodo` y `utilidad`; el aditivo trae además la tabla `h` | Participan todos los nodos. `x_i ≤ presupuesto_total_nodo`. Sin `peso_influencia`, `p_ij = 1` para vecinos (fórmula del enunciado); si una arista trae `peso_influencia`, se usa ese peso. |

Validaciones: ids únicos, `numero_nodos` = número de nodos, enteros no negativos, tablas con al menos `presupuesto_total_nodo + 1` valores, `h` con al menos `tope + 1` valores, aristas entre nodos conocidos y sin lazos, `0 ≤ γ ≤ 1` y `B > 0` en competencia. Además se comprueba que las tablas sean **crecientes y cóncavas** (precondición de los voraces); el resultado aparece en `salida.json` → `precondiciones` y, si no se cumple, el programa corre igual y lo advierte.

**Primera entrega** (el formato de §4; el caso incluido solo trae los campos de la solución base, y `pruebas/datos/entrada_primera_entrega_completa.json` conserva uno con todos los campos): un solo archivo. Para las variantes se usan `costo_participacion` y `presupuesto_participacion_L` (V1), `numero_rondas` y `presupuesto_total_nodo` (V2; el presupuesto total es `presupuesto_ruido_por_ronda_B × T`) y `grafo` con `peso_influencia` (V3; participan los `k` de la selección voraz). `u_i = w_i ln(1+x)`, y `q`, `γ` y `h` salen de `parametros_variantes`.

**Entradas más grandes para ensayar:** `python src/generar_entrada_grande.py -n 50 -o casos/sinteticas/n50` escribe los tres archivos con el formato de la segunda entrega y 50 nodos (datos aleatorios con semilla, tablas cóncavas). Luego `python src/menu.py --opcion 5 casos/sinteticas/n50`. Tiempos de referencia de `--opcion 5` completa en el contenedor de desarrollo (versión 1.7.0): `N = 50`, unos 7 s; `N = 100`, unos 45 s; `N = 200`, unos 1.5 min. Casi todo es de los complementos de la Variante 1 (enumeración parcial, cortada a los 20 s, y óptimo exacto de referencia, cortado a los 30 s); la solución entregada de cada variante tarda milisegundos, salvo la heurística de competencia con `N = 200` (unos 2 s).

### 10.1 Menú (`src/menu.py`)

```bash
python src/menu.py                      # interactivo: 1 base, 2 Variante 1, 3 Variante 2, 4 Variante 3, 5 todo, 0 salir
python src/menu.py --opcion 3           # sin preguntas (sirve para scripts); código 0 si todo se cumple
python src/menu.py --opcion 5 casos/mi_caso.json -o otra_carpeta -r 10
```

Cada opción toma, de las entradas dadas (por defecto `casos/` con sus subcarpetas), los archivos que traen los datos de esa opción, y escribe `resultados/<base|variante1_costos|variante2_rondas|variante3_grafo>/<caso>/{salida.json, traza.json, traza.md}` y un `resumen.md` por opción. Con la entrada grande de la sustentación: `python src/menu.py --opcion 5 carpeta_de_la_entrada/` (o un archivo: `python src/menu.py --opcion 4 variante_3.json`). Las variantes reutilizan sin cambios la selección voraz y el reparto de la base (`src/solucion.py`); el voraz de reparto general (`reparto_voraz_general`) admite topes por nodo y es el mismo algoritmo con una condición más. Los módulos también se pueden ejecutar solos (`python src/variante1_costos.py`, etc.).

**Salidas de cada ejecución** (pensadas para la sustentación):

| Salida | Contenido |
|---|---|
| Consola | Una línea por caso: solución (conjunto o reparto), valor, tiempo (mediana) y restricciones. En la Variante 2, una línea por política con el reparto de cada ronda. |
| `resultados/ejecucion.log` | Historial: cada ejecución agrega un encabezado (fecha, comando, versión, Python y sistema) y las mismas líneas de la consola, incluidos los avisos y errores. Si se ejecuta un módulo solo, el log queda en su carpeta de salida. |
| `resultados/<opción>/resumen.md` y `resumen.csv` | Tabla con un renglón por caso (por política en V2, por método en V3); el CSV usa `;`. |
| `resultados/<opción>/<caso>/` | `salida.json`, `traza.json`, `traza.md`. |

**Robustez.** Un archivo que no es JSON o que no tiene un formato reconocido se avisa ("se omite … porque …"); un caso con datos inválidos (por ejemplo, un costo negativo) se informa con su error y la ejecución sigue con los demás. El código de salida es 1 si algún caso falló o no cumplió sus restricciones.

**Casos de control.** Los comandos están en el README. El control de la guía para la competencia de la Variante 3 está en `casos/controles/control_v3_competencia.json` (dos nodos, γ = 1, B = 2, `u_A = (0, 6, 7)`, `u_B = (0, 5, 9)`): voraz (2, 0) con U = 7, óptimo y heurística (0, 2) con U = 9.

### 10.2 Variante 1 — costos de participación (`src/variante1_costos.py`)

**Problema.** Maximizar `f(A) = |∪ S_j|` sujeto a `c(A) = Σ c_j ≤ L` (reemplaza al cupo `k`). Es NP-difícil (contiene a la base con `c_j = 1`, `L = k`). La garantía `1 − 1/e` del voraz de la base **no** vale con costos.

| Función | Algoritmo | Garantía | Costo |
|---|---|---|---|
| `voraz_razon(S, c, L, inicial)` | Toma el candidato de mayor `Δ_j / c_j`; si no cabe en `L` lo descarta y sigue; termina si ningún candidato aporta | — | `O(N² s)` |
| `voraz_modificado` | Algoritmo 1 de Khuller, Moss y Naor (1999): el mejor entre `voraz_razon(∅)` y el mejor nodo individual | `f ≥ ½(1 − 1/e) f*` (demostrada en el informe) | `O(N² s)` |
| `enumeracion_parcial` | Algoritmo 2 de Khuller et al.: mejor grupo de 1 o 2 nodos, o `voraz_razon` desde cada trío factible | `f ≥ (1 − 1/e) f*` | `O(N⁵ s)` |
| `seleccion_exacta_pd_costos` | Programación dinámica `OPT(i, b, C)` (referencia), límite `2·10⁶` subproblemas | exacta | pseudo-polinomial en `L`, exponencial en `|U|` |
| `seleccion_exacta_rp_costos` | Ramificación y poda con cota de mochila fraccionaria; respaldo si la PD supera su límite (`2·10⁶` nodos o 30 s) | exacta | exponencial en el peor caso |

Sin traza, `voraz_razon` usa una versión **perezosa** (máscaras de bits, candidatos que ya no caben fuera, razones en un montículo como cotas superiores) que toma exactamente las mismas decisiones que la versión directa (se comprueba en `pruebas/probar_variantes.py`) y es mucho más rápida en entradas grandes. La traza usa la versión directa.

**Se entrega** la selección del **voraz modificado** (lo pide la guía de la segunda entrega: el mejor entre el voraz por razón y el mejor nodo individual, garantía ½(1 − 1/e)); en el formato de la primera entrega, después `B` se reparte entre los elegidos con el voraz de la Parte 1 (en el de la segunda entrega solo hay selección). La enumeración parcial se calcula como complemento con un límite de 20 s (`LIMITE_ENUMERACION_S`); si se corta, la salida lo dice (`completa: false`) y su garantía 1 − 1/e ya no se verifica. `W = 0` y nodos con `cubre: []` son entradas válidas. Resultado en `variante_1.json` (`W = 12`): `{N01, N02, N05, N08}`, costo 12, `f = 12` (cubre los 12 elementos; óptimo). La traza muestra, paso a paso, las tres mejores razones, el nodo tomado o descartado ("no cabe"), el gasto y `f` acumulada. Chequeos: `c(A) ≤ L` en los tres métodos, nodos distintos, `f` recalculada, voraz modificado = máx(razón, individual), `Σ x = B`, `x_i` enteros, ganancias no crecientes y, si hubo óptimo, las dos garantías y `f* ≥` ambos métodos.

### 10.3 Variante 2 — `T` rondas con fallas (`src/variante2_rondas.py`)

**Modelo.** `B` es el presupuesto total de las `T` rondas. En la ronda `t`:

1. cupo de la ronda `b_t` según la política (lo que una ronda no gasta pasa a la siguiente):

   | Política | Cupo de la ronda `t` |
   |---|---|
   | uniforme | `cuota_t = ⌊B / T⌋` |
   | concentrada al inicio | `cuota_t = ⌊B (T − t + 1) / (T (T + 1) / 2)⌋` (proporcional a `T − t + 1`; con `T = 3`, pesos 3 : 2 : 1) |

   y el cupo de la ronda es `cuotas acumuladas hasta t − gastado` (la cuota más lo que sobró antes). Por el piso pueden quedar hasta `T − 1` unidades de `B` sin asignar; la traza lo dice. Las cuotas están en una sola función, `cuotas(politica, B, T)`.

2. disponibles = no fallan en la ronda y les queda presupuesto propio (`R_i > 0`);
3. se eligen `min(k, disponibles)` con la selección voraz de la base (cobertura de `cubre`);
4. se reparte con `reparto_voraz_general` con topes `R_i`, a lo sumo `b_t` unidades y sin entregar unidades de ganancia ≤ 0 (no aportan y el presupuesto puede servir en otra ronda);
5. `R_i ← R_i − x_i`.

Con topes, el reparto de cada ronda sigue siendo óptimo (Lema de topes). Costo de una simulación: `O(T (N k s + N) + Σ_t min(b_t, k P_max) log k)`. Con fallas **fijadas** el resultado es determinista y se trazan las dos políticas; con fallas **aleatorias** se traza una simulación y se comparan las políticas en `simulaciones` repeticiones con números aleatorios comunes (las mismas fallas para las dos).

Resultado en `variante_2.json`: cuotas uniformes 5, 5, 5 y concentradas 7, 5, 2; uniforme `30 + 143 + 171 = 344`, concentrada `30 + 178 + 90 = 298` (la concentrada llega con solo 2 unidades a la ronda 3, cuando vuelve N10). Costo de una simulación: `O(T (N k τ + N + B log N))`, la cota de la guía (en realidad `log k`, porque el montículo solo tiene los `k` elegidos).

`traza.md` muestra, por política y ronda: cupo, fallados, disponibles, selección con sus ganancias, tope, `x`, `u_i(x)` y lo que le queda a cada elegido, el orden de las unidades, lo gastado y lo que pasa a la siguiente ronda. Chequeos: elegidos ⊆ disponibles, tamaño `min(k, disponibles)`, cupo recalculado y `Σ x_t ≤ b_t`, `0 ≤ x_i ≤ R_i`, se gasta el cupo o ya no hay ganancias positivas, ninguna transferencia de 1 unidad mejora, `f` y utilidad recalculadas, gasto de cada nodo `≤ presupuesto_total_nodo` y gasto total `≤ B`.

### 10.4 Variante 3 — nodos relacionados (`src/variante3_grafo.py`)

Participan todos los nodos de la entrada (en el formato de la primera entrega, los `k` de la selección voraz). `N(i)` son los vecinos de `i` y `p_ij = 1` si la entrada no trae pesos (la fórmula del enunciado). `x_i ≤ tope_i` (`presupuesto_total_nodo`).

- **Aditivo** `U_i = u_i(x_i) + γ Σ_{j ∈ N(i)} p_ij h(x_j)`. Se separa en `Σ v_j(x_j)` con `v_j(x) = u_j(x) + γ π_j h(x)`, `π_j = Σ_{i ∈ N(j)} p_ij` (el grado de `j` sin pesos), que es cóncava: el voraz de la Parte 1 con topes sobre `v_j` es **óptimo** (`reparto_aditivo`, `O(n + |E| + B log n)`). Se verifica con `optimo_separable` (programación dinámica de mochila acotada, que no supone concavidad). En `variante_3.json`: `U = 118`.
- **Competencia** `U_i = u_i(x_i) (1 − γ Σ_{j ∈ N(i)} p_ij x_j / B)`. No es separable y el voraz **no** es óptimo. Se comparan:
  - `voraz_ignora`: el voraz de la Parte 1 con las ganancias de `u`;
  - `voraz_consciente` (por ganancia total): cada unidad al nodo que más aumenta `U`, contando lo que pierden sus vecinos; se detiene si ninguna mejora. `O(B (n + |E|))`;
  - **heurística** `heuristica_competencia`: `busqueda_local` con movimientos de **bloque** (pasar, agregar o quitar `m ≥ 1` unidades) desde el voraz consciente, desde el voraz que ignora la competencia y desde el reparto que concentra todo lo que cabe en cada uno de los 10 nodos más valiosos, completado con el voraz consciente; se entrega el mejor;
  - `exacto_competencia`: ramificación y poda con cota separable (referencia; límite `2·10⁶` nodos o 30 s).

  En `variante_3.json` (`B = 2`, `γ = 1`): ignora la competencia 11.5, voraz consciente 16 (N10 = 2), heurística 18 = óptimo (N09 = 2). Desde N10 = 2 ningún movimiento de una sola unidad mejora; la búsqueda local pasa las dos unidades a N09 en un solo movimiento de bloque.

Chequeos: en el aditivo `Σ x ≤ B` y topes, se reparte `min(B, Σ topes)`, `U` por definición = `Σ v_j` (separabilidad), ganancias entregadas en orden no creciente, voraz = óptimo por programación dinámica y mejor que ignorar a los vecinos; en competencia `Σ x ≤ B` y topes para los tres métodos, factores `≥ 0`, `U` acumulada por el voraz consciente = recalculada, heurística ≥ voraz consciente, heurística en óptimo local y exacto ≥ todos los métodos.

### 10.5 Limitaciones y decisiones de las variantes

- **Datos.** Las entradas de la segunda entrega traen todos los datos. En un caso con el formato de la primera entrega, los costos de participación y `L` pueden ser sintéticos (semilla 2026), igual que las categorías, y `q`, `γ`, `h` y el número de simulaciones son decisiones del equipo (clave `parametros_variantes`).
- **Exactos de referencia exponenciales.** `OPT(i, b, C)` es pseudo-polinomial en `L` y exponencial en `|U|`; las ramificaciones y podas de las Variantes 1 y 3 son exponenciales en el peor caso. Todos tienen límites (`2·10⁶` subproblemas o nodos, 30 s) y, si los superan, la salida lo indica y no se verifican las garantías contra el óptimo.
- **Heurística sin garantía.** La heurística de competencia no tiene cota demostrada: su calidad solo se mide experimentalmente (informe, §7).
- **Políticas, no política óptima.** La Variante 2 compara las dos políticas del enunciado; no busca la mejor política posible. Con fallas aleatorias los resultados son estadísticos (dependen de `q` y de las semillas).
- **Grafo.** No dirigido: si una arista aparece dos veces, se usa el último peso; pesos fuera de `[0, 1]` o lazos detienen la ejecución.
- **Tiempo en entradas grandes.** La enumeración parcial es `O(N⁵ s)` en el peor caso; con `N = 100` tarda unos 10 s y con `N = 200` se corta a los 20 s (`completa: false`). Las repeticiones de la medición de tiempo se cortan cuando ya suman más de 3 s.
