"""
Solución base del Subproyecto 2 aplicada a un caso, con traza opcional.

  Parte 2  seleccion_voraz_traza : voraz por ganancia marginal (Algoritmo 3 del informe)
  Parte 1  reparto_voraz_traza   : voraz con montículo (Algoritmo 1 del informe)
  Parte 2  seleccion_exacta_pd   : óptimo exacto por programación dinámica (Algoritmo 2), referencia
  Variantes reparto_voraz_general : voraz con ganancias dadas y topes por nodo (Variantes 2 y 3)
  Apoyo    f_cobertura, resolver

La traza solo OBSERVA: con o sin ella, las decisiones son las mismas.
Desempate: siempre gana el nodo de menor índice (orden del archivo).

Utilidad conjunta (Parte 2): f(A) = |unión de S[j], j en A|, la cobertura de categorías del informe.
Utilidad individual (Parte 1): u_i(x) elegible (ver utilidades.py; por defecto w_i ln(1+x)),
con w_i = coeficiente_utilidad.
"""
import heapq
import math
import sys

from utilidades import construir


def f_cobertura(S, A):
    """Utilidad conjunta f(A) = |unión de S[j], j en A|, calculada desde cero.

    Args:
        S: S[j] = conjunto de categorías del nodo j.
        A: iterable de índices de los nodos seleccionados (puede estar vacío).

    Returns:
        int, número de categorías distintas cubiertas.

    Complejidad: O(suma de |S[j]| para j en A) tiempo y memoria (es el costo tau del informe).
    """
    cubierto = set()
    for j in A:
        cubierto |= S[j]
    return len(cubierto)


def seleccion_voraz_traza(S, k, traza=None):
    """Selección voraz de k nodos por mayor ganancia marginal (Algoritmo 3 del informe).

    En cada una de las k iteraciones calcula, para cada nodo j fuera de A,
    Delta_j(A) = f(A + {j}) - f(A) = |S[j] \\ cubierto| (las categorías de j aún no cubiertas)
    y agrega el j de mayor Delta (en empate, el de menor índice porque la comparación es '>' estricta).
    Como f es monótona y submodular, f(A) >= (1 - 1/e) * f(óptimo).

    Args:
        S:     S[j] = conjunto de categorías del nodo j.
        k:     número de nodos a elegir (1 <= k < N).
        traza: lista opcional; si se da, se le agrega un dict por iteración con las claves
               iteracion, deltas ({nodo: Delta_j} de TODOS los candidatos; con N > MAX_N_TRAZA_COMPLETA,
               solo los CANDIDATOS_EN_TRAZA mejores), elegido, ganancia (su Delta),
               nuevas (categorías que aporta el elegido, ordenadas) y f_acumulada (f(A) tras agregarlo).
               No afecta a las decisiones.

    Returns:
        (A, f(A)): A es la lista de índices en el orden en que se eligieron.

    Complejidad: O(k * N * s) tiempo con s = máximo |S[j]| (k*N evaluaciones de Delta, cada una O(s));
    O(N + total de categorías) memoria extra (más O(k * N) si se pide traza).
    """
    N = len(S)
    A, en_A, cubierto = [], [False] * N, set()
    for it in range(1, k + 1):
        deltas = {}
        mejor, mejor_delta = None, -1
        for j in range(N):
            if not en_A[j]:                   # solo los nodos que aún no están en A
                delta = len(S[j] - cubierto)  # Delta_j(A)
                deltas[j] = delta
                if delta > mejor_delta:       # '>' estricto: gana el menor índice en empates
                    mejor, mejor_delta = j, delta
        nuevas = sorted(S[mejor] - cubierto)
        A.append(mejor)
        en_A[mejor] = True
        cubierto |= S[mejor]
        if traza is not None:
            if N > MAX_N_TRAZA_COMPLETA:      # entrada grande: guardar todos agotaría la memoria
                deltas = dict(heapq.nsmallest(CANDIDATOS_EN_TRAZA, deltas.items(), key=lambda t: (-t[1], t[0])))
            traza.append(dict(iteracion=it, deltas=deltas, elegido=mejor, ganancia=mejor_delta,
                              nuevas=nuevas, f_acumulada=len(cubierto)))
    return A, len(cubierto)


