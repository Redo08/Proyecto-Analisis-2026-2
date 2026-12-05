"""
Variante 3 — Nodos relacionados entre sí (grafo de influencia).

Los participantes A forman un grafo G. p_ij es el peso de la arista {i, j}: 1 si la entrada solo dice que
son vecinos (segunda entrega, fórmula del enunciado) o peso_influencia si la entrada trae pesos; 0 si no
son vecinos. x_i <= tope_i (presupuesto_total_nodo, o hasta donde llega su tabla de utilidad).

  Aditivo:      U_i(x) = u_i(x_i) + gamma * sum_{j vecino de i} p_ij h(x_j),   h creciente y cóncava, h(0)=0.
                Agrupando por j:  U(x) = sum_j v_j(x_j)  con  v_j(x) = u_j(x) + gamma * pi_j * h(x),
                pi_j = sum_{i vecino de j} p_ij (con p = 1, pi_j es el grado de j). Cada v_j es cóncava y
                creciente => el voraz de la Parte 1 (con topes) aplicado a v_j es ÓPTIMO.  O(n + |E| + B log n).

  Competencia:  U_i(x) = u_i(x_i) * (1 - gamma * sum_{j vecino de i} p_ij x_j / B),   0 <= gamma <= 1.
                U no es separable y el voraz NO es óptimo (contraejemplos en el informe y en la entrada de
                la segunda entrega). Se comparan:
                  * voraz de la Parte 1 que ignora la competencia;
                  * voraz consciente (por ganancia total): da cada unidad al nodo que más aumenta U, contando
                    lo que pierden sus vecinos; se detiene si ninguna unidad aumenta U.  O(B (n + |E|));
                  * heurística propuesta: búsqueda local con movimientos de BLOQUE (pasar m unidades de un nodo
                    a otro, agregar m o quitar m) mientras mejore U, desde varios arranques: el voraz consciente,
                    el voraz que ignora la competencia y el presupuesto concentrado en cada uno de los 10 nodos
                    más valiosos; se queda con el mejor;
                  * óptimo exacto por ramificación y poda (referencia), con límite de nodos explorados.

Uso (desde la raíz):  python src/variante3_grafo.py [casos...] [-o resultados/variante3_grafo]
"""
import argparse
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion, ids  # noqa: E402
from instancias import cargar_v3, precondiciones_tabla, H_FUNC   # noqa: E402
from solucion import reparto_voraz_general, f_cobertura          # noqa: E402
from variante1_costos import archivos                            # noqa: E402

H = H_FUNC                       # se conserva el nombre para las pruebas y los experimentos
LIMITE_EXACTO = 2_000_000


class Grafo:
    """Vista del grafo restringida a los participantes A (índices locales 0..n-1)."""

    def __init__(self, peso, A):
        self.A = list(A)
        self.n = len(A)
        self.vec = [[(b, peso[i][j]) for b, j in enumerate(A) if j != i and peso[i][j] > 0] for i in A]
        self.aristas = sum(len(v) for v in self.vec) // 2

    def pi(self):
        """pi[m] = suma de los pesos de las aristas de A[m] dentro de A (el grado, si los pesos son 1)."""
        return [sum(p for _, p in v) for v in self.vec]


def _topes(inst, n):
    return [inst.B] * n if inst.topes is None else [min(inst.topes[i], inst.B) for i in inst.A]


# --------------------------------------------------------------------------- caso aditivo
def utilidad_aditiva_definicion(u, h, G, x, gamma):
    """U(x) según la definición, nodo por nodo: sum_i [u_i(x_i) + gamma sum_{j vecino} p_ij h(x_j)]."""
    return sum(u(G.A[a], x[a]) + gamma * sum(p * h(x[b]) for b, p in G.vec[a]) for a in range(G.n))


def reparto_aditivo(u, h, G, B, gamma, topes, traza=None):
    """Voraz de la Parte 1 (con topes) sobre v_j(x) = u_j(x) + gamma pi_j h(x). Óptimo (Teorema de separabilidad).

    Complejidad: O(n + |E|) para pi + O(n + B log n) para el voraz.
    """
    pi = G.pi()
    v = lambda m, y: u(G.A[m], y) + gamma * pi[m] * h(y)
    x = reparto_voraz_general(lambda m, y: v(m, y + 1) - v(m, y), G.n, B, topes, traza)
    return x, pi


