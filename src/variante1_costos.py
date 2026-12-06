"""
Variante 1 — Nodos con costos de participación distintos (budgeted maximum coverage).

Cada nodo j tiene un costo entero c_j > 0 y, en lugar del cupo k, hay un presupuesto de participación L:
    maximizar f(A) = |unión de S_j, j en A|   sujeto a   c(A) = sum_{j en A} c_j <= L.
Con costos el voraz simple ya no garantiza (1 - 1/e). Se implementan las dos versiones de
Khuller, Moss y Naor (1999), "The budgeted maximum coverage problem", Information Processing Letters 70(1):
  * voraz_modificado     (su Algoritmo 1): el mejor entre el voraz por razón ganancia/costo y el mejor
                          nodo individual. Garantía f >= (1/2)(1 - 1/e) f*.  O(N^2 s).
  * enumeracion_parcial  (su Algoritmo 2): el mejor grupo de 1 o 2 nodos, o el voraz por razón
                          completado desde cada grupo factible de 3 nodos. Garantía f >= (1 - 1/e) f*.  O(N^5 s).
  * seleccion_exacta_pd_costos: óptimo exacto por programación dinámica OPT(i, b, C), referencia.
La solución que se ENTREGA es la del voraz modificado (lo pide la guía de la segunda entrega), con
garantía (1/2)(1 - 1/e). La enumeración parcial (garantía 1 - 1/e, con límite de tiempo) y el óptimo
exacto se calculan como complemento para comparar. En la entrada de la segunda entrega
(casos/segunda_entrega/variante_1.json) solo hay selección, con presupuesto W; en la de la primera
entrega, además, la Parte 1 reparte B entre los elegidos (sin cambios).

Uso (desde la raíz):  python src/variante1_costos.py [casos...] [-o resultados/variante1_costos] [-r 5]
"""
import argparse
import glob
import heapq
import math
import os
import sys
from itertools import combinations

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion, ids, natural, log, error_de_caso, escribir_resumen, ms, conjunto_txt, reparto_txt, iniciar_log  # noqa: E402
from instancias import cargar_v1, aplica                   # noqa: E402
from solucion import f_cobertura, reparto_voraz_traza, LimiteExcedido  # noqa: E402

GARANTIA_MODIFICADO = 0.5 * (1 - 1 / math.e)   # ~ 0.316
GARANTIA_ENUMERACION = 1 - 1 / math.e          # ~ 0.632


def costo(c, A):
    """c(A) = suma de costos de los nodos de A."""
    return sum(c[j] for j in A)


def mascaras(S):
    """Cada S_j como entero (un bit por elemento del universo): la unión es OR y |.| es bit_count."""
    bit = {x: b for b, x in enumerate(sorted(set().union(*S), key=str))} if S else {}
    return [sum(1 << bit[x] for x in s) for s in S]


