"""
Variante 2 — Repetición en T rondas con fallas y presupuesto total por nodo.

En cada ronda t = 1..T cada nodo falla de forma independiente con probabilidad q y no puede participar.
Cada nodo i tiene un presupuesto total P_i para las T rondas (presupuesto_total_nodo); en cada ronda se
reparten a lo sumo B unidades (presupuesto_ruido_por_ronda_B). Una ronda:
  1. disponibles = nodos que no fallaron y a los que les queda presupuesto (R_i > 0);
  2. Parte 2: selección voraz de min(k, |disponibles|) nodos por cobertura (sin cambios);
  3. tope de cada elegido según la política de gasto:
       uniforme:   tope_i = ceil(R_i / rondas que faltan, incluida la actual)
       concentrada: tope_i = R_i  (gastar todo lo posible al inicio)
  4. Parte 1: voraz por ganancia marginal con topes (reparto_voraz_general), sum x <= B;
  5. R_i <- R_i - x_i.
Costo total: O(T (N k tau + N + B log N)) (ver el informe). Las dos políticas se comparan con las
MISMAS fallas (números aleatorios comunes) en `simulaciones` repeticiones.

Uso (desde la raíz):  python src/variante2_rondas.py [casos...] [-o resultados/variante2_rondas] [--q 0.1]
"""
import argparse
import math
import os
import random
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion, ids  # noqa: E402
from entrada import cargar_extendido                     # noqa: E402
from solucion import seleccion_voraz_traza, reparto_voraz_general, f_cobertura  # noqa: E402
from utilidades import construir, describir              # noqa: E402
from variante1_costos import archivos                    # noqa: E402

POLITICAS = ("uniforme", "concentrada")


def generar_fallas(N, T, q, semilla):
    """fallas[t][i] = True si el nodo i falla en la ronda t+1. Bernoulli(q) independientes."""
    rng = random.Random(semilla)
    return [[rng.random() < q for _ in range(N)] for _ in range(T)]


def tope(politica, R_i, rondas_que_faltan):
    """Máximo que puede gastar un nodo con presupuesto restante R_i en esta ronda."""
    if politica == "uniforme":
        return math.ceil(R_i / rondas_que_faltan)
    if politica == "concentrada":
        return R_i
    raise ValueError(f"política desconocida: {politica}")


def simular(ext, politica, fallas, traza=None):
    """Simula las T rondas con una política. Devuelve el resumen (utilidad total, cobertura, gasto, rondas).

    Args:
        ext:      CasoExtendido con T y P.
        politica: "uniforme" o "concentrada".
        fallas:   matriz de fallas (generar_fallas); las dos políticas usan la misma.
        traza:    lista opcional; un dict por ronda con fallados, disponibles, seleccion (traza de la
                  Parte 2), elegidos, topes, reparto (traza de la Parte 1), x, utilidad, f y restante.

    Complejidad: por ronda O(N) (disponibles y topes) + O(k N s) (selección) + O(k + B log k)
    (reparto) + O(k) (actualizar R): en total O(T (N k s + N + B log N)).
    """
    caso = ext.base
    N, k, B, T = caso.N, caso.k, caso.B, ext.T
    u = construir(caso.utilidad, caso.coef)
    R = list(ext.P)
    total_u = total_f = 0.0
    for t in range(1, T + 1):
        disp = [i for i in range(N) if not fallas[t - 1][i] and R[i] > 0]
        tr_sel, A = [], []
        fA = 0
        if disp:
            A_loc, fA = seleccion_voraz_traza([caso.S[i] for i in disp], min(k, len(disp)), tr_sel)
            A = [disp[m] for m in A_loc]
            for r in tr_sel:                                      # índices locales -> globales
                r["elegido"] = disp[r["elegido"]]
                r["deltas"] = {disp[m]: d for m, d in r["deltas"].items()}
        topes = [tope(politica, R[i], T - t + 1) for i in A]
        tr_rep = []
        x = reparto_voraz_general(lambda m, v: u(A[m], v + 1) - u(A[m], v), len(A), B, topes, tr_rep)
        ut = sum(u(A[m], x[m]) for m in range(len(A)))
        for m, i in enumerate(A):
            R[i] -= x[m]
        total_u += ut
        total_f += fA
        if traza is not None:
            traza.append(dict(ronda=t, fallados=[i for i in range(N) if fallas[t - 1][i]], disponibles=disp,
                              seleccion=tr_sel, elegidos=A, topes=topes, reparto=tr_rep, x=x,
                              utilidad=ut, f=fA, restante=list(R)))
    gastado = sum(ext.P) - sum(R)
    return dict(utilidad_total=total_u, cobertura_total=total_f, gastado=gastado,
                fraccion_gastada=gastado / sum(ext.P) if sum(ext.P) else 0.0, restante=R)