def optimo_separable(v, n, B, topes):
    """max sum_m v(m, x_m) con 0 <= x_m <= topes[m] y sum x <= B, por programación dinámica (mochila acotada).

    No supone concavidad, así que sirve para verificar el voraz del aditivo. O(n B max(tope)).
    """
    NEG = float("-inf")
    mejor = [0.0] + [NEG] * B                    # mejor[b] = mejor valor usando exactamente b unidades
    eleccion = []
    for m in range(n):
        nuevo, el = [NEG] * (B + 1), [0] * (B + 1)
        for b in range(B + 1):
            if mejor[b] == NEG:
                continue
            for y in range(0, min(topes[m], B - b) + 1):
                val = mejor[b] + v(m, y)
                if val > nuevo[b + y] + EPS:
                    nuevo[b + y], el[b + y] = val, y
        mejor = nuevo
        eleccion.append(el)
    b = max(range(B + 1), key=lambda t: (mejor[t], -t))
    valor, x = mejor[b], [0] * n
    for m in range(n - 1, -1, -1):
        x[m] = eleccion[m][b]
        b -= x[m]
    return valor, x


# --------------------------------------------------------------------------- caso de competencia
def utilidad_competencia(u, G, x, gamma, B):
    """U(x) = sum_i u_i(x_i) (1 - gamma sum_{j vecino} p_ij x_j / B).  O(n + |E|)."""
    return sum(u(G.A[a], x[a]) * (1 - gamma * sum(p * x[b] for b, p in G.vec[a]) / B) for a in range(G.n))


def _cambio(u, G, x, s, gamma, B, cambios):
    """Cambio de U si x[c] += d para cada (c, d) de `cambios`. Solo mira los nodos tocados y sus vecinos: O(grado)."""
    afect = set(cambios)
    for c in cambios:
        afect.update(b for b, _ in G.vec[c])
    tot = 0.0
    for a in afect:
        ds = sum(p * cambios[b] for b, p in G.vec[a] if b in cambios)
        xa = x[a] + cambios.get(a, 0)
        tot += u(G.A[a], xa) * (1 - gamma * (s[a] + ds) / B) - u(G.A[a], x[a]) * (1 - gamma * s[a] / B)
    return tot


def _s(G, x):
    return [sum(p * x[b] for b, p in G.vec[a]) for a in range(G.n)]


def voraz_ignora(u, G, B, topes):
    """Voraz de la Parte 1 con las ganancias de u, sin mirar la competencia."""
    return reparto_voraz_general(lambda m, y: u(G.A[m], y + 1) - u(G.A[m], y), G.n, B, topes)


def voraz_consciente(u, G, B, gamma, topes, traza=None):
    """Da cada unidad al nodo que más aumenta U (contando la competencia); se detiene si ninguna mejora.

    Ganancia de dar una unidad al nodo a:
        Delta_a = [u_a(x_a+1) - u_a(x_a)] (1 - gamma s_a / B)  -  (gamma / B) sum_{j vecino} p_aj u_j(x_j)
    (lo que gana a, menos lo que pierden sus vecinos porque x_a crece).

    Complejidad: B pasos de O(n + |E|): O(B (n + |E|)).
    """
    n = G.n
    x = [0] * n
    s = [0.0] * n
    U = 0.0
    for paso in range(1, B + 1):
        deltas = []
        for a in range(n):
            if x[a] >= topes[a]:
                deltas.append(None)
                continue
            du = u(G.A[a], x[a] + 1) - u(G.A[a], x[a])
            pierden = sum(p * u(G.A[b], x[b]) for b, p in G.vec[a])
            deltas.append(du * (1 - gamma * s[a] / B) - gamma * pierden / B)
        cand = [a for a in range(n) if deltas[a] is not None]
        if not cand:
            break
        a = max(cand, key=lambda m: (deltas[m], -m))
        if deltas[a] <= EPS:
            break
        x[a] += 1
        U += deltas[a]
        for b, p in G.vec[a]:
            s[b] += p
        if traza is not None:
            traza.append(dict(paso=paso, deltas=deltas, nodo=a, ganancia=deltas[a], x_nodo=x[a], U=U))
    return x


