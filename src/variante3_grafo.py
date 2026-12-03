"""
Variante 3 — Nodos relacionados entre sí (grafo de influencia).

Los nodos forman un grafo G con pesos p_ij = peso_influencia (simétricos, en [0, 1]). Primero se eligen
los k participantes A con la selección voraz de la Parte 2 (sin cambios) y después se reparte B entre
ellos; el presupuesto de un nodo afecta a sus vecinos dentro de A. Dos casos:

  Aditivo:      U_i(x) = u_i(x_i) + gamma * sum_{j en A, j != i} p_ij h(x_j),   h cóncava y creciente, h(0)=0.
                Agrupando por j:  U(x) = sum_j v_j(x_j)  con  v_j(x) = u_j(x) + gamma * pi_j * h(x),
                pi_j = sum_{i en A, i != j} p_ij.  Cada v_j es cóncava y creciente => el voraz de la Parte 1
                aplicado a v_j es ÓPTIMO.  O(k^2 + B log k).

  Competencia:  U_i(x) = u_i(x_i) * (1 - gamma * sum_{j en A, j != i} p_ij x_j / B),   0 <= gamma <= 1.
                U ya no es separable y el voraz NO es óptimo (contraejemplo en el informe). Se comparan:
                  * voraz de la Parte 1 que ignora la competencia;
                  * voraz consciente: da cada unidad al nodo que más aumenta U (con la competencia) y se
                    detiene si ninguna unidad aumenta U.  O(B k);
                  * heurística propuesta: voraz consciente + búsqueda local por movimientos de una
                    unidad (transferir, agregar, quitar) mientras mejore U.  O(B k + I k^4);
                  * óptimo exacto por enumeración de los repartos con sum x <= B (referencia).

Uso (desde la raíz):  python src/variante3_grafo.py [casos...] [-o resultados/variante3_grafo]
"""
import argparse
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion, ids  # noqa: E402
from entrada import cargar_extendido                     # noqa: E402
from solucion import seleccion_voraz_traza, reparto_voraz_general, reparto_voraz_traza, f_cobertura  # noqa: E402
from utilidades import construir, describir              # noqa: E402
from variante1_costos import archivos                    # noqa: E402

H = {"log": lambda x: math.log1p(x), "sqrt": lambda x: math.sqrt(1 + x) - 1}
H_TEXTO = {"log": "ln(1+x)", "sqrt": "sqrt(1+x) - 1"}
LIMITE_ENUMERACION = 2_000_000


# --------------------------------------------------------------------------- caso aditivo
def pesos_vecinos(peso, A):
    """pi[m] = sum_{i en A, i != A[m]} p_{i, A[m]}: cuánto influye el nodo A[m] sobre los demás elegidos."""
    return [sum(peso[i][j] for i in A if i != j) for j in A]


def utilidad_aditiva_definicion(u, h, peso, A, x, gamma):
    """U(x) según la definición, nodo por nodo: sum_i [u_i(x_i) + gamma sum_{j != i} p_ij h(x_j)]."""
    return sum(u(i, x[a]) + gamma * sum(peso[i][j] * h(x[b]) for b, j in enumerate(A) if j != i)
               for a, i in enumerate(A))


def reparto_aditivo(u, h, peso, A, B, gamma, traza=None):
    """Voraz de la Parte 1 sobre v_j(x) = u_j(x) + gamma pi_j h(x). Óptimo (Teorema del caso aditivo).

    Complejidad: O(k^2) para pi + O(k + B log k) para el voraz.
    """
    pi = pesos_vecinos(peso, A)
    v = lambda m, x: u(A[m], x) + gamma * pi[m] * h(x)
    x = reparto_voraz_general(lambda m, y: v(m, y + 1) - v(m, y), len(A), B, None, traza)
    return x, pi


# --------------------------------------------------------------------------- caso de competencia
def utilidad_competencia(u, peso, A, x, gamma, B):
    """U(x) = sum_i u_i(x_i) (1 - gamma sum_{j != i} p_ij x_j / B).  O(k^2)."""
    return sum(u(i, x[a]) * (1 - gamma * sum(peso[i][j] * x[b] for b, j in enumerate(A) if j != i) / B)
               for a, i in enumerate(A))