def voraz_razon(S, c, L, inicial=(), traza=None, M=None, perezoso=True):
    """Voraz por razón ganancia/costo con la regla de Khuller et al. (1999).

    Parte del grupo `inicial` (factible). En cada paso toma, entre los candidatos que quedan, el nodo j
    de mayor razón Delta_j(G) / c_j (empate: menor índice). Si cabe en el presupuesto (c(G) + c_j <= L)
    lo agrega; si no cabe, lo descarta para siempre y sigue con los demás (no se detiene). Termina
    cuando no quedan candidatos o cuando ningún candidato aporta categorías nuevas (por
    submodularidad, ya ninguno podrá aportar).

    Sin traza se usa una versión más rápida con el MISMO resultado: los conjuntos son máscaras de bits y
    los candidatos que ya no caben en lo que queda de L se quitan apenas dejan de caber (el presupuesto
    solo baja, así que nunca podrían agregarse y no cambian ninguna decisión).

    Args:
        S, c, L: categorías, costos y presupuesto de participación.
        inicial: nodos con los que se empieza (para la enumeración parcial).
        traza:   lista opcional; un dict por paso con paso, mejores (3 mejores candidatos con su Delta,
                 costo y razón), nodo, delta, costo, razon, accion ("agregado"/"descartado: no cabe"),
                 gasto y f_acumulada.
        M:       máscaras de bits de S (opcional; se calculan si no se dan).
        perezoso: sin traza, usar la versión rápida (por defecto). Con False se ejecuta el voraz directo
                 del Algoritmo (lo usan los experimentos para medir la cota O(N^2 s)).

    Returns:
        (G, f(G), c(G), evaluaciones): G en orden de inclusión; evaluaciones = cuántas Delta se calcularon.

    Complejidad: cada paso saca un candidato, así que hay a lo sumo N pasos de O(N) evaluaciones de
    Delta, cada una O(s) (o O(|U|/w) con máscaras): O(N^2 s).
    """
    if traza is None and perezoso:
        return _voraz_razon_rapido(mascaras(S) if M is None else M, c, L, inicial)
    G = list(inicial)
    en_G = set(G)
    cubierto = set().union(*(S[j] for j in G)) if G else set()
    gasto = costo(c, G)
    candidatos = [j for j in range(len(S)) if j not in en_G]
    evaluaciones, paso = 0, 0
    while candidatos:
        paso += 1
        valores = []
        for j in candidatos:
            d = len(S[j] - cubierto)
            evaluaciones += 1
            valores.append((d / c[j], d, j))
        mejor_r, mejor_d, mejor = max(valores, key=lambda t: (t[0], -t[2]))
        if mejor_d == 0:
            break
        candidatos.remove(mejor)
        cabe = gasto + c[mejor] <= L
        if cabe:
            G.append(mejor)
            cubierto |= S[mejor]
            gasto += c[mejor]
        if traza is not None:
            traza.append(dict(paso=paso, mejores=[dict(nodo=j, delta=d, costo=c[j], razon=r)
                                                  for r, d, j in sorted(valores, key=lambda t: (-t[0], t[2]))[:3]],
                              nodo=mejor, delta=mejor_d, costo=c[mejor], razon=mejor_r,
                              accion="agregado" if cabe else "descartado: no cabe",
                              gasto=gasto, f_acumulada=len(cubierto)))
    return G, len(cubierto), gasto, evaluaciones


def _voraz_razon_rapido(M, c, L, inicial=()):
    """Mismo resultado que voraz_razon sin traza, con evaluación perezosa (lazy greedy).

    Por submodularidad, la Delta de un candidato solo puede bajar a medida que G crece; por eso la razón
    guardada en el montículo es una cota superior de la actual. Se saca el primero, se recalcula su
    razón y, si sigue siendo la mayor (con el mismo desempate por menor índice), se decide sobre él; si
    no, se vuelve a meter con su valor nuevo. Los que no caben en lo que queda de L se descartan al
    salir, igual que en la regla de Khuller et al. El orden de las decisiones es el mismo del voraz
    directo, así que el grupo resultante es idéntico (se comprueba en pruebas/probar_variantes.py).
    """
    G = list(inicial)
    C = 0
    for j in G:
        C |= M[j]
    resto = L - sum(c[j] for j in G)
    en_G = set(G)
    H = []
    ev = 0
    for j in range(len(M)):
        if j not in en_G and c[j] <= resto:
            d = (M[j] & ~C).bit_count()
            ev += 1
            if d:
                H.append((-d / c[j], j))
    heapq.heapify(H)
    while H:
        r, j = heapq.heappop(H)
        if c[j] > resto:                                   # ya no cabe: se descarta para siempre
            continue
        d = (M[j] & ~C).bit_count()
        ev += 1
        if d == 0:
            continue
        nuevo = (-d / c[j], j)
        if H and nuevo > H[0]:                             # bajó y ya no es el mejor: se reinserta
            heapq.heappush(H, nuevo)
            continue
        G.append(j)
        C |= M[j]
        resto -= c[j]
    return G, C.bit_count(), L - resto, ev


def mejor_individual(S, c, L):
    """Nodo individual factible (c_j <= L) de mayor f({j}); empate: menor índice. None si ninguno cabe."""
    factibles = [j for j in range(len(S)) if c[j] <= L]
    if not factibles:
        return None, 0
    j = max(factibles, key=lambda j: (len(S[j]), -j))
    return j, len(S[j])


def voraz_modificado(S, c, L, traza=None):
    """Algoritmo 1 de Khuller et al. (1999): el mejor entre el voraz por razón y el mejor nodo individual.

    Returns:
        dict con A, f, costo, evaluaciones, y el detalle de ambos candidatos (voraz e individual).

    Garantía: f(A) >= (1/2)(1 - 1/e) f*.  Complejidad: O(N^2 s) (el voraz) + O(N s) (el individual).
    """
    G, fG, cG, ev = voraz_razon(S, c, L, traza=traza)
    j, fj = mejor_individual(S, c, L)
    usa_individual = j is not None and fj > fG
    A = [j] if usa_individual else G
    return dict(A=A, f=fj if usa_individual else fG, costo=costo(c, A), evaluaciones=ev + len(S),
                voraz=dict(A=G, f=fG, costo=cG), individual=dict(nodo=j, f=fj),
                gana="mejor nodo individual" if usa_individual else "voraz por razón")