def busqueda_local(u, G, B, gamma, topes, x0, traza=None, max_iter=None):
    """Mejora x0 con movimientos de bloque mientras aumenten U; aplica el mejor movimiento de cada iteración.

    Movimientos (m >= 1 unidades): transferir m de a a b, agregar m a b (si sobra presupuesto) o quitar m a a,
    siempre dentro de los topes. Con m = 1 son los movimientos de una unidad; los de bloque permiten pasar
    todo el presupuesto de un nodo a otro de una vez, que es lo que necesita el contraejemplo de la entrada
    (dos unidades en N10 -> dos unidades en N09), donde ningún movimiento de una sola unidad mejora.

    Complejidad: una iteración prueba O(n^2 B) movimientos y evalúa cada uno en O(grado) con _cambio; a lo
    sumo max_iter (= B n por defecto) iteraciones. Termina porque U crece estrictamente y hay finitos repartos.
    """
    n = G.n
    x = list(x0)
    max_iter = B * n if max_iter is None else max_iter
    U = utilidad_competencia(u, G, x, gamma, B)
    for it in range(1, max_iter + 1):
        s = _s(G, x)
        libre = B - sum(x)
        mejor = None
        for a in range(-1, n):                        # a = -1: agregar (no sale de ningún nodo)
            for b in range(-1, n):                    # b = -1: quitar (no entra a ningún nodo)
                if a == b:
                    continue
                if a == -1:
                    mmax = min(libre, topes[b] - x[b])
                elif b == -1:
                    mmax = x[a]
                else:
                    mmax = min(x[a], topes[b] - x[b])
                for m in range(1, mmax + 1):
                    cambios = {}
                    if a >= 0:
                        cambios[a] = -m
                    if b >= 0:
                        cambios[b] = m
                    d = _cambio(u, G, x, s, gamma, B, cambios)
                    if d > EPS and (mejor is None or d > mejor[0] + EPS):
                        mejor = (d, a, b, m)
        if mejor is None:
            break
        d, a, b, m = mejor
        if a >= 0:
            x[a] -= m
        if b >= 0:
            x[b] += m
        U += d
        if traza is not None:
            tipo = "agregar" if a == -1 else "quitar" if b == -1 else "transferir"
            traza.append(dict(iteracion=it, movimiento=tipo, unidades=m, desde=None if a == -1 else a,
                              hacia=None if b == -1 else b, x=list(x), U=U))
    return x


ARRANQUES_CONCENTRADOS = 10


def arranques(u, G, B, topes, r=ARRANQUES_CONCENTRADOS):
    """Puntos de partida adicionales de la búsqueda local: el voraz que ignora la competencia y, para los r nodos
    con mayor u_i(min(tope_i, B)), el reparto que pone todo lo que cabe en ese nodo (con competencia fuerte el
    óptimo suele concentrar el presupuesto en nodos no vecinos, y la búsqueda local parte de ahí)."""
    out = [("voraz que ignora la competencia", voraz_ignora(u, G, B, topes))]
    mejores = sorted(range(G.n), key=lambda a: (-u(G.A[a], min(topes[a], B)), a))[:r]
    for a in mejores:
        x = [0] * G.n
        x[a] = min(topes[a], B)
        out.append((f"todo en {a}", x))
    return out


def heuristica_competencia(u, G, B, gamma, topes, traza_voraz=None, traza_local=None, r=ARRANQUES_CONCENTRADOS):
    """Heurística propuesta: búsqueda local (movimientos de bloque) desde varios puntos de partida.

    1. voraz consciente -> búsqueda local (es la que se traza);
    2. la misma búsqueda local desde los arranques de `arranques` (voraz que ignora la competencia y
       presupuesto concentrado en cada uno de los r nodos más valiosos).
    Devuelve (x del voraz consciente, mejor x encontrado). Si gana otro arranque, se anota en traza_local.

    Complejidad: (r + 2) búsquedas locales; cada una O(I n^2 B grado), I iteraciones (<= B n).
    """
    x0 = voraz_consciente(u, G, B, gamma, topes, traza_voraz)
    mejor = busqueda_local(u, G, B, gamma, topes, x0, traza_local)
    Um = utilidad_competencia(u, G, mejor, gamma, B)
    for nombre, xi in arranques(u, G, B, topes, r):
        tr = [] if traza_local is not None else None
        y = busqueda_local(u, G, B, gamma, topes, xi, tr)
        Uy = utilidad_competencia(u, G, y, gamma, B)
        if Uy > Um + EPS:
            mejor, Um = y, Uy
            if traza_local is not None:
                etiqueta = nombre if not nombre.startswith("todo en") else f"todo el presupuesto en {G.A[int(nombre.split()[-1])]}"
                traza_local[:] = [dict(iteracion=0, movimiento=f"arranque: {etiqueta}", unidades=sum(xi), desde=None,
                                       hacia=None, x=list(xi), U=utilidad_competencia(u, G, xi, gamma, B))] + tr
    return x0, mejor


