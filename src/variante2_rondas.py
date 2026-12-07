"""
Variante 2 — Repetición en T rondas con nodos que fallan.

Datos: T rondas, cupo k de participantes por ronda, presupuesto de ruido B TOTAL para las T rondas, y por
nodo un presupuesto total P_i (tope de lo que puede recibir en todo el proyecto) y su utilidad u_i(x) por
ronda. Las fallas vienen fijadas en la entrada (segunda entrega) o se sortean con probabilidad q.

Una ronda t:
  1. cupo de la ronda b_t = (cuotas de las rondas 1..t) - (gastado en las rondas anteriores): la cuota de
     la ronda más lo que las anteriores no gastaron. Cuotas (guía de la segunda entrega):
       uniforme:    cuota_t = floor(B / T);
       concentrada: cuota_t = floor(B (T - t + 1) / (T (T + 1) / 2)), proporcional a T - t + 1;
  2. disponibles D_t = nodos que no fallan en la ronda y a los que les queda presupuesto (R_i > 0);
  3. Parte 2: selección voraz de min(k, |D_t|) nodos por cobertura (sin cambios);
  4. Parte 1: voraz por ganancia marginal con topes R_i y a lo sumo b_t unidades (reparto_voraz_general);
     no entrega unidades con ganancia <= 0, para no gastar presupuesto que sirve en otra ronda;
  5. R_i <- R_i - x_i.
Costo de una simulación: O(T (N k tau + N + B log N)), la cota de la guía; de hecho O(T (N k tau + N) +
sum_t min(b_t, k P_max) log k), porque el montículo solo tiene los k elegidos (ver el informe).

Con fallas fijadas el resultado es determinista y se trazan las dos políticas. Con fallas aleatorias se
traza una simulación y se comparan las políticas con números aleatorios comunes en varias simulaciones.

Uso (desde la raíz):  python src/variante2_rondas.py [casos...] [-o resultados/variante2_rondas] [--q 0.1]
"""
import argparse
import os
import random
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import (consola_utf8, RAIZ, EPS, version, entorno, medir, chk, escribir, tabla, tabla_verificacion,  # noqa: E402
                   ids, natural, log, error_de_caso, escribir_resumen, ms, reparto_txt, iniciar_log)
from instancias import cargar_v2, precondiciones_tabla   # noqa: E402
from solucion import seleccion_voraz_traza, reparto_voraz_general, f_cobertura  # noqa: E402
from variante1_costos import archivos                    # noqa: E402

POLITICAS = ("uniforme", "concentrada")


def generar_fallas(N, T, q, semilla):
    """fallas[t] = conjunto de nodos que fallan en la ronda t+1 (Bernoulli(q) independientes)."""
    rng = random.Random(semilla)
    return [{i for i in range(N) if rng.random() < q} for _ in range(T)]