LIMITE_ENUMERACION_S = 20.0      # la enumeración parcial es O(N^5 s): con entradas grandes se corta


def enumeracion_parcial(S, c, L, traza=None, tiempo_max=None):
    """Algoritmo 2 de Khuller et al. (1999): enumeración parcial más voraz por razón.

    H1 = mejor grupo factible de 1 o 2 nodos (evaluado directamente).
    H2 = mejor resultado de completar con voraz_razon cada grupo factible de exactamente 3 nodos.
    Devuelve el mejor entre H1 y H2 (en empate, el que se encontró primero).

    Args:
        traza: lista opcional; se guarda el voraz del grupo inicial ganador (si el ganador viene de H2).
        tiempo_max: segundos; si se superan, se deja de enumerar semillas y el resultado lleva
               completa=False (es un grupo factible, pero ya no tiene la garantía 1 - 1/e).

    Returns:
        dict con A, f, costo, semilla (grupo inicial de 3, o None si gana H1), grupos_1_2, grupos_3
        (cuántos se revisaron), evaluaciones de f/Delta y completa (si se revisaron todas las semillas).

    Garantía: f(A) >= (1 - 1/e) f*.  Complejidad: O(N^2) grupos de tamaño <= 2, O(N^3) semillas y un
    voraz O(N^2 s) por semilla: O(N^5 s).
    """
    import time
    t0 = time.perf_counter()
    completa = True
    N = len(S)
    M = mascaras(S)
    mejor = dict(A=[], f=0, costo=0, semilla=None)
    ev, n12, n3 = 0, 0, 0
    for r in (1, 2):
        for A in combinations(range(N), r):
            if costo(c, A) <= L:
                n12 += 1
                ev += 1
                fA = (M[A[0]] | M[A[-1]]).bit_count()
                if fA > mejor["f"]:
                    mejor = dict(A=list(A), f=fA, costo=costo(c, A), semilla=None)
    for A in combinations(range(N), 3):
        if tiempo_max is not None and n3 % 256 == 0 and time.perf_counter() - t0 > tiempo_max:
            completa = False
            break
        if costo(c, A) <= L:
            n3 += 1
            G, fG, cG, e = _voraz_razon_rapido(M, c, L, A)
            ev += e
            if fG > mejor["f"]:
                mejor = dict(A=G, f=fG, costo=cG, semilla=list(A))
    if traza is not None and mejor["semilla"] is not None:
        voraz_razon(S, c, L, inicial=mejor["semilla"], traza=traza)
    mejor.update(grupos_1_2=n12, grupos_3=n3, evaluaciones=ev, completa=completa)
    return mejor


def seleccion_exacta_pd_costos(S, c, L, limite=2_000_000):
    """Óptimo exacto con presupuesto de participación por programación dinámica (referencia).

        OPT(i, b, C) = |C|                                                  si i = N
                     = OPT(i+1, b, C)                                       si c_i > b
                     = max( OPT(i+1, b - c_i, C ∪ S_i),  OPT(i+1, b, C) )   en otro caso
    i = próximo nodo por decidir, b = presupuesto de participación que queda, C = categorías cubiertas
    (máscara de bits). Óptimo = OPT(0, L, vacío). Es la misma idea de la Parte 2 con b en lugar de j.

    Returns:
        (f*, A*, subproblemas) o None si se superó `limite`.

    Complejidad: Theta(sigma + P ceil(|U|/w)), sigma = sum |S_j| <= N s, con P <= N (L+1) 2^|U| subproblemas: pseudo-polinomial en L
    y exponencial en |U| en el peor caso (el problema es NP-difícil).
    """
    N = len(S)
    bit = {x: b for b, x in enumerate(sorted(set().union(*S), key=str))}
    M = [sum(1 << bit[x] for x in S[j]) for j in range(N)]
    memo = {}

    def opt(i, b, C):
        if i == N:
            return C.bit_count()
        clave = (i, b, C)
        v = memo.get(clave)
        if v is None:
            if len(memo) >= limite:
                raise LimiteExcedido
            v = opt(i + 1, b, C)
            if c[i] <= b:
                v = max(opt(i + 1, b - c[i], C | M[i]), v)
            memo[clave] = v
        return v

    profundidad = sys.getrecursionlimit()
    sys.setrecursionlimit(max(profundidad, N + 100))
    try:
        f_opt = opt(0, L, 0)
        A, C, b = [], 0, L
        for i in range(N):
            if c[i] <= b and opt(i + 1, b - c[i], C | M[i]) >= opt(i + 1, b, C):
                A.append(i)
                C |= M[i]
                b -= c[i]
    except LimiteExcedido:
        return None
    finally:
        sys.setrecursionlimit(profundidad)
    return f_opt, A, len(memo)