def exacto_competencia(u, G, B, gamma, topes, inicial=None, limite=LIMITE_EXACTO, tiempo_max=30.0):
    """Óptimo exacto por ramificación y poda (referencia). None si se exploran más de `limite` nodos o se
    superan `tiempo_max` segundos.

    Se decide x de un nodo a la vez (orden: mayor utilidad posible primero). Cota superior de una rama:
    los nodos ya decididos aportan a lo sumo u_i(x_i)(1 - gamma s_i/B) contando solo los vecinos ya decididos
    (los que faltan solo pueden bajar ese factor), y los que faltan aportan a lo sumo el mejor reparto del
    presupuesto que queda con utilidades u_j(x)(1 - gamma s_j/B) -- separable, se calcula exacto con
    optimo_separable restringido. Sin poda el árbol tiene todos los repartos (exponencial en n).
    """
    n = G.n
    orden = sorted(range(n), key=lambda m: -u(G.A[m], topes[m]))
    pos = {m: t for t, m in enumerate(orden)}
    x = [0] * n
    mejor = [float("-inf"), None]
    if inicial is not None:
        mejor = [utilidad_competencia(u, G, inicial, gamma, B), list(inicial)]
    explorados = [0]
    import time
    t0 = time.perf_counter()

    def cota(t, resto):
        """Cota superior de la rama con los nodos orden[:t] decididos y `resto` unidades libres."""
        dec = set(orden[:t])
        s_dec = [sum(p * x[b] for b, p in G.vec[a] if b in dec) for a in range(n)]
        val = sum(u(G.A[a], x[a]) * (1 - gamma * s_dec[a] / B) for a in dec)
        falt = orden[t:]
        if falt and resto > 0:
            f = lambda q, y: u(G.A[falt[q]], y) * (1 - gamma * s_dec[falt[q]] / B)
            val += optimo_separable(f, len(falt), resto, [min(topes[m], resto) for m in falt])[0]
        return val

    def rec(t, resto):
        explorados[0] += 1
        if explorados[0] > limite or (explorados[0] % 1024 == 0 and time.perf_counter() - t0 > tiempo_max):
            raise OverflowError
        if t == n:
            v = utilidad_competencia(u, G, x, gamma, B)
            if v > mejor[0] + EPS:
                mejor[0], mejor[1] = v, list(x)
            return
        if cota(t, resto) <= mejor[0] + EPS:
            return
        m = orden[t]
        for y in range(min(topes[m], resto), -1, -1):
            x[m] = y
            rec(t + 1, resto - y)
        x[m] = 0

    try:
        rec(0, B)
    except OverflowError:
        return None
    return mejor[0], mejor[1], explorados[0]


# --------------------------------------------------------------------------- ejecución
def resolver_aditivo(inst, trazas):
    G = Grafo(inst.peso, inst.A)
    topes = _topes(inst, G.n)
    x, pi = reparto_aditivo(inst.u, inst.h, G, inst.B, inst.gamma, topes, trazas.setdefault("voraz", []))
    return G, topes, x, pi