def comparar(ext, q, semilla0, simulaciones):
    """Compara las políticas en `simulaciones` realizaciones de fallas (semillas semilla0, semilla0+1, ...).

    Returns:
        dict por política con media y desviación de la utilidad total, cobertura y fracción gastada, y
        cuántas veces cada política fue estrictamente mejor (comparación pareada).
    """
    res = {p: [] for p in POLITICAS}
    for s in range(simulaciones):
        fallas = generar_fallas(ext.base.N, ext.T, q, semilla0 + s)
        for p in POLITICAS:
            res[p].append(simular(ext, p, fallas))
    out = {}
    for p in POLITICAS:
        U = [r["utilidad_total"] for r in res[p]]
        out[p] = dict(utilidad_media=statistics.mean(U), utilidad_desv=statistics.pstdev(U),
                      cobertura_media=statistics.mean(r["cobertura_total"] for r in res[p]),
                      fraccion_gastada_media=statistics.mean(r["fraccion_gastada"] for r in res[p]))
    a, b = POLITICAS
    out["pareado"] = dict(
        uniforme_mejor=sum(x["utilidad_total"] > y["utilidad_total"] + EPS for x, y in zip(res[a], res[b])),
        concentrada_mejor=sum(y["utilidad_total"] > x["utilidad_total"] + EPS for x, y in zip(res[a], res[b])),
        empates=sum(abs(x["utilidad_total"] - y["utilidad_total"]) <= EPS for x, y in zip(res[a], res[b])),
        diferencia_media=statistics.mean(x["utilidad_total"] - y["utilidad_total"] for x, y in zip(res[a], res[b])),
        simulaciones=simulaciones, q=q, semillas=f"{semilla0}..{semilla0 + simulaciones - 1}")
    return out


def verificar(ext, politica, fallas, tr, res):
    """Chequeos calculados de una simulación trazada."""
    caso = ext.base
    u = construir(caso.utilidad, caso.coef)
    cs = []
    R = list(ext.P)
    ok_disp = ok_k = ok_B = ok_tope = ok_int = ok_agota = ok_util = ok_trans = ok_f = True
    for r in tr:
        t = r["ronda"]
        A, x, topes = r["elegidos"], r["x"], r["topes"]
        disp = {i for i in range(caso.N) if not fallas[t - 1][i] and R[i] > 0}
        ok_disp &= set(A) <= disp and len(set(A)) == len(A)
        ok_k &= len(A) <= caso.k
        ok_B &= sum(x) <= caso.B
        ok_tope &= all(0 <= x[m] <= topes[m] for m in range(len(A)))
        ok_tope &= all(topes[m] == tope(politica, R[i], ext.T - t + 1) for m, i in enumerate(A))
        ok_int &= all(isinstance(v, int) for v in x)
        ok_agota &= sum(x) == caso.B or all(x[m] == topes[m] for m in range(len(A)))
        ok_util &= abs(r["utilidad"] - sum(u(i, x[m]) for m, i in enumerate(A))) <= 1e-6
        ok_f &= r["f"] == f_cobertura(caso.S, A)
        g = lambda m, v: u(A[m], v + 1) - u(A[m], v)
        for a in range(len(A)):                           # ninguna transferencia de 1 unidad mejora
            for b in range(len(A)):
                if a != b and x[a] > 0 and x[b] < topes[b]:
                    ok_trans &= g(b, x[b]) - g(a, x[a] - 1) <= EPS
        for m, i in enumerate(A):
            R[i] -= x[m]
    s = lambda v: "sí" if v else "no"
    cs.append(chk("elegidos ⊆ disponibles (no fallaron y tienen presupuesto), sin repetir", "sí", s(ok_disp), ok_disp))
    cs.append(chk("tamaño de A_t <= k en cada ronda", f"<= {caso.k}", max((len(r['elegidos']) for r in tr), default=0), ok_k))
    cs.append(chk("Σ x <= B en cada ronda", f"<= {caso.B}", max((sum(r['x']) for r in tr), default=0), ok_B))
    cs.append(chk(f"0 <= x_i <= tope_i (política {politica}) en cada ronda", "sí", s(ok_tope), ok_tope))
    cs.append(chk("x_i entero", "sí", s(ok_int), ok_int))
    cs.append(chk("se agota B o todos los elegidos llegan a su tope", "sí", s(ok_agota), ok_agota))
    cs.append(chk("ninguna transferencia de 1 unidad mejora una ronda (optimalidad con topes)", "sí", s(ok_trans), ok_trans))
    cs.append(chk("f(A_t) y utilidad de cada ronda recalculadas", "sí", s(ok_util and ok_f), ok_util and ok_f))
    gast = [ext.P[i] - R[i] for i in range(caso.N)]
    ok_P = all(0 <= gast[i] <= ext.P[i] for i in range(caso.N)) and R == res["restante"]
    cs.append(chk("gasto total de cada nodo <= presupuesto_total_nodo", f"<= {max(ext.P)}", max(gast), ok_P))
    return cs