def seleccion_exacta_rp_costos(S, c, L, inicial=None, limite=2_000_000, tiempo_max=30.0):
    """Óptimo exacto por ramificación y poda (respaldo cuando la PD supera su límite de subproblemas).

    Se decide nodo por nodo (orden: mayor razón |S_j|/c_j primero), primero incluyéndolo y luego no.
    Cota superior de una rama con categorías cubiertas C y presupuesto restante b:
        |C| + mochila fraccionaria con valores Delta_j(C) = |S_j \\ C| y pesos c_j sobre los nodos que faltan,
    válida porque f(C ∪ R) <= |C| + sum_{j en R} Delta_j(C) (submodularidad) y la mochila fraccionaria
    acota a la entera. Si la cota no supera al mejor conocido, la rama se poda.

    Returns:
        (f*, A*, nodos explorados) o None si se superó `limite` nodos o `tiempo_max` segundos.
    Complejidad: exponencial en el peor caso (2^N hojas); O(N log N) por nodo para la cota.
    """
    import time
    N = len(S)
    M = mascaras(S)
    orden = sorted(range(N), key=lambda j: (-len(S[j]) / c[j], j))
    mejor = [0, []]
    if inicial is not None:
        mejor = [f_cobertura(S, inicial), sorted(inicial)]
    elegidos, cont, t0 = [], [0], time.perf_counter()

    def cota(t, C, b):
        items = sorted(((M[j] & ~C).bit_count(), c[j]) for j in orden[t:] if c[j] <= b)
        items = sorted(((d, w) for d, w in items if d), key=lambda dw: -dw[0] / dw[1])
        val, resto = C.bit_count(), b
        for d, w in items:
            if w <= resto:
                val += d
                resto -= w
            else:
                return val + d * resto / w
        return val

    def rec(t, C, b):
        cont[0] += 1
        if cont[0] > limite or (cont[0] % 4096 == 0 and time.perf_counter() - t0 > tiempo_max):
            raise LimiteExcedido
        f = C.bit_count()
        if f > mejor[0]:
            mejor[0], mejor[1] = f, sorted(elegidos)
        if t == N or cota(t, C, b) <= mejor[0]:
            return
        j = orden[t]
        if c[j] <= b and M[j] & ~C:
            elegidos.append(j)
            rec(t + 1, C | M[j], b - c[j])
            elegidos.pop()
        rec(t + 1, C, b)

    profundidad = sys.getrecursionlimit()
    sys.setrecursionlimit(max(profundidad, N + 100))
    try:
        rec(0, 0, L)
    except LimiteExcedido:
        return None
    finally:
        sys.setrecursionlimit(profundidad)
    return mejor[0], mejor[1], cont[0]


def referencia_exacta(S, c, L, inicial=None):
    """Óptimo de referencia: programación dinámica OPT(i, b, C); si supera su límite, ramificación y poda.

    Returns: (f*, A*, contador, método) o None si ninguno terminó dentro de sus límites.
    """
    r = seleccion_exacta_pd_costos(S, c, L)
    if r is not None:
        return r + ("programación dinámica OPT(i, b, C)",)
    r = seleccion_exacta_rp_costos(S, c, L, inicial)
    if r is not None:
        return r + ("ramificación y poda (la PD superó su límite de subproblemas)",)
    return None


def resolver(inst, traza_sel=None, traza_rep=None):
    """Solución entregada (guía de la segunda entrega): el voraz modificado de Khuller et al. (1999), es
    decir, el mejor entre el voraz por razón Delta/c y el mejor nodo individual, con garantía (1/2)(1 - 1/e).
    Si la entrada pide reparto (formato de la primera entrega), B se reparte entre los elegidos con la
    Parte 1. Devuelve (selección, x)."""
    sel = voraz_modificado(inst.S, inst.costos, inst.L, traza_sel)
    x = None
    if inst.reparto is not None:
        r = inst.reparto
        x = reparto_voraz_traza([r["coef"][j] for j in sel["A"]], r["B"], traza_rep, r["utilidad"])
    return sel, x