def ejecutar_aditivo(inst, repeticiones):
    trazas = {}
    G, topes, x, pi = resolver_aditivo(inst, trazas)
    t, _ = medir(lambda: resolver_aditivo(inst, {}), repeticiones)
    u, h, B, ga = inst.u, inst.h, inst.B, inst.gamma
    U = lambda y: utilidad_aditiva_definicion(u, h, G, y, ga)
    v = lambda m, y: u(G.A[m], y) + ga * pi[m] * h(y)
    x_ign = voraz_ignora(u, G, B, topes)
    opt = optimo_separable(v, G.n, B, topes)
    s = lambda b: "sí" if b else "no"
    cs = [chk("Σ x <= B, x_i entero, 0 <= x_i <= tope_i", f"<= {B}", sum(x),
              sum(x) <= B and all(isinstance(z, int) and 0 <= z <= topes[m] for m, z in enumerate(x))),
          chk("se reparte min(B, Σ topes)", min(B, sum(topes)), sum(x), sum(x) == min(B, sum(topes)))]
    ident = abs(U(x) - sum(v(m, x[m]) for m in range(G.n)))
    cs.append(chk("U por definición (nodo por nodo) = Σ v_j(x_j) (separabilidad)", "diferencia 0", f"{ident:.2e}",
                  ident <= 1e-9))
    g = [r["ganancia"] for r in trazas["voraz"]]
    nc = all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))
    cs.append(chk("ganancias de v_j entregadas en orden no creciente", "sí", s(nc), nc))
    cs.append(chk("voraz = óptimo por programación dinámica (mochila acotada, sin suponer concavidad)",
                  f"{opt[0]:.6f}", f"{U(x):.6f}", abs(opt[0] - U(x)) <= 1e-6))
    cs.append(chk("U(voraz con vecinos) >= U(reparto que ignora a los vecinos)", f">= {U(x_ign):.4f}", f"{U(x):.4f}",
                  U(x) >= U(x_ign) - EPS))
    pre = []
    if inst.tablas is not None:
        pre += precondiciones_tabla("utilidad u_i", inst.ids, [inst.tablas[i] for i in inst.A])
    if inst.tabla_h is not None:
        pre += precondiciones_tabla("h", ["h"], [inst.tabla_h])
    nod = ids(inst, inst.A)
    res = dict(B=B, gamma=ga, h=inst.descripcion_h, pi=dict(zip(nod, pi)), topes=dict(zip(nod, topes)),
               x=dict(zip(nod, x)), U=U(x), utilidad_por_nodo={n_: U_i for n_, U_i in zip(nod, _por_nodo_ad(u, h, G, x, ga))},
               si_se_ignoran_vecinos=dict(x=dict(zip(nod, x_ign)), U=U(x_ign)),
               optimo_pd=dict(U=opt[0], x=dict(zip(nod, opt[1]))), tiempo_mediana_s=t, precondiciones=pre)
    return G, res, cs, trazas


def _por_nodo_ad(u, h, G, x, ga):
    return [u(G.A[a], x[a]) + ga * sum(p * h(x[b]) for b, p in G.vec[a]) for a in range(G.n)]


def _por_nodo_co(u, G, x, ga, B):
    return [u(G.A[a], x[a]) * (1 - ga * sum(p * x[b] for b, p in G.vec[a]) / B) for a in range(G.n)]


