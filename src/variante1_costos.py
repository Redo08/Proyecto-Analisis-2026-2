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
La selección que se entrega es la de la enumeración parcial (mejor garantía); después la Parte 1
reparte B entre los elegidos con el voraz por ganancia marginal (sin cambios).

Uso (desde la raíz):  python src/variante1_costos.py [casos...] [-o resultados/variante1_costos] [-r 5]
"""
import argparse
import glob
import math
import os
import sys
from itertools import combinations

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion, ids, f3  # noqa: E402
from entrada import cargar_extendido                       # noqa: E402
from solucion import f_cobertura, reparto_voraz_traza, LimiteExcedido  # noqa: E402
from utilidades import construir, describir                # noqa: E402

GARANTIA_MODIFICADO = 0.5 * (1 - 1 / math.e)   # ~ 0.316
GARANTIA_ENUMERACION = 1 - 1 / math.e          # ~ 0.632


def costo(c, A):
    """c(A) = suma de costos de los nodos de A."""
    return sum(c[j] for j in A)


def voraz_razon(S, c, L, inicial=(), traza=None):
    """Voraz por razón ganancia/costo con la regla de Khuller et al. (1999).

    Parte del grupo `inicial` (factible). En cada paso toma, entre los candidatos que quedan, el nodo j
    de mayor razón Delta_j(G) / c_j (empate: menor índice). Si cabe en el presupuesto (c(G) + c_j <= L)
    lo agrega; si no cabe, lo descarta para siempre y sigue con los demás (no se detiene). Termina
    cuando no quedan candidatos o cuando ningún candidato aporta categorías nuevas (por
    submodularidad, ya ninguno podrá aportar).

    Args:
        S, c, L: categorías, costos y presupuesto de participación.
        inicial: nodos con los que se empieza (para la enumeración parcial).
        traza:   lista opcional; un dict por paso con paso, mejores (3 mejores candidatos con su Delta,
                 costo y razón), nodo, delta, costo, razon, accion ("agregado"/"descartado: no cabe"),
                 gasto y f_acumulada.

    Returns:
        (G, f(G), c(G), evaluaciones): G en orden de inclusión; evaluaciones = cuántas Delta se calcularon.

    Complejidad: cada paso saca un candidato, así que hay a lo sumo N pasos de O(N) evaluaciones de
    Delta, cada una O(s): O(N^2 s).
    """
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
            top = sorted(valores, key=lambda t: (-t[0], t[2]))[:3]
            traza.append(dict(paso=paso, mejores=[dict(nodo=j, delta=d, costo=c[j], razon=r) for r, d, j in top],
                              nodo=mejor, delta=mejor_d, costo=c[mejor], razon=mejor_r,
                              accion="agregado" if cabe else "descartado: no cabe",
                              gasto=gasto, f_acumulada=len(cubierto)))
    return G, len(cubierto), gasto, evaluaciones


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


def enumeracion_parcial(S, c, L, traza=None):
    """Algoritmo 2 de Khuller et al. (1999): enumeración parcial más voraz por razón.

    H1 = mejor grupo factible de 1 o 2 nodos (evaluado directamente).
    H2 = mejor resultado de completar con voraz_razon cada grupo factible de exactamente 3 nodos.
    Devuelve el mejor entre H1 y H2 (en empate, el que se encontró primero).

    Args:
        traza: lista opcional; se guarda el voraz del grupo inicial ganador (si el ganador viene de H2).

    Returns:
        dict con A, f, costo, semilla (grupo inicial de 3, o None si gana H1), grupos_1_2, grupos_3
        (cuántos se revisaron) y evaluaciones de f/Delta.

    Garantía: f(A) >= (1 - 1/e) f*.  Complejidad: O(N^2) grupos de tamaño <= 2, O(N^3) semillas y un
    voraz O(N^2 s) por semilla: O(N^5 s).
    """
    N = len(S)
    mejor = dict(A=[], f=0, costo=0, semilla=None)
    ev, n12, n3 = 0, 0, 0
    for r in (1, 2):
        for A in combinations(range(N), r):
            if costo(c, A) <= L:
                n12 += 1
                ev += 1
                fA = f_cobertura(S, A)
                if fA > mejor["f"]:
                    mejor = dict(A=list(A), f=fA, costo=costo(c, A), semilla=None)
    for A in combinations(range(N), 3):
        if costo(c, A) <= L:
            n3 += 1
            G, fG, cG, e = voraz_razon(S, c, L, inicial=A)
            ev += e
            if fG > mejor["f"]:
                mejor = dict(A=G, f=fG, costo=cG, semilla=list(A))
    if traza is not None and mejor["semilla"] is not None:
        voraz_razon(S, c, L, inicial=mejor["semilla"], traza=traza)
    mejor.update(grupos_1_2=n12, grupos_3=n3, evaluaciones=ev)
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

    Complejidad: Theta(N s + P ceil(|U|/w)) con P <= N (L+1) 2^|U| subproblemas: pseudo-polinomial en L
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


def resolver(ext, traza_sel=None, traza_rep=None):
    """Selección por enumeración parcial (presupuesto L) y reparto de B entre los elegidos."""
    caso = ext.base
    sel = enumeracion_parcial(caso.S, ext.costos, ext.L, traza_sel)
    x = reparto_voraz_traza([caso.coef[j] for j in sel["A"]], caso.B, traza_rep, caso.utilidad)
    return sel, x


def verificar(ext, mod, enum, x, tr_rep, ref):
    """Chequeos calculados de la Variante 1. Devuelve la lista de chequeos."""
    caso, c, L = ext.base, ext.costos, ext.L
    cs = []
    for nombre, r in (("voraz modificado", mod), ("enumeración parcial", enum)):
        A = r["A"]
        cs.append(chk(f"{nombre}: costo de participación c(A) <= L", f"<= {L}", costo(c, A), costo(c, A) <= L))
        cs.append(chk(f"{nombre}: nodos distintos y válidos", "sí",
                      "sí" if len(set(A)) == len(A) and all(0 <= j < caso.N for j in A) else "no",
                      len(set(A)) == len(A) and all(0 <= j < caso.N for j in A)))
        cs.append(chk(f"{nombre}: f(A) recalculada desde cero", r["f"], f_cobertura(caso.S, A),
                      f_cobertura(caso.S, A) == r["f"]))
    esperado = max(mod["voraz"]["f"], mod["individual"]["f"])
    cs.append(chk("voraz modificado = máx(voraz por razón, mejor individual)", esperado, mod["f"], mod["f"] == esperado))
    cs.append(chk("Σ x = B (reparto entre los elegidos)", caso.B, sum(x), sum(x) == caso.B))
    cs.append(chk("x_i entero >= 0", "sí", "sí" if all(isinstance(v, int) and v >= 0 for v in x) else "no",
                  all(isinstance(v, int) and v >= 0 for v in x)))
    g = [t["ganancia"] for t in tr_rep]
    cs.append(chk("ganancias del reparto no crecientes", "sí",
                  "sí" if all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1)) else "no",
                  all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))))
    if ref is not None:
        f_opt, A_opt = ref[0], ref[1]
        cs.append(chk("óptimo exacto (PD): c(A*) <= L y f(A*) recalculada = f*", f_opt, f_cobertura(caso.S, A_opt),
                      costo(c, A_opt) <= L and f_cobertura(caso.S, A_opt) == f_opt))
        cs.append(chk("f* >= f(enumeración parcial) y f* >= f(voraz modificado)", f">= {max(mod['f'], enum['f'])}",
                      f_opt, f_opt >= max(mod["f"], enum["f"])))
        cs.append(chk("garantía voraz modificado: f >= (1/2)(1-1/e) f*", f">= {GARANTIA_MODIFICADO * f_opt:.3f}",
                      mod["f"], mod["f"] >= GARANTIA_MODIFICADO * f_opt - EPS))
        cs.append(chk("garantía enumeración parcial: f >= (1-1/e) f*", f">= {GARANTIA_ENUMERACION * f_opt:.3f}",
                      enum["f"], enum["f"] >= GARANTIA_ENUMERACION * f_opt - EPS))
    return cs


def ejecutar_caso(ruta, repeticiones):
    """Resuelve un caso con las tres selecciones, mide tiempos y verifica. Devuelve (ext, salida, traza, md)."""
    ext = cargar_extendido(ruta)
    caso = ext.base
    if ext.costos is None:
        raise ValueError(f"{caso.nombre}: la Variante 1 necesita 'costo_participacion' en cada nodo y "
                         "parametros.presupuesto_participacion_L. Se pueden generar con: "
                         "python src/generar_costos.py <caso.json> -o <caso.json>")
    S, c, L = caso.S, ext.costos, ext.L
    t_mod, _ = medir(lambda: voraz_modificado(S, c, L), repeticiones)
    t_enum, _ = medir(lambda: resolver(ext), repeticiones)
    tr_mod, tr_enum, tr_rep = [], [], []
    mod = voraz_modificado(S, c, L, tr_mod)
    enum, x = resolver(ext, tr_enum, tr_rep)
    t_ref, _ = medir(lambda: seleccion_exacta_pd_costos(S, c, L), 1)
    ref = seleccion_exacta_pd_costos(S, c, L)
    u = construir(caso.utilidad, [caso.coef[j] for j in enum["A"]])
    cs = verificar(ext, mod, enum, x, tr_rep, ref)
    ok = all(v["cumple"] for v in cs)

    def resumen(r):
        return dict(A=ids(caso, r["A"]), f=r["f"], costo=r["costo"])

    salida = dict(
        version=version(), variante="1: costos de participación (Khuller et al., 1999)", caso=caso.nombre,
        parametros=dict(N=caso.N, L=L, B=caso.B, costos=dict(zip(caso.ids, c)), origen_costos=_origen(ruta),
                        funcion_utilidad=dict(caso.utilidad, formula=describir(caso.utilidad))),
        entorno=entorno(),
        tiempo=dict(voraz_modificado_mediana_s=t_mod, enumeracion_parcial_mas_reparto_mediana_s=t_enum,
                    exacto_pd_s=t_ref, repeticiones=repeticiones),
        seleccion=dict(
            voraz_modificado=dict(resumen(mod), garantia="(1/2)(1-1/e) ≈ 0.316", gana=mod["gana"],
                                  voraz_por_razon=dict(A=ids(caso, mod["voraz"]["A"]), f=mod["voraz"]["f"],
                                                       costo=mod["voraz"]["costo"]),
                                  mejor_individual=dict(nodo=None if mod["individual"]["nodo"] is None else
                                                        caso.ids[mod["individual"]["nodo"]], f=mod["individual"]["f"])),
            enumeracion_parcial=dict(resumen(enum), garantia="1-1/e ≈ 0.632",
                                     semilla=None if enum["semilla"] is None else ids(caso, enum["semilla"]),
                                     grupos_1_2=enum["grupos_1_2"], grupos_3=enum["grupos_3"],
                                     evaluaciones=enum["evaluaciones"]),
            entregada="enumeracion_parcial"),
        referencia_exacta=dict(metodo="programación dinámica OPT(i, b, C)", calculada=False) if ref is None else
        dict(metodo="programación dinámica OPT(i, b, C)", calculada=True, f_optimo=ref[0], A=ids(caso, ref[1]),
             costo=costo(c, ref[1]), subproblemas=ref[2],
             razon_voraz_modificado=mod["f"] / ref[0] if ref[0] else 1.0,
             razon_enumeracion=enum["f"] / ref[0] if ref[0] else 1.0),
        reparto=dict(x=dict(zip(ids(caso, enum["A"]), x)),
                     utilidad_total=sum(u(i, xi) for i, xi in enumerate(x))),
        verificacion=cs, restricciones_ok=ok)
    traza = dict(version=version(), caso=caso.nombre, voraz_por_razon=tr_mod,
                 enumeracion_parcial_semilla_ganadora=tr_enum, reparto=tr_rep, verificacion=cs)
    return ext, salida, traza, traza_md(ext, mod, enum, x, tr_mod, tr_enum, tr_rep, ref, salida)


def _origen(ruta):
    import json
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh).get("_origen_costos", "dados en la entrada")


def _tabla_voraz(caso, tr):
    filas = []
    for t in tr:
        mej = ", ".join(f"{caso.ids[m['nodo']]} ({m['delta']}/{m['costo']}={m['razon']:.2f})" for m in t["mejores"])
        filas.append([t["paso"], mej, caso.ids[t["nodo"]], t["delta"], t["costo"], f"{t['razon']:.3f}",
                      t["accion"], t["gasto"], t["f_acumulada"]])
    return tabla(["Paso", "3 mejores razones Δ/c", "Nodo", "Δ", "c", "Δ/c", "Acción", "c(G)", "f(G)"], filas)


def traza_md(ext, mod, enum, x, tr_mod, tr_enum, tr_rep, ref, salida):
    """Traza legible de la Variante 1."""
    caso, c, L = ext.base, ext.costos, ext.L
    t = salida["tiempo"]
    L_ = [f"# Variante 1 — costos de participación · caso {caso.nombre} (versión {version()})", "",
          f"N = {caso.N}, presupuesto de participación L = {L}, presupuesto de ruido B = {caso.B}. "
          f"Costos: {_origen_texto(salida)}.", "",
          "Costos por nodo: " + ", ".join(f"{i}={ci}" for i, ci in zip(caso.ids, c)) + ".", "",
          f"**Tiempos** (mediana de {t['repeticiones']} repeticiones, time.perf_counter, sin traza): "
          f"voraz modificado {t['voraz_modificado_mediana_s'] * 1e3:.3f} ms; "
          f"enumeración parcial + reparto {t['enumeracion_parcial_mas_reparto_mediana_s'] * 1e3:.3f} ms; "
          f"óptimo exacto (PD, 1 ejecución) {t['exacto_pd_s'] * 1e3:.3f} ms.", "",
          "## 1. Voraz modificado (Khuller et al., 1999, Algoritmo 1) — garantía (1/2)(1−1/e)", "",
          "Voraz por razón Δ/c: en cada paso se toma el candidato de mayor razón; si no cabe en L se descarta "
          "y se sigue con los demás.", ""]
    L_ += _tabla_voraz(caso, tr_mod)
    L_ += ["", f"Voraz por razón: {ids(caso, mod['voraz']['A'])}, f = {mod['voraz']['f']}, c = {mod['voraz']['costo']}. "
           f"Mejor nodo individual: {None if mod['individual']['nodo'] is None else caso.ids[mod['individual']['nodo']]}"
           f" con f = {mod['individual']['f']}. **Gana: {mod['gana']}** → A = {ids(caso, mod['A'])}, f(A) = {mod['f']}.", "",
           "## 2. Enumeración parcial (Khuller et al., 1999, Algoritmo 2) — garantía 1−1/e (selección entregada)", "",
           f"Se evaluaron {enum['grupos_1_2']} grupos factibles de 1 o 2 nodos y se completó con el voraz por razón "
           f"cada uno de los {enum['grupos_3']} grupos factibles de 3 nodos ({enum['evaluaciones']} evaluaciones de f/Δ).", ""]
    if enum["semilla"] is None:
        L_ += [f"Gana un grupo de 1 o 2 nodos: A = {ids(caso, enum['A'])}.", ""]
    else:
        L_ += [f"Gana el grupo inicial {ids(caso, enum['semilla'])}; su voraz por razón:", ""]
        L_ += _tabla_voraz(caso, tr_enum)
        L_ += [""]
    L_ += [f"**A = {ids(caso, enum['A'])}, f(A) = {enum['f']}, c(A) = {enum['costo']} ≤ L = {L}.**", ""]
    if ref is None:
        L_ += ["**Óptimo exacto:** no calculado (se superó el límite de subproblemas).", ""]
    else:
        L_ += [f"**Óptimo exacto (programación dinámica OPT(i, b, C)):** A* = {ids(caso, ref[1])}, f* = {ref[0]}, "
               f"c(A*) = {costo(c, ref[1])}; {ref[2]} subproblemas. Razones: voraz modificado "
               f"{mod['f'] / ref[0]:.4f} (cota 0.3161), enumeración parcial {enum['f'] / ref[0]:.4f} (cota 0.6321).", ""]
    L_ += ["## 3. Reparto de B entre los elegidos (Parte 1, sin cambios)", ""]
    filas = [[r["paso"], caso.ids[enum["A"][r["nodo"]]], f"{r['ganancia']:.4f}", r["x_nodo"],
              f"{r['proxima_ganancia']:.4f}"] for r in tr_rep]
    L_ += tabla(["Unidad", "Nodo", "Ganancia", "x del nodo", "Siguiente ganancia"], filas)
    L_ += ["", "Reparto final: " + ", ".join(f"{caso.ids[j]}={xi}" for j, xi in zip(enum["A"], x))
           + f"; utilidad total = {salida['reparto']['utilidad_total']:.4f}.", "",
           "## 4. Verificación de restricciones", ""]
    L_ += tabla_verificacion(salida["verificacion"])
    return "\n".join(L_) + "\n"


def _origen_texto(salida):
    return salida["parametros"]["origen_costos"]


def ejecutar(rutas, salida_dir, repeticiones=5):
    """Ejecuta la Variante 1 sobre varios casos; escribe resultados y resumen. Devuelve True si todo cumple."""
    filas, todo_ok = [], True
    for ruta in rutas:
        ext, salida, traza, md = ejecutar_caso(ruta, repeticiones)
        escribir(os.path.join(salida_dir, ext.base.nombre), salida, traza, md)
        r = salida["referencia_exacta"]
        s = salida["seleccion"]
        filas.append([ext.base.nombre, ext.base.N, ext.L, s["voraz_modificado"]["f"], s["enumeracion_parcial"]["f"],
                      r.get("f_optimo", ""), f"{salida['tiempo']['enumeracion_parcial_mas_reparto_mediana_s'] * 1e3:.3f}",
                      "OK" if salida["restricciones_ok"] else "FALLAN"])
        todo_ok &= salida["restricciones_ok"]
        print(f"[Variante 1] {ext.base.nombre}: modificado f = {s['voraz_modificado']['f']}, "
              f"enumeración f = {s['enumeracion_parcial']['f']}, óptimo f* = {r.get('f_optimo', '-')} | "
              f"restricciones: {'OK' if salida['restricciones_ok'] else 'FALLAN'}")
    L = [f"# Variante 1 — costos de participación (versión {version()})", ""]
    L += tabla(["Caso", "N", "L", "f voraz modificado", "f enumeración parcial", "f óptimo (PD)",
                "Tiempo enumeración + reparto (ms)", "Restricciones"], filas)
    os.makedirs(salida_dir, exist_ok=True)
    with open(os.path.join(salida_dir, "resumen.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return todo_ok


def archivos(entradas):
    """Expande carpetas a sus .json."""
    out = []
    for e in entradas:
        out += sorted(glob.glob(os.path.join(e, "*.json"))) if os.path.isdir(e) else [e]
    return out


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")])
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados", "variante1_costos"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5)
    a = ap.parse_args()
    try:
        ok = ejecutar(archivos(a.entradas), a.salida, a.repeticiones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