def voraz_consciente(u, peso, A, B, gamma, traza=None):
    """Da cada unidad al nodo que más aumenta U (contando la competencia); se detiene si ninguna mejora.

    Ganancia exacta de dar una unidad al elegido a (con s_a = sum_j p_aj x_j y t_a = sum_j p_aj u_j(x_j)):
        Delta_a = [u_a(x_a+1) - u_a(x_a)] (1 - gamma s_a / B) - (gamma / B) t_a
    (el primer término es lo que gana a; el segundo, lo que pierden sus vecinos porque x_a crece).
    s y t se actualizan en O(k) tras cada unidad.

    Complejidad: O(B k) tiempo, O(k) memoria.
    """
    k = len(A)
    x, s, t = [0] * k, [0.0] * k, [0.0] * k
    U = 0.0
    for paso in range(1, B + 1):
        deltas = [(u(A[a], x[a] + 1) - u(A[a], x[a])) * (1 - gamma * s[a] / B) - gamma * t[a] / B for a in range(k)]
        a = max(range(k), key=lambda m: (deltas[m], -m))
        if deltas[a] <= EPS:
            break
        du = u(A[a], x[a] + 1) - u(A[a], x[a])
        x[a] += 1
        U += deltas[a]
        for b in range(k):
            if b != a:
                p = peso[A[b]][A[a]]
                s[b] += p
                t[b] += p * du
        if traza is not None:
            traza.append(dict(paso=paso, deltas=deltas, nodo=a, ganancia=deltas[a], x_nodo=x[a], U=U))
    return x


def busqueda_local(u, peso, A, B, gamma, x0, traza=None, max_iter=None):
    """Mejora x0 con movimientos de una unidad mientras aumenten U: transferir a -> b, agregar a b
    (si sum x < B) o quitar a a. En cada iteración aplica el mejor movimiento (empate: el primero).

    Complejidad: cada iteración evalúa O(k^2) movimientos y cada evaluación de U cuesta O(k^2):
    O(k^4) por iteración; a lo sumo max_iter (= B k por defecto) iteraciones. Termina porque U crece
    estrictamente y hay finitos repartos.
    """
    k = len(A)
    x = list(x0)
    max_iter = B * k if max_iter is None else max_iter
    U = utilidad_competencia(u, peso, A, x, gamma, B)
    for it in range(1, max_iter + 1):
        mejor = None
        for a in range(k):
            for b in range(-1, k):
                for tipo in (("quitar",) if b == -1 else ("transferir", "agregar")):
                    y = list(x)
                    if tipo == "transferir":
                        if a == b or x[a] == 0:
                            continue
                        y[a] -= 1
                        y[b] += 1
                    elif tipo == "agregar":
                        if a != 0 or sum(x) >= B:      # agregar no depende de a: se prueba una vez
                            continue
                        y[b] += 1
                    else:
                        if x[a] == 0:
                            continue
                        y[a] -= 1
                    Uy = utilidad_competencia(u, peso, A, y, gamma, B)
                    if Uy > U + EPS and (mejor is None or Uy > mejor[0] + EPS):
                        mejor = (Uy, y, tipo, a, b)
        if mejor is None:
            break
        U, x = mejor[0], mejor[1]
        if traza is not None:
            traza.append(dict(iteracion=it, movimiento=mejor[2], desde=None if mejor[2] == "agregar" else mejor[3],
                              hacia=None if mejor[2] == "quitar" else mejor[4], x=list(x), U=U))
    return x


def heuristica_competencia(u, peso, A, B, gamma, traza_voraz=None, traza_local=None):
    """Heurística propuesta para el caso de competencia: voraz consciente + búsqueda local."""
    x0 = voraz_consciente(u, peso, A, B, gamma, traza_voraz)
    return x0, busqueda_local(u, peso, A, B, gamma, x0, traza_local)


def repartos_hasta(k, B):
    """Todos los vectores enteros x >= 0 de longitud k con sum x <= B (orden lexicográfico)."""
    def rec(m, resto):
        if m == k - 1:
            for v in range(resto + 1):
                yield (v,)
            return
        for v in range(resto + 1):
            for cola in rec(m + 1, resto - v):
                yield (v,) + cola
    return rec(0, B)


def exacto_enumeracion(U_de, k, B, suma_exacta=False):
    """Óptimo por enumeración de todos los repartos (sum x <= B, o = B). None si son demasiados.

    Hay C(B + k, k) repartos con sum x <= B: es pseudo-polinomial en B y exponencial en k.
    """
    total = math.comb(B + k - 1, k - 1) if suma_exacta else math.comb(B + k, k)
    if total > LIMITE_ENUMERACION:
        return None
    mejor = None
    for x in repartos_hasta(k, B):
        if suma_exacta and sum(x) != B:
            continue
        v = U_de(x)
        if mejor is None or v > mejor[0] + EPS:
            mejor = (v, list(x))
    return mejor[0], mejor[1], total