def ejecutar_competencia(inst, repeticiones):
    G = Grafo(inst.peso, inst.A)
    topes = _topes(inst, G.n)
    u, B, gc = inst.u, inst.B, inst.gamma
    U = lambda y: utilidad_competencia(u, G, y, gc, B)
    trazas = dict(voraz=[], local=[])
    x_ign = voraz_ignora(u, G, B, topes)
    x_cv, x_he = heuristica_competencia(u, G, B, gc, topes, trazas["voraz"], trazas["local"])
    t_cv, _ = medir(lambda: voraz_consciente(u, G, B, gc, topes), repeticiones)
    t_he, _ = medir(lambda: heuristica_competencia(u, G, B, gc, topes), repeticiones)
    caja = {}
    t_ex, _ = medir(lambda: caja.__setitem__("ex", exacto_competencia(u, G, B, gc, topes, x_he)), 1)
    ex = caja["ex"]
    s = lambda b: "sí" if b else "no"
    cs = []
    for nombre, x in (("ignora la competencia", x_ign), ("voraz consciente", x_cv), ("heurística", x_he)):
        cs.append(chk(f"{nombre}: Σ x <= B, x_i entero, 0 <= x_i <= tope_i", f"<= {B}", sum(x),
                      sum(x) <= B and all(isinstance(z, int) and 0 <= z <= topes[m] for m, z in enumerate(x))))
    fac = min((1 - gc * sum(p * x_he[b] for b, p in G.vec[a]) / B for a in range(G.n)), default=1)
    cs.append(chk("factores 1 − γ Σ p_ij x_j / B >= 0", ">= 0", f"{fac:.4f}", fac >= -EPS))
    Ucv = sum(r["ganancia"] for r in trazas["voraz"])
    cs.append(chk("U acumulada por el voraz consciente = U recalculada", f"{U(x_cv):.6f}", f"{Ucv:.6f}",
                  abs(Ucv - U(x_cv)) <= 1e-6))
    cs.append(chk("heurística >= voraz consciente", f">= {U(x_cv):.4f}", f"{U(x_he):.4f}", U(x_he) >= U(x_cv) - EPS))
    loc = busqueda_local(u, G, B, gc, topes, x_he, max_iter=1) == x_he
    cs.append(chk("heurística en óptimo local (ningún movimiento de bloque mejora)", "sí", s(loc), loc))
    if ex is not None:
        cs.append(chk("óptimo exacto >= todos los métodos", f">= {max(U(x_ign), U(x_cv), U(x_he)):.4f}",
                      f"{ex[0]:.4f}", ex[0] >= max(U(x_ign), U(x_cv), U(x_he)) - EPS))
    pre = precondiciones_tabla("utilidad u_i", inst.ids, [inst.tablas[i] for i in inst.A]) if inst.tablas else []
    nod = ids(inst, inst.A)
    par = lambda x: dict(x={n_: v for n_, v in zip(nod, x) if v} or "ninguno", U=U(x),
                         utilidad_por_nodo={n_: v for n_, v, xx in zip(nod, _por_nodo_co(u, G, x, gc, B), x) if xx})
    res = dict(B=B, gamma=gc, topes=dict(zip(nod, topes)),
               ignora_competencia=par(x_ign), voraz_consciente=par(x_cv),
               heuristica=dict(par(x_he), movimientos=len(trazas["local"])),
               exacto=None if ex is None else dict(par(ex[1]), nodos_explorados=ex[2], metodo="ramificación y poda"),
               voraz_consciente_es_optimo=None if ex is None else abs(U(x_cv) - ex[0]) <= 1e-9,
               heuristica_es_optima=None if ex is None else abs(U(x_he) - ex[0]) <= 1e-9,
               tiempo=dict(consciente_mediana_s=t_cv, heuristica_mediana_s=t_he, exacto_s=t_ex),
               precondiciones=pre)
    return G, res, cs, trazas, dict(ign=x_ign, cv=x_cv, he=x_he, ex=None if ex is None else ex[1])


def ejecutar_caso(ruta, repeticiones):
    insts = cargar_v3(ruta)
    nombre = insts[0].nombre
    salida = dict(version=version(), variante="3: nodos relacionados (grafo de influencia)", caso=nombre,
                  formato_entrada=insts[0].formato, entorno=entorno(), repeticiones=repeticiones)
    traza = dict(version=version(), caso=nombre)
    cs_tot, md = [], []
    for inst in insts:
        nod = ids(inst, inst.A)
        base = dict(participantes=nod, nota=inst.nota, funcion_utilidad=inst.descripcion_u,
                    pesos="peso_influencia de la entrada" if inst.ponderado else "p_ij = 1 si son vecinos (sin pesos)")
        if inst.seleccion is not None:
            sel = inst.seleccion
            base["seleccion"] = dict(A=nod, f=sel["f"])
            traza["seleccion"] = sel["traza"]
        if inst.modo == "aditivo":
            G, res, cs, tr = ejecutar_aditivo(inst, repeticiones)
            extra = None
        else:
            G, res, cs, tr, extra = ejecutar_competencia(inst, repeticiones)
        base["aristas_entre_participantes"] = G.aristas
        salida[inst.modo] = dict(base, **res)
        traza[inst.modo] = tr
        cs_tot += [dict(c, nombre=f"[{inst.modo}] {c['nombre']}") for c in cs]
        md += traza_md(inst, G, salida[inst.modo], tr, extra)
    if insts[0].seleccion is not None:
        sel = insts[0].seleccion
        fA = f_cobertura_inst(ruta, sel["A"])
        cs_tot.insert(0, chk("selección: tamaño k, nodos distintos y f(A) recalculada", sel["f"], fA,
                             len(sel["A"]) == sel["k"] and len(set(sel["A"])) == len(sel["A"]) and fA == sel["f"]))
    salida["verificacion"] = cs_tot
    salida["restricciones_ok"] = all(c["cumple"] for c in cs_tot)
    traza["verificacion"] = cs_tot
    cab = [f"# Variante 3 — nodos relacionados · caso {nombre} (versión {version()})", ""]
    pie = ["## Verificación de restricciones", ""] + tabla_verificacion(cs_tot)
    return nombre, salida, traza, "\n".join(cab + md + pie) + "\n"