def ejecutar_caso(ruta, repeticiones, q=None, simulaciones=None):
    """Simulación trazada de ambas políticas, comparación en varias simulaciones, tiempos y verificación."""
    ext = cargar_extendido(ruta)
    caso = ext.base
    if ext.T is None or ext.P is None:
        raise ValueError(f"{caso.nombre}: la Variante 2 necesita parametros.numero_rondas y "
                         "'presupuesto_total_nodo' en cada nodo")
    q = ext.params["probabilidad_falla_q"] if q is None else q
    M = ext.params["simulaciones"] if simulaciones is None else simulaciones
    semilla = ext.params["semilla_fallas"]
    fallas = generar_fallas(caso.N, ext.T, q, semilla)
    por_pol, cs_tot = {}, []
    for p in POLITICAS:
        t_med, _ = medir(lambda: simular(ext, p, fallas), repeticiones)
        tr = []
        res = simular(ext, p, fallas, tr)
        cs = verificar(ext, p, fallas, tr, res)
        por_pol[p] = dict(resumen=res, traza=tr, tiempo_s=t_med, verificacion=cs)
        cs_tot += [dict(c, nombre=f"[{p}] {c['nombre']}") for c in cs]
    comp = comparar(ext, q, semilla, M)
    ok = all(c["cumple"] for c in cs_tot)
    salida = dict(
        version=version(), variante="2: T rondas con fallas", caso=caso.nombre,
        parametros=dict(N=caso.N, k=caso.k, B=caso.B, T=ext.T, presupuesto_total_nodo=dict(zip(caso.ids, ext.P)),
                        q=q, semilla_fallas=semilla, simulaciones_comparacion=M,
                        funcion_utilidad=dict(caso.utilidad, formula=describir(caso.utilidad))),
        entorno=entorno(),
        tiempo=dict({f"simulacion_{p}_mediana_s": por_pol[p]["tiempo_s"] for p in POLITICAS}, repeticiones=repeticiones),
        fallas_simulacion_trazada={f"ronda_{t + 1}": ids(caso, [i for i in range(caso.N) if fallas[t][i]])
                                   for t in range(ext.T)},
        simulacion_trazada={p: dict(utilidad_total=por_pol[p]["resumen"]["utilidad_total"],
                                    cobertura_total=por_pol[p]["resumen"]["cobertura_total"],
                                    fraccion_gastada=por_pol[p]["resumen"]["fraccion_gastada"],
                                    rondas=[dict(ronda=r["ronda"], elegidos=ids(caso, r["elegidos"]),
                                                 x=dict(zip(ids(caso, r["elegidos"]), r["x"])),
                                                 utilidad=r["utilidad"], f=r["f"]) for r in por_pol[p]["traza"]])
                            for p in POLITICAS},
        comparacion_politicas=comp, verificacion=cs_tot, restricciones_ok=ok)
    traza = dict(version=version(), caso=caso.nombre, fallas=fallas,
                 rondas={p: por_pol[p]["traza"] for p in POLITICAS}, verificacion=cs_tot)
    return ext, salida, traza, traza_md(ext, por_pol, comp, salida, q)