# --------------------------------------------------------------------------- ejecución
def resolver(ext, traza_sel=None):
    """Selección de la Parte 2 (sin cambios). Devuelve (A, f(A))."""
    return seleccion_voraz_traza(ext.base.S, ext.base.k, traza_sel)


def ejecutar_caso(ruta, repeticiones):
    ext = cargar_extendido(ruta)
    caso = ext.base
    if ext.peso is None:
        raise ValueError(f"{caso.nombre}: la Variante 3 necesita la clave 'grafo' (aristas u, v, peso_influencia)")
    pr = ext.params
    ga, gc, hn = pr["gamma_aditivo"], pr["gamma_competencia"], pr["h_aditivo"]
    h = H[hn]
    tr_sel = []
    A, fA = resolver(ext, tr_sel)
    u = construir(caso.utilidad, caso.coef)
    B, k, peso = caso.B, len(A), ext.peso
    x_base = reparto_voraz_traza([caso.coef[j] for j in A], B, None, caso.utilidad)   # Parte 1 sin vecinos

    # ---- aditivo
    tr_ad = []
    x_ad, pi = reparto_aditivo(u, h, peso, A, B, ga, tr_ad)
    t_ad, _ = medir(lambda: reparto_aditivo(u, h, peso, A, B, ga), repeticiones)
    U_ad = lambda x: utilidad_aditiva_definicion(u, h, peso, A, x, ga)
    v = lambda m, y: u(A[m], y) + ga * pi[m] * h(y)
    ex_ad = exacto_enumeracion(U_ad, k, B, suma_exacta=True)

    # ---- competencia
    U_c = lambda x: utilidad_competencia(u, peso, A, x, gc, B)
    tr_cv, tr_bl = [], []
    x_cv, x_he = heuristica_competencia(u, peso, A, B, gc, tr_cv, tr_bl)
    t_cv, _ = medir(lambda: voraz_consciente(u, peso, A, B, gc), repeticiones)
    t_he, _ = medir(lambda: heuristica_competencia(u, peso, A, B, gc), repeticiones)
    t_ex, _ = medir(lambda: exacto_enumeracion(U_c, k, B), 1)
    ex_c = exacto_enumeracion(U_c, k, B)

    # ---- verificación
    cs = []
    s = lambda b: "sí" if b else "no"
    cs.append(chk("selección: tamaño k, nodos distintos y f(A) recalculada", fA, f_cobertura(caso.S, A),
                  len(A) == caso.k and len(set(A)) == len(A) and f_cobertura(caso.S, A) == fA))
    cs.append(chk("[aditivo] Σ x = B y x_i entero >= 0", B, sum(x_ad),
                  sum(x_ad) == B and all(isinstance(z, int) and z >= 0 for z in x_ad)))
    ident = abs(U_ad(x_ad) - sum(v(m, x_ad[m]) for m in range(k)))
    cs.append(chk("[aditivo] U por definición = Σ v_j(x_j) (separabilidad)", "diferencia 0", f"{ident:.2e}", ident <= 1e-9))
    g = [r["ganancia"] for r in tr_ad]
    cs.append(chk("[aditivo] ganancias de v_j no crecientes (concavidad)", "sí",
                  s(all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))),
                  all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))))
    if ex_ad is not None:
        cs.append(chk("[aditivo] voraz = óptimo por enumeración", f"{ex_ad[0]:.6f}", f"{U_ad(x_ad):.6f}",
                      abs(ex_ad[0] - U_ad(x_ad)) <= 1e-6))
    cs.append(chk("[aditivo] U(voraz con vecinos) >= U(reparto que ignora a los vecinos)", f">= {U_ad(x_base):.4f}",
                  f"{U_ad(x_ad):.4f}", U_ad(x_ad) >= U_ad(x_base) - EPS))
    for nombre, x in (("ignora la competencia", x_base), ("voraz consciente", x_cv), ("heurística", x_he)):
        cs.append(chk(f"[competencia] {nombre}: Σ x <= B y x_i entero >= 0", f"<= {B}", sum(x),
                      sum(x) <= B and all(isinstance(z, int) and z >= 0 for z in x)))
    fac = min(1 - gc * sum(peso[i][j] * x_he[b] for b, j in enumerate(A) if j != i) / B for i in A)
    cs.append(chk("[competencia] factores 1 - γ Σ p_ij x_j / B >= 0", ">= 0", f"{fac:.4f}", fac >= -EPS))
    Ucv = sum(r["ganancia"] for r in tr_cv)
    cs.append(chk("[competencia] U acumulada del voraz consciente = U recalculada", f"{U_c(x_cv):.6f}", f"{Ucv:.6f}",
                  abs(Ucv - U_c(x_cv)) <= 1e-6))
    cs.append(chk("[competencia] heurística >= voraz consciente", f">= {U_c(x_cv):.4f}", f"{U_c(x_he):.4f}",
                  U_c(x_he) >= U_c(x_cv) - EPS))
    loc = busqueda_local(u, peso, A, B, gc, x_he, max_iter=1) == x_he
    cs.append(chk("[competencia] heurística en óptimo local (ningún movimiento de 1 unidad mejora)", "sí", s(loc), loc))
    if ex_c is not None:
        cs.append(chk("[competencia] óptimo exacto >= todos los métodos", f">= {max(U_c(x_base), U_c(x_cv), U_c(x_he)):.4f}",
                      f"{ex_c[0]:.4f}", ex_c[0] >= max(U_c(x_base), U_c(x_cv), U_c(x_he)) - EPS))
    ok = all(c["cumple"] for c in cs)

    nod = ids(caso, A)
    salida = dict(
        version=version(), variante="3: nodos relacionados (grafo de influencia)", caso=caso.nombre,
        parametros=dict(N=caso.N, k=caso.k, B=B, gamma_aditivo=ga, h_aditivo=H_TEXTO[hn], gamma_competencia=gc,
                        funcion_utilidad=dict(caso.utilidad, formula=describir(caso.utilidad)),
                        origen_parametros="valores de modelado del equipo (parametros_variantes; ver manual)"),
        entorno=entorno(),
        tiempo=dict(aditivo_mediana_s=t_ad, consciente_mediana_s=t_cv, heuristica_mediana_s=t_he,
                    exacto_competencia_s=t_ex, repeticiones=repeticiones),
        seleccion=dict(A=nod, f=fA),
        aditivo=dict(pi=dict(zip(nod, pi)), x=dict(zip(nod, x_ad)), U=U_ad(x_ad),
                     U_si_se_ignoran_vecinos=dict(x=dict(zip(nod, x_base)), U=U_ad(x_base)),
                     exacto=None if ex_ad is None else dict(U=ex_ad[0], x=dict(zip(nod, ex_ad[1])), repartos=ex_ad[2])),
        competencia=dict(
            ignora_competencia=dict(x=dict(zip(nod, x_base)), U=U_c(x_base)),
            voraz_consciente=dict(x=dict(zip(nod, x_cv)), U=U_c(x_cv)),
            heuristica=dict(x=dict(zip(nod, x_he)), U=U_c(x_he), movimientos=len(tr_bl)),
            exacto=None if ex_c is None else dict(U=ex_c[0], x=dict(zip(nod, ex_c[1])), repartos=ex_c[2])),
        verificacion=cs, restricciones_ok=ok)
    traza = dict(version=version(), caso=caso.nombre, seleccion=tr_sel, aditivo=tr_ad, consciente=tr_cv,
                 busqueda_local=tr_bl, verificacion=cs)
    return ext, salida, traza, traza_md(ext, A, tr_sel, tr_ad, tr_cv, tr_bl, salida)