def f_cobertura_inst(ruta, A):
    from entrada import cargar
    return f_cobertura(cargar(ruta).S, A)


def _tabla_util(inst):
    if inst.tablas is None:
        return []
    filas = [[inst.ids[i], inst.topes[i], " / ".join(f"{v:g}" for v in inst.tablas[i][:inst.topes[i] + 1])]
             for i in inst.A]
    return tabla(["Nodo", "Tope", "u_i(0..tope)"], filas) + [""]


def _vecinos_txt(inst, G):
    filas = []
    for a in range(G.n):
        vs = ", ".join(f"{inst.ids[G.A[b]]}" + ("" if p == 1 else f" ({p:g})") for b, p in G.vec[a])
        filas.append([inst.ids[G.A[a]], vs or "—"])
    return tabla(["Nodo", "Vecinos" + (" (peso)" if inst.ponderado else "")], filas) + [""]


def traza_md(inst, G, r, tr, extra):
    nod = ids(inst, inst.A)
    L = []
    if inst.modo == "aditivo":
        L += ["## Caso aditivo: U_i = u_i(x_i) + γ Σ_{j vecino} p_ij h(x_j)", "",
              f"B = {r['B']}, γ = {r['gamma']}, h = {r['h']}"
              + (f" ({' / '.join(f'{v:g}' for v in inst.tabla_h)})" if inst.tabla_h else "")
              + f". {inst.nota}. Pesos: {r['pesos']}.", ""]
        if inst.seleccion is not None:
            L += ["Selección (Parte 2, sin cambios): " + " → ".join(
                f"{inst.ids[s['elegido']]} (+{s['ganancia']}, f={s['f_acumulada']})" for s in inst.seleccion["traza"])
                + ".", ""]
        L += _tabla_util(inst) + _vecinos_txt(inst, G)
        L += ["Agrupando por nodo, U = Σ_j v_j(x_j) con v_j(x) = u_j(x) + γ π_j h(x), π_j = Σ_{i vecino} p_ij:", ""]
        L += tabla(["Nodo", "π_j", "Tope", "x_j (voraz sobre v_j)", "U_i", "x_j si se ignoran los vecinos"],
                   [[n_, f"{r['pi'][n_]:g}", r["topes"][n_], r["x"][n_], f"{r['utilidad_por_nodo'][n_]:g}",
                     r["si_se_ignoran_vecinos"]["x"][n_]] for n_ in nod])
        L += ["", "Unidades en orden (ganancia de v_j): "
              + ", ".join(f"{nod[q['nodo']]} (+{q['ganancia']:g})" for q in tr["voraz"]) + ".", "",
              f"**U = {r['U']:g}** (óptimo; la programación dinámica da {r['optimo_pd']['U']:g}). Si se reparte "
              f"ignorando a los vecinos: U = {r['si_se_ignoran_vecinos']['U']:g}.", ""]
        return L
    L += ["## Caso de competencia: U_i = u_i(x_i) (1 − γ Σ_{j vecino} p_ij x_j / B)", "",
          f"B = {r['B']}, γ = {r['gamma']}. {inst.nota}. Pesos: {r['pesos']}.", ""]
    L += _tabla_util(inst) + _vecinos_txt(inst, G)
    L += ["### Voraz consciente (por ganancia total: cada unidad al nodo que más aumenta U)", ""]
    for q in tr["voraz"]:
        top = sorted([(d, m) for m, d in enumerate(q["deltas"]) if d is not None], key=lambda t: (-t[0], t[1]))[:4]
        L += [f"- Unidad {q['paso']}: mejores ΔU " + ", ".join(f"{nod[m]} {d:+.3f}" for d, m in top)
              + f" → **{nod[q['nodo']]}** (U = {q['U']:.3f})."]
    if not tr["voraz"]:
        L += ["- Ninguna unidad aumenta U."]
    L += ["", "### Búsqueda local (movimientos de bloque mientras mejoren U)", ""]
    if tr["local"]:
        L += tabla(["Iteración", "Movimiento", "Unidades", "Desde", "Hacia", "U"],
                   [[q["iteracion"], q["movimiento"], q["unidades"], "" if q["desde"] is None else nod[q["desde"]],
                     "" if q["hacia"] is None else nod[q["hacia"]], f"{q['U']:.4f}"] for q in tr["local"]])
    else:
        L += ["Ningún movimiento mejora el reparto del voraz consciente: ya es un óptimo local."]
    filas = [["Voraz de la Parte 1 (ignora la competencia)", r["ignora_competencia"]["x"], f"{r['ignora_competencia']['U']:g}"],
             ["Voraz consciente (por ganancia total)", r["voraz_consciente"]["x"], f"{r['voraz_consciente']['U']:g}"],
             ["Heurística (consciente + búsqueda local)", r["heuristica"]["x"], f"{r['heuristica']['U']:g}"]]
    if r["exacto"] is not None:
        filas.append([f"Óptimo exacto (ramificación y poda, {r['exacto']['nodos_explorados']} nodos)",
                      r["exacto"]["x"], f"{r['exacto']['U']:g}"])
    L += ["", "### Comparación", ""] + tabla(["Método", "Reparto (solo x > 0)", "U"], filas)
    if r["exacto"] is None:
        L += ["", "Óptimo exacto: no calculado (la ramificación y poda superó su límite de nodos o de tiempo). "
              "La heurística no tiene garantía demostrada, así que en este caso no se sabe a qué distancia queda."]
    else:
        L += ["", f"¿El voraz consciente es óptimo? **{'sí' if r['voraz_consciente_es_optimo'] else 'no'}**. "
              f"¿La heurística es óptima? **{'sí' if r['heuristica_es_optima'] else 'no'}**."]
    return L + [""]