def verificar(inst, mod, enum, x, tr_rep, ref):
    """Chequeos calculados de la Variante 1. Devuelve la lista de chequeos."""
    c, L, N, et = inst.costos, inst.L, len(inst.S), inst.etiqueta_L
    cs = []
    for nombre, r in (("voraz modificado (entregado)", mod), ("enumeración parcial (complemento)", enum)):
        A = r["A"]
        cs.append(chk(f"{nombre}: costo de participación c(A) <= {et}", f"<= {L}", costo(c, A), costo(c, A) <= L))
        valido = len(set(A)) == len(A) and all(0 <= j < N for j in A)
        cs.append(chk(f"{nombre}: nodos distintos y válidos", "sí", "sí" if valido else "no", valido))
        cs.append(chk(f"{nombre}: f(A) recalculada desde cero", r["f"], f_cobertura(inst.S, A),
                      f_cobertura(inst.S, A) == r["f"]))
    esperado = max(mod["voraz"]["f"], mod["individual"]["f"])
    cs.append(chk("voraz modificado = máx(voraz por razón, mejor individual)", esperado, mod["f"], mod["f"] == esperado))
    if x is not None:
        B = inst.reparto["B"]
        cs.append(chk("Σ x = B (reparto entre los elegidos)", B, sum(x), sum(x) == B))
        cs.append(chk("x_i entero >= 0", "sí", "sí" if all(isinstance(v, int) and v >= 0 for v in x) else "no",
                      all(isinstance(v, int) and v >= 0 for v in x)))
        g = [t["ganancia"] for t in tr_rep]
        nc = all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))
        cs.append(chk("ganancias del reparto no crecientes", "sí", "sí" if nc else "no", nc))
    if ref is not None:
        f_opt, A_opt = ref[0], ref[1]
        cs.append(chk(f"óptimo exacto: c(A*) <= {et} y f(A*) recalculada = f*", f_opt, f_cobertura(inst.S, A_opt),
                      costo(c, A_opt) <= L and f_cobertura(inst.S, A_opt) == f_opt))
        cs.append(chk("f* >= f(voraz modificado) y f* >= f(enumeración parcial)", f">= {max(mod['f'], enum['f'])}",
                      f_opt, f_opt >= max(mod["f"], enum["f"])))
        cs.append(chk("garantía voraz modificado: f >= (1/2)(1-1/e) f*", f">= {GARANTIA_MODIFICADO * f_opt:.3f}",
                      mod["f"], mod["f"] >= GARANTIA_MODIFICADO * f_opt - EPS))
        if enum["completa"]:
            cs.append(chk("garantía enumeración parcial: f >= (1-1/e) f*", f">= {GARANTIA_ENUMERACION * f_opt:.3f}",
                          enum["f"], enum["f"] >= GARANTIA_ENUMERACION * f_opt - EPS))
    return cs


def _razon(f, f_opt):
    return 1.0 if not f_opt else f / f_opt