def traza_md(ext, por_pol, comp, salida, q):
    """Traza legible de la Variante 2."""
    caso = ext.base
    L = [f"# Variante 2 — {ext.T} rondas con fallas · caso {caso.nombre} (versión {version()})", "",
         f"N = {caso.N}, k = {caso.k}, B = {caso.B} por ronda, T = {ext.T} rondas, presupuesto total por nodo "
         f"P_i = {sorted(set(ext.P))}, probabilidad de falla q = {q} (semilla {salida['parametros']['semilla_fallas']}).", "",
         "Fallas de la simulación trazada (las mismas para las dos políticas): "
         + "; ".join(f"ronda {t.split('_')[1]}: {', '.join(v) if v else 'ninguna'}"
                     for t, v in salida["fallas_simulacion_trazada"].items()) + ".", "",
         "**Tiempos** (mediana de " + str(salida["tiempo"]["repeticiones"]) + " repeticiones de la simulación completa, "
         "time.perf_counter, sin traza): " + "; ".join(f"{p} {por_pol[p]['tiempo_s'] * 1e3:.3f} ms" for p in POLITICAS) + ".", ""]
    for p in POLITICAS:
        res = por_pol[p]["resumen"]
        L += [f"## Política {p}", "",
              "Tope por ronda: " + ("⌈R_i / rondas que faltan⌉ (reparte lo que queda por igual)." if p == "uniforme"
                                    else "R_i (puede gastar todo lo que le queda)."), ""]
        for r in por_pol[p]["traza"]:
            L += [f"### Ronda {r['ronda']}", "",
                  f"Disponibles ({len(r['disponibles'])}): {', '.join(ids(caso, r['disponibles']))}.", "",
                  "Selección voraz (orden, ganancia Δ y f acumulada): "
                  + " → ".join(f"{caso.ids[s['elegido']]} (+{s['ganancia']}, f={s['f_acumulada']})" for s in r["seleccion"])
                  + ".", ""]
            orden = ", ".join(f"{caso.ids[r['elegidos'][u['nodo']]]}" for u in r["reparto"])
            filas = [[caso.ids[i], r["topes"][m], r["x"][m], ext.P[i] - r["restante"][i] - 0, r["restante"][i]]
                     for m, i in enumerate(r["elegidos"])]
            L += tabla(["Nodo", "Tope en la ronda", "x asignado", "Gastado acumulado", "Restante R_i"], filas)
            L += ["", f"Orden de las {sum(r['x'])} unidades: {orden}.", "",
                  f"Utilidad de la ronda = {r['utilidad']:.4f}; f(A_t) = {r['f']}.", ""]
        L += [f"**Total {p}:** utilidad {res['utilidad_total']:.4f}, cobertura acumulada {res['cobertura_total']:.0f}, "
              f"presupuesto gastado {res['fraccion_gastada'] * 100:.1f} %.", ""]
    pa = comp["pareado"]
    L += [f"## Comparación de políticas en {pa['simulaciones']} simulaciones (q = {pa['q']}, semillas {pa['semillas']})", ""]
    L += tabla(["Política", "Utilidad total media", "Desviación", "Cobertura media", "Fracción gastada media"],
               [[p, f"{comp[p]['utilidad_media']:.3f}", f"{comp[p]['utilidad_desv']:.3f}",
                 f"{comp[p]['cobertura_media']:.2f}", f"{comp[p]['fraccion_gastada_media'] * 100:.1f} %"] for p in POLITICAS])
    L += ["", f"Comparación pareada (mismas fallas): uniforme mejor en {pa['uniforme_mejor']}, concentrada mejor en "
          f"{pa['concentrada_mejor']}, empates {pa['empates']}; diferencia media (uniforme − concentrada) = "
          f"{pa['diferencia_media']:.3f}.", "", "## Verificación de restricciones", ""]
    L += tabla_verificacion(salida["verificacion"])
    return "\n".join(L) + "\n"


def ejecutar(rutas, salida_dir, repeticiones=5, q=None, simulaciones=None):
    filas, todo_ok = [], True
    for ruta in rutas:
        ext, salida, traza, md = ejecutar_caso(ruta, repeticiones, q, simulaciones)
        escribir(os.path.join(salida_dir, ext.base.nombre), salida, traza, md)
        c = salida["comparacion_politicas"]
        filas.append([ext.base.nombre, ext.T, salida["parametros"]["q"], f"{c['uniforme']['utilidad_media']:.3f}",
                      f"{c['concentrada']['utilidad_media']:.3f}", c["pareado"]["uniforme_mejor"],
                      c["pareado"]["concentrada_mejor"], "OK" if salida["restricciones_ok"] else "FALLAN"])
        todo_ok &= salida["restricciones_ok"]
        print(f"[Variante 2] {ext.base.nombre}: utilidad media uniforme = {c['uniforme']['utilidad_media']:.3f}, "
              f"concentrada = {c['concentrada']['utilidad_media']:.3f} | restricciones: "
              f"{'OK' if salida['restricciones_ok'] else 'FALLAN'}")
    L = [f"# Variante 2 — T rondas con fallas (versión {version()})", ""]
    L += tabla(["Caso", "T", "q", "Utilidad media uniforme", "Utilidad media concentrada", "Uniforme mejor",
                "Concentrada mejor", "Restricciones"], filas)
    os.makedirs(salida_dir, exist_ok=True)
    with open(os.path.join(salida_dir, "resumen.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return todo_ok


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")])
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados", "variante2_rondas"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5)
    ap.add_argument("--q", type=float, help="probabilidad de falla (por defecto la del caso o 0.1)")
    ap.add_argument("--simulaciones", type=int, help="simulaciones para comparar políticas (por defecto 200)")
    a = ap.parse_args()
    try:
        ok = ejecutar(archivos(a.entradas), a.salida, a.repeticiones, a.q, a.simulaciones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