def ejecutar(rutas, salida_dir, repeticiones=5):
    filas, todo_ok = [], True
    for ruta in rutas:
        nombre, salida, traza, md = ejecutar_caso(ruta, repeticiones)
        escribir(os.path.join(salida_dir, nombre), salida, traza, md)
        ad, co = salida.get("aditivo"), salida.get("competencia")
        fmt = lambda v: "" if v is None else f"{v:g}"
        filas.append([nombre, fmt(ad and ad["U"]), fmt(co and co["ignora_competencia"]["U"]),
                      fmt(co and co["voraz_consciente"]["U"]), fmt(co and co["heuristica"]["U"]),
                      fmt(co and co["exacto"] and co["exacto"]["U"]), "OK" if salida["restricciones_ok"] else "FALLAN"])
        todo_ok &= salida["restricciones_ok"]
        print(f"[Variante 3] {nombre}: aditivo U = {fmt(ad and ad['U']) or '-'}; competencia: consciente "
              f"U = {fmt(co and co['voraz_consciente']['U']) or '-'}, heurística U = {fmt(co and co['heuristica']['U']) or '-'}, "
              f"óptimo = {fmt(co and co['exacto'] and co['exacto']['U']) or '-'} | restricciones: "
              f"{'OK' if salida['restricciones_ok'] else 'FALLAN'}")
    L = [f"# Variante 3 — nodos relacionados (versión {version()})", ""]
    L += tabla(["Caso", "U aditivo (óptimo)", "Competencia: ignora", "Consciente", "Heurística", "Óptimo",
                "Restricciones"], filas)
    os.makedirs(salida_dir, exist_ok=True)
    with open(os.path.join(salida_dir, "resumen.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return todo_ok


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")])
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados", "variante3_grafo"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5)
    a = ap.parse_args()
    try:
        ok = ejecutar(archivos(a.entradas, 3), a.salida, a.repeticiones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