# Límites operativos para entradas muy grandes (no cambian ninguna decisión de los algoritmos).
MAX_N_TRAZA_COMPLETA = 2_000      # con más nodos, la traza guarda solo los mejores candidatos de cada iteración
CANDIDATOS_EN_TRAZA = 20
MAX_N_PD = 5_000                  # con más nodos no se intenta la PD (recursión de profundidad N)
MEMORIA_PD = 1_000_000_000        # bytes aproximados que se permite ocupar a las máscaras y a la memorización


class LimiteExcedido(Exception):
    """La programación dinámica superó el número de subproblemas permitido."""


def seleccion_exacta_pd(S, k, limite=2_000_000):
    """Óptimo exacto de la selección por programación dinámica (Algoritmo 2 del informe).

    Sirve de referencia para medir al voraz. Resuelve la recurrencia
        OPT(i, j, C) = |C|                                              si j = 0
                     = -inf                                             si N - i < j
                     = max( OPT(i+1, j-1, C ∪ S_i),  OPT(i+1, j, C) )   en otro caso
    donde i es el próximo nodo por decidir, j cuántos nodos faltan por elegir y C las categorías
    ya cubiertas. El futuro solo depende de (i, j, C), no de QUÉ nodos se eligieron: dos grupos
    parciales con la misma cobertura comparten el subproblema y se resuelve una sola vez (memorización).
    C se guarda como entero de bits (un bit por categoría), así la unión es un OR.

    Desempate: si incluir y no incluir el nodo i empatan, se incluye; así A* es el óptimo de
    menores índices (el mismo que daría la búsqueda exhaustiva recorriendo los grupos en orden).

    Args:
        S:      S[j] = conjunto de categorías del nodo j.
        k:      tamaño del subconjunto (1 <= k < N).
        limite: máximo de subproblemas (i, j, C) que se acepta memorizar. El problema es NP-difícil,
                así que en el peor caso el número de subproblemas es exponencial.

    Returns:
        (f*, A*, subproblemas): mejor valor, el grupo que lo alcanza (lista creciente de índices) y
        cuántos subproblemas distintos se resolvieron; None si se superó `limite` o si la entrada es
        demasiado grande para intentarlo (N > MAX_N_PD o las máscaras no caben en MEMORIA_PD).

    Complejidad: O(P * ceil(|U|/w)) tiempo y O(P) memoria, con P = subproblemas distintos,
    (N-k+1) k <= P <= min(N k 2^|U|, I(N, k)), con I(N, k) <= k C(N, k) los nodos internos del árbol
    de la búsqueda exhaustiva (Lema de número de subproblemas del informe).
    """
    N = len(S)
    if N > MAX_N_PD:
        return None
    bit = {c: b for b, c in enumerate(sorted(set().union(*S), key=str))}
    por_mascara = len(bit) // 8 + 200                 # bytes aproximados de una máscara y su entrada
    if N * por_mascara > MEMORIA_PD:
        return None
    limite = min(limite, MEMORIA_PD // por_mascara)   # con universos enormes caben menos subproblemas
    M = [sum(1 << bit[c] for c in S[j]) for j in range(N)]   # máscara de bits de S_j
    memo = {}

    def opt(i, j, C):
        if j == 0:                                  # caso 1: cupo lleno
            return C.bit_count()
        if N - i < j:                               # caso 2: no alcanzan los nodos
            return -math.inf
        clave = (i, j, C)
        v = memo.get(clave)
        if v is None:                               # caso 3: subproblema nuevo
            if len(memo) >= limite:
                raise LimiteExcedido
            v = max(opt(i + 1, j - 1, C | M[i]),    # incluir el nodo i
                    opt(i + 1, j, C))               # no incluir el nodo i
            memo[clave] = v
        return v

    profundidad = sys.getrecursionlimit()
    sys.setrecursionlimit(max(profundidad, N + 100))
    try:
        f_opt = opt(0, k, 0)
        A, C, j = [], 0, k                          # reconstrucción: seguir las decisiones óptimas
        for i in range(N):
            if j == 0:
                break
            if opt(i + 1, j - 1, C | M[i]) >= opt(i + 1, j, C):
                A.append(i)
                C |= M[i]
                j -= 1
    except LimiteExcedido:
        return None
    finally:
        sys.setrecursionlimit(profundidad)
    return f_opt, A, len(memo)


def reparto_voraz_traza(w, B, traza=None, spec=None):
    """Reparto exacto de B unidades enteras entre n nodos (Algoritmo 1 del informe).

    Entrega las unidades de una en una al nodo con mayor ganancia marginal g_i(x) = u_i(x+1) - u_i(x),
    usando un montículo de máximos. Es óptimo porque cada u_i es creciente y cóncava. Siempre reparte
    exactamente B unidades (gastar de más nunca perjudica porque u_i es creciente).

    Args:
        w:     w[i] = coeficiente_utilidad del i-ésimo nodo seleccionado (lista de longitud n).
        B:     unidades a repartir (entero >= 0).
        traza: lista opcional; se le agrega un dict por unidad con paso, nodo (posición en w),
               ganancia (g que tenía), x_nodo (unidades del nodo tras darle esta) y proxima_ganancia.
        spec:  función de utilidad, p. ej. {"tipo": "saturacion"}; None equivale a log.

    Returns:
        x: lista con x[i] unidades para el nodo i; sum(x) == B.

    Complejidad: O(n + B log n) tiempo (pseudo-polinomial en B), O(n) memoria.
    """
    u = construir(spec, w)
    g = lambda i, x: u(i, x + 1) - u(i, x)          # ganancia marginal g_i(x)
    n = len(w)
    x = [0] * n
    H = [(-g(i, 0), i) for i in range(n)]           # signo '-': heapq es de mínimos; (-g, i) desempata por i
    heapq.heapify(H)
    for paso in range(1, B + 1):
        neg, i = heapq.heappop(H)
        x[i] += 1
        sig = g(i, x[i])
        heapq.heappush(H, (-sig, i))
        if traza is not None:
            traza.append(dict(paso=paso, nodo=i, ganancia=-neg, x_nodo=x[i], proxima_ganancia=sig))
    return x


def reparto_voraz_general(g, n, B, topes=None, traza=None, solo_positivas=False):
    """Voraz por ganancia marginal con ganancias dadas y topes por nodo (Variantes 2 y 3).

    Generaliza el Algoritmo 1: entrega hasta B unidades, de una en una, al nodo con mayor ganancia
    g(i, x_i). El nodo i no puede recibir más de topes[i] unidades; cuando llega a su tope sale del
    montículo. Si todos llegan a su tope antes de agotar B, se detiene (sum x <= B). Es óptimo para
    maximizar sum_i v_i(x_i) con cada v_i cóncava y creciente y 0 <= x_i <= topes[i] (Lema de topes del
    informe): las unidades disponibles de cada nodo siguen formando una sucesión no creciente de
    ganancias, que es lo único que usa el argumento de intercambio.

    Args:
        g:     g(i, x) = ganancia de dar al nodo i su unidad x+1 (no creciente en x).
        n:     número de nodos.
        B:     unidades disponibles (entero >= 0).
        topes: topes[i] = máximo de unidades del nodo i (None = sin tope).
        traza: lista opcional; un dict por unidad con paso, nodo, ganancia, x_nodo y proxima_ganancia
               (None si el nodo llegó a su tope).
        solo_positivas: si es True, no entrega unidades con ganancia <= 0 (se detiene antes). Lo usa la
               Variante 2, donde el presupuesto que una ronda no gasta pasa a la siguiente.

    Returns:
        x: lista con las unidades de cada nodo; sum(x) <= B.

    Complejidad: O(n + B log n) evaluaciones de g y operaciones de montículo.
    """
    topes = topes if topes is not None else [B] * n
    x = [0] * n
    H = [(-g(i, 0), i) for i in range(n) if topes[i] > 0]
    heapq.heapify(H)
    for paso in range(1, B + 1):
        if not H:
            break
        if solo_positivas and -H[0][0] <= 0:
            break
        neg, i = heapq.heappop(H)
        x[i] += 1
        sig = g(i, x[i]) if x[i] < topes[i] else None
        if sig is not None:
            heapq.heappush(H, (-sig, i))
        if traza is not None:
            traza.append(dict(paso=paso, nodo=i, ganancia=-neg, x_nodo=x[i], proxima_ganancia=sig))
    return x


def resolver(caso, traza_sel=None, traza_rep=None):
    """Resuelve el caso completo: selecciona k nodos y reparte B entre ellos.

    Args:
        caso:      `Caso` validado (ver entrada.py).
        traza_sel: lista opcional para la traza de la selección.
        traza_rep: lista opcional para la traza del reparto.

    Returns:
        (A, fA, x): A = índices de los nodos elegidos, fA = f(A), x[i] = unidades de A[i].

    Complejidad: O(k N s + B log k).
    """
    A, fA = seleccion_voraz_traza(caso.S, caso.k, traza_sel)
    x = reparto_voraz_traza([caso.coef[j] for j in A], caso.B, traza_rep, caso.utilidad)
    return A, fA, x