def ejecutar_caso(ruta, repeticiones):
    """Resuelve un caso, mide tiempos y verifica. Devuelve (inst, salida, traza, md).

    Se entrega el voraz modificado (con su reparto si la entrada lo pide). La enumeración parcial
    (garantía 1 - 1/e) y el óptimo exacto se calculan como complemento, con límites de tiempo.
    """
    inst = cargar_v1(ruta)
    S, c, L = inst.S, inst.costos, inst.L
    caja = {}
    t_mod, _ = medir(lambda: caja.__setitem__("mod", resolver(inst)), repeticiones)
    t_enum, _ = medir(lambda: caja.__setitem__("enum", enumeracion_parcial(S, c, L, tiempo_max=LIMITE_ENUMERACION_S)),
                      repeticiones)
    enum = caja["enum"]
    tr_mod, tr_enum, tr_rep = [], [], []
    mod, x = resolver(inst, tr_mod, tr_rep)
    if enum["semilla"] is not None:                       # la traza solo repite el voraz de la semilla ganadora
        voraz_razon(S, c, L, inicial=enum["semilla"], traza=tr_enum)
    mejor_A = mod["A"] if mod["f"] >= enum["f"] else enum["A"]
    t_ref, _ = medir(lambda: caja.__setitem__("ref", referencia_exacta(S, c, L, mejor_A)), 1)
    ref = caja["ref"]
    cs = verificar(inst, mod, enum, x, tr_rep, ref)
    ok = all(v["cumple"] for v in cs)

    def resumen(r):
        return dict(A=ids(inst, r["A"]), f=r["f"], costo=r["costo"])

    universo = sorted(set().union(*S), key=str) if S else []
    salida = dict(
        version=version(), variante="1: costos de participación (Khuller et al., 1999)", caso=inst.nombre,
        formato_entrada=inst.formato,
        parametros=dict(N=len(S), presupuesto_participacion=L, nombre_en_la_entrada=inst.etiqueta_L,
                        tamano_universo=len(universo), costos=dict(zip(inst.ids, c)), origen_costos=inst.origen_costos,
                        f="f(A) = |unión de los conjuntos de los nodos de A|"),
        entorno=entorno(),
        tiempo=dict(voraz_modificado_mediana_s=t_mod, enumeracion_parcial_mediana_s=t_enum,
                    exacto_s=t_ref, repeticiones=repeticiones,
                    medicion="mediana de las repeticiones con time.perf_counter, sin traza ni verificación; "
                             "el voraz modificado incluye el reparto si la entrada lo pide"),
        solucion_entregada=dict(metodo="voraz modificado: mejor entre el voraz por razón Δ/c y el mejor nodo individual",
                                garantia="f(A) >= (1/2)(1 - 1/e) f* ≈ 0.316 f*", **resumen(mod)),
        seleccion=dict(
            voraz_modificado=dict(resumen(mod), garantia="(1/2)(1-1/e) ≈ 0.316", gana=mod["gana"],
                                  voraz_por_razon=dict(A=ids(inst, mod["voraz"]["A"]), f=mod["voraz"]["f"],
                                                       costo=mod["voraz"]["costo"]),
                                  mejor_individual=dict(nodo=None if mod["individual"]["nodo"] is None else
                                                        inst.ids[mod["individual"]["nodo"]], f=mod["individual"]["f"])),
            enumeracion_parcial=dict(resumen(enum), garantia="1-1/e ≈ 0.632 (si completa)", completa=enum["completa"],
                                     limite_s=LIMITE_ENUMERACION_S,
                                     semilla=None if enum["semilla"] is None else ids(inst, enum["semilla"]),
                                     grupos_1_2=enum["grupos_1_2"], grupos_3=enum["grupos_3"],
                                     evaluaciones=enum["evaluaciones"]),
            entregada="voraz_modificado"),
        referencia_exacta=dict(metodo="programación dinámica y ramificación y poda", calculada=False,
                               motivo="ambos superaron sus límites (2·10⁶ subproblemas o nodos, 30 s)") if ref is None else
        dict(metodo=ref[3], calculada=True, f_optimo=ref[0], A=ids(inst, ref[1]),
             costo=costo(c, ref[1]), subproblemas_o_nodos=ref[2],
             razon_voraz_modificado=_razon(mod["f"], ref[0]), razon_enumeracion=_razon(enum["f"], ref[0])),
        verificacion=cs, restricciones_ok=ok)
    if x is not None:
        u = inst.reparto["u"]
        salida["reparto"] = dict(B=inst.reparto["B"], funcion_utilidad=inst.reparto["descripcion"],
                                 x=dict(zip(ids(inst, mod["A"]), x)),
                                 utilidad_total=sum(u(j, xi) for j, xi in zip(mod["A"], x)))
    traza = dict(version=version(), caso=inst.nombre, voraz_por_razon=tr_mod,
                 enumeracion_parcial_semilla_ganadora=tr_enum, reparto=tr_rep, verificacion=cs)
    return inst, salida, traza, traza_md(inst, mod, enum, x, tr_mod, tr_enum, tr_rep, ref, salida)


def _tabla_voraz(inst, tr):
    filas = []
    for t in tr:
        mej = ", ".join(f"{inst.ids[m['nodo']]} ({m['delta']}/{m['costo']}={m['razon']:.2f})" for m in t["mejores"])
        filas.append([t["paso"], mej, inst.ids[t["nodo"]], t["delta"], t["costo"], f"{t['razon']:.3f}",
                      t["accion"], t["gasto"], t["f_acumulada"]])
    return tabla(["Paso", "3 mejores razones Δ/c", "Nodo", "Δ", "c", "Δ/c", "Acción", "c(G)", "f(G)"], filas)