def cuotas(politica, B, T):
    """Cuota de cada ronda según la política (guía de la segunda entrega):

        uniforme:    cuota_t = floor(B / T)                        (igual en todas las rondas)
        concentrada: cuota_t = floor(B (T - t + 1) / S),  S = T (T + 1) / 2
                     (proporcional a T - t + 1: más al inicio; con T = 3 los pesos son 3 : 2 : 1)

    Las dos usan piso, así que pueden sobrar hasta T - 1 unidades de B que ninguna ronda recibe.
    """
    if politica == "uniforme":
        return [B // T] * T
    if politica == "concentrada":
        S = T * (T + 1) // 2
        return [B * (T - t + 1) // S for t in range(1, T + 1)]
    raise ValueError(f"política desconocida: {politica}")


def cupo_ronda(politica, B, T, t, gastado):
    """Unidades que se pueden gastar en la ronda t (1..T): la cuota de la ronda más lo que las rondas
    anteriores no gastaron ("lo no gastado pasa a la ronda siguiente") = cuotas acumuladas - gastado."""
    return sum(cuotas(politica, B, T)[:t]) - gastado


def simular(inst, politica, fallas, traza=None):
    """Simula las T rondas con una política. Devuelve utilidad total, cobertura, gasto y restante.

    Args:
        inst:     Inst2 (instancias.py).
        politica: "uniforme" o "concentrada".
        fallas:   fallas[t] = conjunto de índices que fallan en la ronda t+1 (las dos políticas usan las mismas).
        traza:    lista opcional; un dict por ronda con cupo, fallados, disponibles, seleccion (traza de la
                  Parte 2), elegidos, topes, reparto (traza de la Parte 1), x, utilidad, f y restante.
    """
    N, k, B, T, u = len(inst.ids), inst.k, inst.B, inst.T, inst.u
    R = list(inst.P)
    total_u = total_f = 0.0
    gastado = acumulado = 0
    cuota = cuotas(politica, B, T)                      # una vez: el cupo de cada ronda sale en O(1)
    for t in range(1, T + 1):
        acumulado += cuota[t - 1]
        b_t = acumulado - gastado                       # = cupo_ronda(politica, B, T, t, gastado)
        disp = [i for i in range(N) if i not in fallas[t - 1] and R[i] > 0]
        tr_sel, A, fA = [], [], 0
        if disp:
            A_loc, fA = seleccion_voraz_traza([inst.S[i] for i in disp], min(k, len(disp)), tr_sel)
            A = [disp[m] for m in A_loc]
            for r in tr_sel:                                      # índices locales -> globales
                r["elegido"] = disp[r["elegido"]]
                r["deltas"] = {disp[m]: d for m, d in r["deltas"].items()}
        topes = [R[i] for i in A]
        tr_rep = []
        x = reparto_voraz_general(lambda m, v: u(A[m], v + 1) - u(A[m], v), len(A), b_t, topes, tr_rep,
                                  solo_positivas=True)
        ut = sum(u(A[m], x[m]) for m in range(len(A))) 
        # Aqui calculamos la Utilidad de los escogidos, entonces es aqui donde hacemos la primera regla
        for pos in range(len(A)):  # Todas los de A
            for cand in disp:
                if cand in A: # Si el nodo ya esta en A
                    continue
                A_cand = list(A) # Sacmos un listado de los que ya estan para recorrerlo
                A_cand[pos] = cand
                topes_cand = [R[i] for i in A_cand] # Sacamos los topes de cada uno de los candidatos
                tr_rep_cand = []
                def g_cand(m, v): #Función para poder sacar la ganancia del neuvo candidato
                    return u(A_cand[m], v + 1) - u(A_cand[m], v)
                x_cand = reparto_voraz_general(g_cand, len(A_cand), b_t, topes_cand, tr_rep_cand, solo_positivas=True)  #En este calculamos los repartos con Voraz
                ut_cand = 0.0
                for m in range(len(A_cand)):
                    ut_cand += u(A_cand[m], x_cand[m])
                #Verificamos si el nuevo candidato es mejor
                if ut_cand > ut + EPS: #
                    A = A_cand
                    x = x_cand
                    ut = ut_cand
                    topes = topes_cand
                    tr_rep = tr_rep_cand
                    fA = f_cobertura(inst.S, A)

        for m, i in enumerate(A):
            R[i] -= x[m]
        gastado += sum(x)
        total_u += ut
        total_f += fA
        if traza is not None:
            traza.append(dict(ronda=t, cupo=b_t, fallados=sorted(fallas[t - 1]), disponibles=disp, seleccion=tr_sel,
                              elegidos=A, topes=topes, reparto=tr_rep, x=x, utilidad=ut, f=fA, gastado=sum(x),
                              sobrante=b_t - sum(x), restante=list(R)))
    return dict(utilidad_total=total_u, cobertura_total=total_f, gastado=gastado,
                fraccion_gastada=gastado / B if B else 0.0, restante=R)


def comparar(inst, q, semilla0, simulaciones):
    """Compara las políticas en `simulaciones` realizaciones de fallas aleatorias (semillas semilla0, +1, ...)."""
    N = len(inst.ids)
    res = {p: [] for p in POLITICAS}
    for s in range(simulaciones):
        fallas = generar_fallas(N, inst.T, q, semilla0 + s)
        for p in POLITICAS:
            res[p].append(simular(inst, p, fallas))
    out = {}
    for p in POLITICAS:
        U = [r["utilidad_total"] for r in res[p]]
        out[p] = dict(utilidad_media=statistics.mean(U), utilidad_desv=statistics.pstdev(U),
                      cobertura_media=statistics.mean(r["cobertura_total"] for r in res[p]),
                      fraccion_gastada_media=statistics.mean(r["fraccion_gastada"] for r in res[p]))
    a, b = POLITICAS
    par = list(zip(res[a], res[b]))
    out["pareado"] = dict(
        uniforme_mejor=sum(x["utilidad_total"] > y["utilidad_total"] + EPS for x, y in par),
        concentrada_mejor=sum(y["utilidad_total"] > x["utilidad_total"] + EPS for x, y in par),
        empates=sum(abs(x["utilidad_total"] - y["utilidad_total"]) <= EPS for x, y in par),
        diferencia_media=statistics.mean(x["utilidad_total"] - y["utilidad_total"] for x, y in par),
        simulaciones=simulaciones, q=q, semillas=f"{semilla0}..{semilla0 + simulaciones - 1}")
    return out


def verificar(inst, politica, fallas, tr, res):
    """Chequeos calculados de una simulación trazada."""
    N, u = len(inst.ids), inst.u
    cs = []
    R = list(inst.P)
    gastado = 0
    ok = dict(disp=True, k=True, cupo=True, tope=True, int=True, agota=True, trans=True, calc=True)
    for r in tr:
        t = r["ronda"]
        A, x = r["elegidos"], r["x"]
        disp = {i for i in range(N) if i not in fallas[t - 1] and R[i] > 0}
        b_t = cupo_ronda(politica, inst.B, inst.T, t, gastado)
        ok["disp"] &= set(A) <= disp and len(set(A)) == len(A)
        ok["k"] &= len(A) == min(inst.k, len(disp))
        ok["cupo"] &= r["cupo"] == b_t and 0 <= sum(x) <= b_t
        ok["tope"] &= all(0 <= x[m] <= R[i] for m, i in enumerate(A))
        ok["int"] &= all(isinstance(v, int) for v in x)
        g = lambda m, v: u(A[m], v + 1) - u(A[m], v)
        sin_unidad_util = all(x[m] == R[i] or g(m, x[m]) <= 0 for m, i in enumerate(A))
        ok["agota"] &= sum(x) == b_t or sin_unidad_util
        for a in range(len(A)):                                   # ninguna transferencia de 1 unidad mejora
            for b in range(len(A)):
                if a != b and x[a] > 0 and x[b] < R[A[b]]:
                    ok["trans"] &= g(b, x[b]) - g(a, x[a] - 1) <= EPS
        ok["calc"] &= abs(r["utilidad"] - sum(u(i, x[m]) for m, i in enumerate(A))) <= 1e-9
        ok["calc"] &= r["f"] == f_cobertura(inst.S, A)
        for m, i in enumerate(A):
            R[i] -= x[m]
        gastado += sum(x)
    s = lambda v: "sí" if v else "no"
    cs.append(chk("elegidos ⊆ disponibles (no fallan y tienen presupuesto), sin repetir", "sí", s(ok["disp"]), ok["disp"]))
    cs.append(chk("tamaño de A_t = min(k, disponibles) en cada ronda", f"<= {inst.k}",
                  max((len(r['elegidos']) for r in tr), default=0), ok["k"]))
    cs.append(chk(f"cupo b_t de la política {politica} recalculado y Σ x_t <= b_t", "sí", s(ok["cupo"]), ok["cupo"]))
    cs.append(chk("0 <= x_i <= presupuesto que le queda al nodo (R_i)", "sí", s(ok["tope"]), ok["tope"]))
    cs.append(chk("x_i entero", "sí", s(ok["int"]), ok["int"]))
    cs.append(chk("se gasta el cupo o ya no hay unidades con ganancia positiva", "sí", s(ok["agota"]), ok["agota"]))
    cs.append(chk("ninguna transferencia de 1 unidad mejora una ronda (Lema de topes)", "sí", s(ok["trans"]), ok["trans"]))
    cs.append(chk("f(A_t) y utilidad de cada ronda recalculadas", "sí", s(ok["calc"]), ok["calc"]))
    gast = [inst.P[i] - R[i] for i in range(N)]
    okP = all(0 <= gast[i] <= inst.P[i] for i in range(N)) and R == res["restante"]
    cs.append(chk("gasto total de cada nodo <= presupuesto_total_nodo", "sí", s(okP), okP))
    cs.append(chk("gasto total de las T rondas <= B", f"<= {inst.B}", gastado, gastado <= inst.B))
    return cs


def ejecutar_caso(ruta, repeticiones, q=None, simulaciones=None):
    """Simulación trazada de ambas políticas (y comparación si las fallas son aleatorias), tiempos y verificación."""
    inst = cargar_v2(ruta)
    N = len(inst.ids)
    fijadas = inst.fallas is not None
    q = inst.q if q is None else q
    M = inst.simulaciones if simulaciones is None else simulaciones
    fallas = inst.fallas if fijadas else generar_fallas(N, inst.T, q, inst.semilla)
    por_pol, cs_tot = {}, []
    for p in POLITICAS:
        t_med, _ = medir(lambda: simular(inst, p, fallas), repeticiones)
        tr = []
        res = simular(inst, p, fallas, tr)
        cs = verificar(inst, p, fallas, tr, res)
        por_pol[p] = dict(resumen=res, traza=tr, tiempo_s=t_med, verificacion=cs)
        cs_tot += [dict(c, nombre=f"[{p}] {c['nombre']}") for c in cs]
    comp = None if fijadas else comparar(inst, q, inst.semilla, M)
    pre = precondiciones_tabla("utilidad u_i", inst.ids, inst.tablas) if inst.tablas else []
    ok = all(c["cumple"] for c in cs_tot)
    Uu, Uc = (por_pol[p]["resumen"]["utilidad_total"] for p in POLITICAS)
    mejor = "uniforme" if Uu > Uc + EPS else "concentrada" if Uc > Uu + EPS else "empate"
    salida = dict(
        version=version(), variante="2: T rondas con fallas", caso=inst.nombre, formato_entrada=inst.formato,
        parametros=dict(N=N, k=inst.k, T=inst.T, B_total=inst.B, nota_B=inst.nota_B,
                        cuotas={p: cuotas(p, inst.B, inst.T) for p in POLITICAS},
                        presupuesto_total_nodo=dict(zip(inst.ids, inst.P)), funcion_utilidad=inst.descripcion_u,
                        fallas="fijadas en la entrada" if fijadas else f"aleatorias, q = {q}, semilla {inst.semilla}"),
        precondiciones=pre, entorno=entorno(),
        tiempo=dict({f"simulacion_{p}_mediana_s": por_pol[p]["tiempo_s"] for p in POLITICAS}, repeticiones=repeticiones),
        fallas_por_ronda={f"ronda_{t + 1}": ids(inst, sorted(fallas[t])) for t in range(inst.T)},
        politicas={p: dict(utilidad_total=por_pol[p]["resumen"]["utilidad_total"],
                           cobertura_total=por_pol[p]["resumen"]["cobertura_total"],
                           gastado=por_pol[p]["resumen"]["gastado"],
                           rondas=[dict(ronda=r["ronda"], cupo=r["cupo"], elegidos=ids(inst, r["elegidos"]),
                                        x=dict(zip(ids(inst, r["elegidos"]), r["x"])), gastado=r["gastado"],
                                        sobrante_pasa=r["sobrante"], utilidad=r["utilidad"], f=r["f"])
                                   for r in por_pol[p]["traza"]])
                   for p in POLITICAS},
        mejor_politica=mejor, comparacion_aleatoria=comp, verificacion=cs_tot, restricciones_ok=ok)
    traza = dict(version=version(), caso=inst.nombre, fallas=[sorted(f) for f in fallas],
                 rondas={p: por_pol[p]["traza"] for p in POLITICAS}, verificacion=cs_tot)
    return inst, salida, traza, traza_md(inst, por_pol, comp, salida)


def traza_md(inst, por_pol, comp, salida):
    """Traza legible de la Variante 2."""
    p_ = salida["parametros"]
    L = [f"# Variante 2 — {inst.T} rondas con fallas · caso {inst.nombre} (versión {version()})", "",
         f"N = {len(inst.ids)}, k = {inst.k} por ronda, T = {inst.T}, presupuesto de ruido B = {inst.B} para las "
         f"{inst.T} rondas ({inst.nota_B}). Utilidad: {inst.descripcion_u}. Fallas: {p_['fallas']}.", "",
         "Políticas (lo que una ronda no gasta pasa a la siguiente: cupo de la ronda = cuotas acumuladas − gastado):", "",
         f"- **uniforme:** cuota ⌊B/T⌋ por ronda = {p_['cuotas']['uniforme']}.",
         f"- **concentrada al inicio:** cuota ⌊B(T−t+1)/(T(T+1)/2)⌋, proporcional a T−t+1 = {p_['cuotas']['concentrada']}.",
         ""]
    L += tabla(["Nodo", "P_i", "u_i(0..P_i)", "Cubre"],
               [[i, P, (" / ".join(f"{v:g}" for v in inst.tablas[m]) if inst.tablas else inst.descripcion_u),
                 ", ".join(sorted(inst.S[m], key=natural))]
                for m, (i, P) in enumerate(zip(inst.ids, inst.P))])
    L += ["", "Fallas: " + "; ".join(f"ronda {t.split('_')[1]}: {', '.join(v) if v else 'ninguna'}"
                                      for t, v in salida["fallas_por_ronda"].items()) + ".", "",
          "**Tiempos** (mediana de " + str(salida["tiempo"]["repeticiones"]) + " repeticiones de la simulación completa, "
          "time.perf_counter, sin traza): " + "; ".join(f"{p} {por_pol[p]['tiempo_s'] * 1e3:.3f} ms" for p in POLITICAS)
          + ".", ""]
    if salida["precondiciones"]:
        L += ["Precondiciones del voraz (tablas): " + "; ".join(f"{c['nombre']}: {c['obtenido']}"
                                                            for c in salida["precondiciones"]) + ".", ""]
    for p in POLITICAS:
        res = por_pol[p]["resumen"]
        L += [f"## Política {p}", ""]
        for r in por_pol[p]["traza"]:
            L += [f"### Ronda {r['ronda']} — cupo de la ronda b = {r['cupo']}", "",
                  f"Fallan: {', '.join(ids(inst, r['fallados'])) or 'ninguno'}. Disponibles ({len(r['disponibles'])}, "
                  f"no fallan y les queda presupuesto): {', '.join(ids(inst, r['disponibles'])) or 'ninguno'}.", ""]
            if r["seleccion"]:
                L += ["Selección voraz (orden, ganancia Δ y f acumulada): "
                      + " → ".join(f"{inst.ids[s['elegido']]} (+{s['ganancia']}, f={s['f_acumulada']})"
                                   for s in r["seleccion"]) + ".", ""]
            if r["elegidos"]:
                filas = [[inst.ids[i], r["topes"][m], r["x"][m], f"{inst.u(i, r['x'][m]):g}", r["restante"][i]]
                         for m, i in enumerate(r["elegidos"])]
                L += tabla(["Nodo", "Le quedaba (tope)", "x en la ronda", "u_i(x)", "Le queda"], filas)
                orden = ", ".join(f"{inst.ids[r['elegidos'][q['nodo']]]} (+{q['ganancia']:g})" for q in r["reparto"])
                L += ["", f"Unidades en orden de ganancia: {orden or 'ninguna'}.", ""]
            L += [f"Gastado {r['gastado']} de {r['cupo']}; pasan {r['sobrante']} a la siguiente ronda. "
                  f"Utilidad de la ronda = {r['utilidad']:g}; f(A_t) = {r['f']}.", ""]
        sobra = inst.B - sum(cuotas(p, inst.B, inst.T))
        L += [f"**Total {p}:** utilidad {res['utilidad_total']:g}, presupuesto gastado {res['gastado']} de {inst.B}."
              + (f" Por el piso de las cuotas, {sobra} unidad(es) de B no se asignan a ninguna ronda." if sobra else ""), ""]
    U = {p: por_pol[p]["resumen"]["utilidad_total"] for p in POLITICAS}
    L += ["## Comparación", ""]
    L += tabla(["Política"] + [f"Ronda {t}" for t in range(1, inst.T + 1)] + ["Utilidad total", "Gastado"],
               [[p] + [f"{r['utilidad']:g}" for r in por_pol[p]["traza"]] + [f"{U[p]:g}", por_pol[p]["resumen"]["gastado"]]
                for p in POLITICAS])
    L += ["", f"Con estas fallas gana: **{salida['mejor_politica']}**.", ""]
    if comp is not None:
        pa = comp["pareado"]
        L += [f"## Comparación en {pa['simulaciones']} simulaciones de fallas aleatorias (q = {pa['q']}, semillas "
              f"{pa['semillas']})", ""]
        L += tabla(["Política", "Utilidad total media", "Desviación", "Cobertura media", "Fracción gastada media"],
                   [[p, f"{comp[p]['utilidad_media']:.3f}", f"{comp[p]['utilidad_desv']:.3f}",
                     f"{comp[p]['cobertura_media']:.2f}", f"{comp[p]['fraccion_gastada_media'] * 100:.1f} %"]
                    for p in POLITICAS])
        L += ["", f"Comparación pareada (mismas fallas): uniforme mejor en {pa['uniforme_mejor']}, concentrada mejor en "
              f"{pa['concentrada_mejor']}, empates {pa['empates']}; diferencia media (uniforme − concentrada) = "
              f"{pa['diferencia_media']:.3f}.", ""]
    L += ["## Verificación de restricciones", ""]
    L += tabla_verificacion(salida["verificacion"])
    return "\n".join(L) + "\n"


def ejecutar(rutas, salida_dir, repeticiones=5, q=None, simulaciones=None):
    """Ejecuta la Variante 2 sobre varios casos; escribe resultados y resumen. Devuelve True si todo cumple.
    Un caso con error se registra y no detiene a los demás."""
    filas, todo_ok = [], True
    for ruta in rutas:
        try:
            inst, salida, traza, md = ejecutar_caso(ruta, repeticiones, q, simulaciones)
        except Exception as e:                                        # noqa: BLE001 — se informa y se sigue
            error_de_caso("Variante 2", ruta, e)
            filas.append([os.path.basename(ruta), "", "", "", "ERROR", "", "", "", f"{type(e).__name__}: {e}"])
            todo_ok = False
            continue
        escribir(os.path.join(salida_dir, inst.nombre), salida, traza, md)
        pol = salida["politicas"]
        ok = "OK" if salida["restricciones_ok"] else "FALLAN"
        todo_ok &= salida["restricciones_ok"]
        log(f"[Variante 2] {inst.nombre} (N = {len(inst.ids)}, k = {inst.k}, T = {inst.T}, B = {inst.B}, "
            f"fallas {salida['parametros']['fallas']})")
        for p in POLITICAS:
            t = salida["tiempo"][f"simulacion_{p}_mediana_s"]
            rondas = " ; ".join(f"R{r['ronda']} cupo {r['cupo']}: {reparto_txt(r['x'])} (U={r['utilidad']:g})"
                                for r in pol[p]["rondas"])
            log(f"    {p:<11} U = {pol[p]['utilidad_total']:g}, gastado {pol[p]['gastado']} de {inst.B} | "
                f"tiempo = {ms(t)} | {rondas}")
            filas.append([inst.nombre, inst.T, inst.B, p, f"{pol[p]['utilidad_total']:g}", pol[p]["gastado"],
                          " / ".join(f"{r['utilidad']:g}" for r in pol[p]["rondas"]), f"{t * 1e3:.3f}", ok])
        extra = ""
        if salida["comparacion_aleatoria"]:
            c = salida["comparacion_aleatoria"]
            extra = (f" (medias en {c['pareado']['simulaciones']} simulaciones: uniforme "
                     f"{c['uniforme']['utilidad_media']:.3f}, concentrada {c['concentrada']['utilidad_media']:.3f})")
        log(f"    gana: {salida['mejor_politica']}{extra} | restricciones: {ok}")
    escribir_resumen(salida_dir, "Variante 2 — T rondas con fallas",
                     ["Caso", "T", "B total", "Política", "Utilidad total", "Gastado", "Utilidad por ronda",
                      "Tiempo (ms)", "Restricciones"], filas,
                     ["Cuotas: uniforme ⌊B/T⌋; concentrada ⌊B(T−t+1)/(T(T+1)/2)⌋; lo no gastado pasa a la ronda "
                      "siguiente. Tiempo = mediana de las repeticiones de la simulación completa, sin traza."])
    return todo_ok


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")])
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados", "variante2_rondas"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5)
    ap.add_argument("--q", type=float, help="probabilidad de falla si las fallas no vienen fijadas (por defecto 0.1)")
    ap.add_argument("--simulaciones", type=int, help="simulaciones para comparar políticas (por defecto 200)")
    a = ap.parse_args()
    iniciar_log(a.salida, "Variante 2")
    try:
        ok = ejecutar(archivos(a.entradas, 2), a.salida, a.repeticiones, a.q, a.simulaciones)
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