def traza_md(ext, A, tr_sel, tr_ad, tr_cv, tr_bl, salida):
    caso = ext.base
    p = salida["parametros"]
    t = salida["tiempo"]
    ad, co = salida["aditivo"], salida["competencia"]
    nod = ids(caso, A)
    L = [f"# Variante 3 — nodos relacionados · caso {caso.nombre} (versión {version()})", "",
         f"k = {caso.k}, B = {caso.B}. Pesos p_ij = peso_influencia del grafo recibido. Parámetros de modelado del "
         f"equipo: γ aditivo = {p['gamma_aditivo']}, h(x) = {p['h_aditivo']}, γ competencia = {p['gamma_competencia']}.", "",
         f"**Tiempos** (mediana de {t['repeticiones']} repeticiones, time.perf_counter, sin traza): aditivo "
         f"{t['aditivo_mediana_s'] * 1e3:.3f} ms; voraz consciente {t['consciente_mediana_s'] * 1e3:.3f} ms; heurística "
         f"{t['heuristica_mediana_s'] * 1e3:.3f} ms; óptimo exacto de competencia por enumeración (1 ejecución) "
         f"{t['exacto_competencia_s'] * 1e3:.1f} ms.", "",
         "## 1. Selección (Parte 2, sin cambios)", "",
         " → ".join(f"{caso.ids[r['elegido']]} (+{r['ganancia']}, f={r['f_acumulada']})" for r in tr_sel) + ".", "",
         "Pesos entre los elegidos:", ""]
    L += tabla(["p_ij"] + nod, [[caso.ids[i]] + [f"{ext.peso[i][j]:.2f}" if i != j else "—" for j in A] for i in A])
    L += ["", "## 2. Caso aditivo: U_i = u_i(x_i) + γ Σ p_ij h(x_j)", "",
          "Agrupando por j, U = Σ_j v_j(x_j) con v_j(x) = u_j(x) + γ π_j h(x), π_j = Σ_{i≠j} p_ij:", ""]
    L += tabla(["Nodo", "w_j", "π_j", "x_j (voraz sobre v_j)", "x_j si se ignoran los vecinos"],
               [[n, caso.coef[j], f"{ad['pi'][n]:.2f}", ad["x"][n], ad["U_si_se_ignoran_vecinos"]["x"][n]]
                for n, j in zip(nod, A)])
    L += ["", "Orden de las unidades (ganancia de v_j): "
          + ", ".join(f"{nod[r['nodo']]} ({r['ganancia']:.3f})" for r in tr_ad) + ".", "",
          f"U con el voraz sobre v_j = **{ad['U']:.4f}**; U si se reparte ignorando a los vecinos = "
          f"{ad['U_si_se_ignoran_vecinos']['U']:.4f}."
          + ("" if ad["exacto"] is None else f" Óptimo por enumeración de los {ad['exacto']['repartos']} repartos con "
             f"Σx = B: {ad['exacto']['U']:.4f} (coincide)."), "",
          "## 3. Caso de competencia: U_i = u_i(x_i)(1 − γ Σ p_ij x_j / B)", "",
          "### 3.1 Voraz consciente (cada unidad al nodo que más aumenta U)", ""]
    L += tabla(["Unidad"] + [f"Δ {n}" for n in nod] + ["Elegido", "x del nodo", "U acumulada"],
               [[r["paso"]] + [f"{d:.3f}" for d in r["deltas"]] + [nod[r["nodo"]], r["x_nodo"], f"{r['U']:.4f}"]
                for r in tr_cv])
    L += ["", "### 3.2 Búsqueda local (movimientos de una unidad mientras mejoren U)", ""]
    if tr_bl:
        L += tabla(["Iteración", "Movimiento", "Desde", "Hacia", "x", "U"],
                   [[r["iteracion"], r["movimiento"], "" if r["desde"] is None else nod[r["desde"]],
                     "" if r["hacia"] is None else nod[r["hacia"]], r["x"], f"{r['U']:.4f}"] for r in tr_bl])
    else:
        L += ["Ningún movimiento mejora el reparto del voraz consciente: ya es un óptimo local."]
    filas = [["Voraz de la Parte 1 (ignora la competencia)", co["ignora_competencia"]["x"], f"{co['ignora_competencia']['U']:.4f}"],
             ["Voraz consciente", co["voraz_consciente"]["x"], f"{co['voraz_consciente']['U']:.4f}"],
             ["Heurística (consciente + búsqueda local)", co["heuristica"]["x"], f"{co['heuristica']['U']:.4f}"]]
    if co["exacto"] is not None:
        filas.append([f"Óptimo por enumeración ({co['exacto']['repartos']} repartos)", co["exacto"]["x"],
                      f"{co['exacto']['U']:.4f}"])
    L += ["", "### 3.3 Comparación", ""] + tabla(["Método", "Reparto", "U"], filas)
    L += ["", "## 4. Verificación de restricciones", ""] + tabla_verificacion(salida["verificacion"])
    return "\n".join(L) + "\n"


def ejecutar(rutas, salida_dir, repeticiones=5):
    filas, todo_ok = [], True
    for ruta in rutas:
        ext, salida, traza, md = ejecutar_caso(ruta, repeticiones)
        escribir(os.path.join(salida_dir, ext.base.nombre), salida, traza, md)
        co = salida["competencia"]
        filas.append([ext.base.nombre, f"{salida['aditivo']['U']:.3f}", f"{co['ignora_competencia']['U']:.3f}",
                      f"{co['voraz_consciente']['U']:.3f}", f"{co['heuristica']['U']:.3f}",
                      "" if co["exacto"] is None else f"{co['exacto']['U']:.3f}",
                      "OK" if salida["restricciones_ok"] else "FALLAN"])
        todo_ok &= salida["restricciones_ok"]
        print(f"[Variante 3] {ext.base.nombre}: aditivo U = {salida['aditivo']['U']:.3f}; competencia: heurística "
              f"U = {co['heuristica']['U']:.3f}, óptimo = {'-' if co['exacto'] is None else round(co['exacto']['U'], 3)}"
              f" | restricciones: {'OK' if salida['restricciones_ok'] else 'FALLAN'}")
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
        ok = ejecutar(archivos(a.entradas), a.salida, a.repeticiones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