def traza_md(inst, mod, enum, x, tr_mod, tr_enum, tr_rep, ref, salida):
    """Traza legible de la Variante 1."""
    c, L, et = inst.costos, inst.L, inst.etiqueta_L
    t = salida["tiempo"]
    L_ = [f"# Variante 1 — costos de participación · caso {inst.nombre} (versión {version()})", "",
          f"N = {len(inst.S)}, presupuesto de participación {et} = {L}, universo de {salida['parametros']['tamano_universo']} "
          f"elementos. Costos: {inst.origen_costos}. f(A) = número de elementos distintos que cubren los nodos de A.", ""]
    L_ += tabla(["Nodo", "Costo c_j", "Cubre", "|S_j|"],
                [[i, cj, ", ".join(sorted(s, key=natural)) or "(vacío)", len(s)] for i, cj, s in zip(inst.ids, c, inst.S)])
    L_ += ["", f"**Solución entregada (voraz modificado): A = {ids(inst, mod['A'])}, f(A) = {mod['f']}, "
           f"c(A) = {mod['costo']} ≤ {et} = {L}.**", "",
           f"**Tiempos** (mediana de hasta {t['repeticiones']} repeticiones, time.perf_counter, sin traza): "
           f"voraz modificado{' + reparto' if x is not None else ''} {t['voraz_modificado_mediana_s'] * 1e3:.3f} ms; "
           f"enumeración parcial {t['enumeracion_parcial_mediana_s'] * 1e3:.3f} ms; "
           f"óptimo exacto (1 ejecución) {t['exacto_s'] * 1e3:.3f} ms.", "",
           "## 1. Voraz modificado (Khuller et al., 1999, Algoritmo 1) — garantía (1/2)(1−1/e) · SOLUCIÓN ENTREGADA", "",
           f"Voraz por razón Δ/c: en cada paso se toma el candidato de mayor razón; si no cabe en {et} se descarta "
           "y se sigue con los demás. Termina cuando ningún candidato aporta elementos nuevos.", ""]
    L_ += _tabla_voraz(inst, tr_mod) if tr_mod else ["Ningún nodo aporta elementos nuevos o ninguno cabe."]
    L_ += ["", f"Voraz por razón: {ids(inst, mod['voraz']['A'])}, f = {mod['voraz']['f']}, c = {mod['voraz']['costo']}. "
           f"Mejor nodo individual: {None if mod['individual']['nodo'] is None else inst.ids[mod['individual']['nodo']]}"
           f" con f = {mod['individual']['f']}. **Gana: {mod['gana']}** → A = {ids(inst, mod['A'])}, f(A) = {mod['f']}.", "",
           "## 2. Enumeración parcial (Khuller et al., 1999, Algoritmo 2) — garantía 1−1/e · complemento", "",
           f"Se evaluaron {enum['grupos_1_2']} grupos factibles de 1 o 2 nodos y se completó con el voraz por razón "
           f"cada uno de los {enum['grupos_3']} grupos factibles de 3 nodos ({enum['evaluaciones']} evaluaciones de f/Δ)."
           + ("" if enum["completa"] else f" **Se cortó a los {LIMITE_ENUMERACION_S:g} s: no revisó todas las semillas, "
              "así que su resultado no tiene la garantía 1−1/e.**"), ""]
    if enum["semilla"] is None:
        L_ += [f"Gana un grupo de 1 o 2 nodos: A = {ids(inst, enum['A'])}.", ""]
    else:
        L_ += [f"Gana el grupo inicial {ids(inst, enum['semilla'])}; su voraz por razón:", ""]
        L_ += _tabla_voraz(inst, tr_enum)
        L_ += [""]
    L_ += [f"Enumeración parcial: A = {ids(inst, enum['A'])}, f(A) = {enum['f']}, c(A) = {enum['costo']}.", ""]
    if ref is None:
        L_ += ["**Óptimo exacto:** no calculado (la programación dinámica y la ramificación y poda superaron sus "
               "límites). La garantía del voraz modificado sigue valiendo, pero no se puede medir la razón.", ""]
    else:
        L_ += [f"**Óptimo exacto ({ref[3]}):** A* = {ids(inst, ref[1])}, f* = {ref[0]}, "
               f"c(A*) = {costo(c, ref[1])}; {ref[2]} subproblemas o nodos. Razones: voraz modificado "
               f"{_razon(mod['f'], ref[0]):.4f} (cota 0.3161), enumeración parcial {_razon(enum['f'], ref[0]):.4f} "
               "(cota 0.6321).", ""]
    n = 3
    if x is not None:
        L_ += ["## 3. Reparto de B entre los elegidos (Parte 1, sin cambios)", ""]
        filas = [[r["paso"], inst.ids[mod["A"][r["nodo"]]], f"{r['ganancia']:.4f}", r["x_nodo"],
                  f"{r['proxima_ganancia']:.4f}" if r["proxima_ganancia"] is not None else "—"] for r in tr_rep]
        L_ += tabla(["Unidad", "Nodo", "Ganancia", "x del nodo", "Siguiente ganancia"], filas)
        L_ += ["", "Reparto final: " + ", ".join(f"{inst.ids[j]}={xi}" for j, xi in zip(mod["A"], x))
               + f"; utilidad total = {salida['reparto']['utilidad_total']:.4f}.", ""]
        n = 4
    L_ += [f"## {n}. Verificación de restricciones", ""]
    L_ += tabla_verificacion(salida["verificacion"])
    return "\n".join(L_) + "\n"


