"""
Algoritmos del Subproyecto 2: reparto de presupuesto y selección de participantes.

Parte 1 (reparto):    reparto_voraz      -> exacto, O(N + B log N)
Parte 2 (selección):  seleccion_exacta   -> exacto por programación dinámica, OPT(i, j, C)
                      seleccion_voraz    -> aproximado (1 - 1/e), N*k evaluaciones de f

La utilidad de la Parte 2 es la de cobertura: f(A) = |unión de S[j] con j en A|.
"""
import heapq
import math


# =====================================================================
# PARTE 1: reparto voraz por ganancia marginal (Algoritmo 1 del informe)
# =====================================================================
def reparto_voraz(u, N, B):
    """u(i, x) = utilidad del nodo i si recibe x unidades (cóncava y creciente).
    Devuelve x[0..N-1] con sum(x) = B."""
    g = lambda i, x: u(i, x + 1) - u(i, x)        # ganancia marginal g_i(x)
    x = [0] * N                                   # línea 1
    H = [(-g(i, 0), i) for i in range(N)]         # líneas 2-3 (signo - => montículo de máximos)
    heapq.heapify(H)                              # línea 4, O(N)
    for _ in range(B):                            # línea 5
        _, i = heapq.heappop(H)                   # línea 6, O(log N)
        x[i] += 1                                 # línea 7
        heapq.heappush(H, (-g(i, x[i]), i))       # línea 8, O(log N)
    return x


def utilidad_log(w):
    """u_i(x) = w_i * ln(1 + x): creciente y cóncava, evaluable en O(1)."""
    return lambda i, x: w[i] * math.log1p(x)


def utilidad_total(u, x):
    return sum(u(i, xi) for i, xi in enumerate(x))


# =====================================================================
# PARTE 2: utilidad de cobertura
# =====================================================================
def f_cobertura(S, A):
    """f(A) = |unión de S[j], j en A|. Costo tau = O(sum_{j en A} |S[j]|)."""
    cubierto = set()
    for j in A:
        cubierto |= S[j]
    return len(cubierto)


# =====================================================================
# PARTE 2: selección exacta por programación dinámica (Algoritmo 2 del informe)
# =====================================================================
def seleccion_exacta(S, k):
    """Resuelve OPT(i, j, C) con memorización:
         OPT(i, j, C) = |C|                                           si j = 0
                      = -inf                                          si N - i < j
                      = max(OPT(i+1, j-1, C | S_i), OPT(i+1, j, C))   en otro caso
    i = próximo nodo por decidir, j = nodos que faltan, C = categorías cubiertas (máscara de bits;
    "C | S_i" es la unión).
    Devuelve (v*, A*, subproblemas): el óptimo, el grupo de menores índices que lo alcanza y
    cuántos subproblemas (i, j, C) distintos se resolvieron."""
    N = len(S)
    bit = {c: b for b, c in enumerate(sorted(set().union(*S), key=str))}
    M = [sum(1 << bit[c] for c in S[j]) for j in range(N)]       # S_j como máscara de bits
    memo = {}

    def opt(i, j, C):
        if j == 0:                                                # caso 1: cupo lleno
            return C.bit_count()
        if N - i < j:                                             # caso 2: no alcanzan los nodos
            return -math.inf
        if (i, j, C) not in memo:                                 # caso 3: subproblema nuevo
            memo[(i, j, C)] = max(opt(i + 1, j - 1, C | M[i]),    # incluir el nodo i
                                  opt(i + 1, j, C))               # no incluir el nodo i
        return memo[(i, j, C)]

    v = opt(0, k, 0)
    A, C, j = [], 0, k                                            # reconstrucción
    for i in range(N):
        if j > 0 and opt(i + 1, j - 1, C | M[i]) >= opt(i + 1, j, C):
            A.append(i)
            C |= M[i]
            j -= 1
    return v, A, len(memo)


def seleccion_exhaustiva(S, k):
    """Búsqueda exhaustiva (fuerza bruta), para verificar la cota y las pruebas: evalúa f en los C(N, k)
    subconjuntos en orden y devuelve el primero de valor máximo, (v*, A*)."""
    from itertools import combinations
    return max(((f_cobertura(S, A), list(A)) for A in combinations(range(len(S)), k)),
               key=lambda t: t[0])


# =====================================================================
# PARTE 2: selección voraz (Algoritmo 3 del informe)
# =====================================================================
def seleccion_voraz(S, k):
    """Devuelve (f(A), A, evaluaciones). Cada evaluación de la ganancia
    marginal cuesta tau = O(|S[j]|) gracias al conjunto 'cubierto'."""
    N = len(S)
    A, en_A, cubierto = [], [False] * N, set()
    evaluaciones = 0
    for _ in range(k):                                    # una vuelta por lugar del cupo
        mejor, mejor_delta = -1, -1
        for j in range(N):
            if not en_A[j]:                               # los que ya están en el grupo se saltan
                delta = len(S[j] - cubierto)              # Delta_j(A) = |S_j \ C(A)|
                evaluaciones += 1
                if delta > mejor_delta:
                    mejor, mejor_delta = j, delta
        A.append(mejor)
        en_A[mejor] = True
        cubierto |= S[mejor]
    return len(cubierto), A, evaluaciones


if __name__ == "__main__":
    # Ejemplo del informe (Parte 1)
    u = utilidad_log([10, 8, 7])
    print("Reparto voraz:", reparto_voraz(u, N=3, B=5))
    # Ejemplo del informe (Parte 2)
    S = [{1, 2, 3}, {3, 4}, {4, 5, 6}, {1, 4}]
    print("Exacto:", seleccion_exacta(S, 2))
    print("Voraz :", seleccion_voraz(S, 2))
    # Instancia donde el voraz no es óptimo
    S = [{1, 2, 3, 4}, {1, 2, 5}, {3, 4, 6}]
    print("Exacto:", seleccion_exacta(S, 2), " Voraz:", seleccion_voraz(S, 2))