def ejecutar(rutas, salida_dir, repeticiones=5):
    """Ejecuta la Variante 1 sobre varios casos; escribe resultados y resumen. Devuelve True si todo cumple.
    Un caso con error se registra y no detiene a los demás."""
    filas, todo_ok = [], True
    for ruta in rutas:
        try:
            inst, salida, traza, md = ejecutar_caso(ruta, repeticiones)
        except Exception as e:                                        # noqa: BLE001 — se informa y se sigue
            error_de_caso("Variante 1", ruta, e)
            filas.append([os.path.basename(ruta), "", "", "ERROR", "", "", "", "", f"{type(e).__name__}: {e}"])
            todo_ok = False
            continue
        escribir(os.path.join(salida_dir, inst.nombre), salida, traza, md)
        r, s, t = salida["referencia_exacta"], salida["seleccion"], salida["tiempo"]
        mod = s["voraz_modificado"]
        ok = "OK" if salida["restricciones_ok"] else "FALLAN"
        filas.append([inst.nombre, len(inst.S), f"{inst.etiqueta_L} = {inst.L}", conjunto_txt(mod["A"]), mod["f"],
                      mod["costo"], f"{t['voraz_modificado_mediana_s'] * 1e3:.3f}",
                      f"{s['enumeracion_parcial']['f']}" + ("" if s["enumeracion_parcial"]["completa"] else " (cortada)"),
                      r.get("f_optimo", "no calculado"), ok])
        todo_ok &= salida["restricciones_ok"]
        log(f"[Variante 1] {inst.nombre} (N = {len(inst.S)}, {inst.etiqueta_L} = {inst.L}) | entregada (voraz modificado): "
            f"A = {conjunto_txt(mod['A'])}, f = {mod['f']}, costo = {mod['costo']} | tiempo = {ms(t['voraz_modificado_mediana_s'])}"
            f" | enumeración parcial f = {s['enumeracion_parcial']['f']} | óptimo f* = {r.get('f_optimo', 'no calculado')}"
            + (f" | reparto: {reparto_txt(salida['reparto']['x'])}, U = {salida['reparto']['utilidad_total']:.4f}"
               if "reparto" in salida else "") + f" | restricciones: {ok}")
    escribir_resumen(salida_dir, "Variante 1 — costos de participación",
                     ["Caso", "N", "Presupuesto", "A entregado (voraz modificado)", "f(A)", "c(A)", "Tiempo (ms)",
                      "f enumeración parcial", "f óptimo", "Restricciones"], filas,
                     ["Solución entregada: voraz modificado (Khuller et al., 1999), garantía (1/2)(1−1/e). "
                      "Tiempo = mediana de las repeticiones, sin traza."])
    return todo_ok


def archivos(entradas, variante=None):
    """Expande carpetas a sus .json (también en subcarpetas). Con `variante` (0 base, 1, 2, 3) deja solo
    los archivos que traen los datos de esa variante (instancias.aplica)."""
    out = []
    for e in entradas:
        out += sorted(glob.glob(os.path.join(e, "**", "*.json"), recursive=True)) if os.path.isdir(e) else [e]
    return [r for r in out if variante is None or aplica(r, variante)]


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")])
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados", "variante1_costos"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5)
    a = ap.parse_args()
    iniciar_log(a.salida, "Variante 1")
    try:
        ok = ejecutar(archivos(a.entradas, 1), a.salida, a.repeticiones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
