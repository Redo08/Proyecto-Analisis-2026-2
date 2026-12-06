"""
Pruebas de las variantes contra métodos exhaustivos (instancias pequeñas, semillas fijas) y contra los
resultados calculados a mano de las entradas de la segunda entrega (casos/segunda_entrega/).

Uso (desde la raíz del repositorio):   python pruebas/probar_variantes.py

Variante 1 (costos):
  1. La PD OPT(i, b, C) y la ramificación y poda dan el mismo óptimo que revisar todos los subconjuntos.
  2. Con costos unitarios y L = k, la PD coincide con la de la solución base.
  3. Voraz modificado >= (1/2)(1 - 1/e) f*  y  enumeración parcial >= (1 - 1/e) f*  (Khuller et al., 1999).
  4. El voraz por razón rápido (máscaras + evaluación perezosa) da el mismo grupo que el voraz trazado.
  5. variante_1.json: el voraz modificado (solución entregada) y la enumeración parcial dan f = 12 = f*
     con W = 12 (se cubren los 12 elementos); W = 0 y nodos con 'cubre' vacío no rompen nada.
Variante 2 (rondas):
  6. El voraz con topes (reparto_voraz_general) es óptimo frente a enumerar todos los repartos.
  7. variante_2.json con las cuotas de la guía (uniforme floor(B/T) = 5, 5, 5; concentrada proporcional a
     T - t + 1 = 7, 5, 2; lo no gastado pasa a la siguiente ronda): uniforme 30 + 143 + 171 = 344 y
     concentrada 30 + 178 + 90 = 298 (calculado a mano).
  8. En simulaciones aleatorias nunca se gasta más que B ni más que presupuesto_total_nodo.
Variante 3 (grafo):
  9. Aditivo: el voraz sobre v_j = óptimo por programación dinámica = óptimo por enumeración; U = Σ v_j.
 10. Competencia: ramificación y poda = enumeración; heurística >= voraz consciente; exacto >= heurística.
 11. Contraejemplo del informe (dos nodos u = ln(1+x), p = 1, gamma = 1/2, B = 3).
 12. variante_3.json: aditivo U = 118; competencia: voraz consciente 16 (N10 = 2), óptimo 18 (N09 = 2).
 13. Caso de control de la guía (casos/controles/control_v3_competencia.json): dos nodos, gamma = 1, B = 2,
     uA = (0, 6, 7), uB = (0, 5, 9): el voraz da (2, 0) con U = 7, el óptimo es (0, 2) con U = 9 y la
     heurística llega a 9.
Termina con código 0 si todo se cumple y 1 si algo falla.
"""
import math
import os
import random
import sys
from itertools import combinations, product

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from solucion import f_cobertura, seleccion_exacta_pd, reparto_voraz_general   # noqa: E402
from variante1_costos import (seleccion_exacta_pd_costos, seleccion_exacta_rp_costos, voraz_modificado,  # noqa: E402
                              enumeracion_parcial, voraz_razon, costo, GARANTIA_MODIFICADO, GARANTIA_ENUMERACION)
from variante3_grafo import (Grafo, reparto_aditivo, utilidad_aditiva_definicion, utilidad_competencia,  # noqa: E402
                             voraz_consciente, heuristica_competencia, exacto_competencia, optimo_separable)

EPS = 1e-9
SEG = os.path.join(RAIZ, "casos", "segunda_entrega")
fallas = []


def comprobar(cond, msg):
    if not cond:
        fallas.append(msg)
        print("FALLA:", msg)


def repartos(topes, B):
    """Todos los x con 0 <= x_i <= topes_i y sum x <= B."""
    return (y for y in product(*[range(t + 1) for t in topes]) if sum(y) <= B)


def variante1():
    n = 0
    for s in range(250):
        rng = random.Random(s)
        N, U = rng.randint(2, 9), rng.randint(2, 12)
        S = [set(rng.sample(range(U), rng.randint(1, U))) for _ in range(N)]
        c = [rng.randint(1, 4) for _ in range(N)]
        L = rng.randint(0, sum(c))
        mejor = max((f_cobertura(S, A) for r in range(N + 1) for A in combinations(range(N), r) if costo(c, A) <= L),
                    default=0)
        f_opt, A_opt, _ = seleccion_exacta_pd_costos(S, c, L)
        comprobar(f_opt == mejor and costo(c, A_opt) <= L and f_cobertura(S, A_opt) == f_opt,
                  f"V1 PD vs exhaustiva, semilla {s}")
        rp = seleccion_exacta_rp_costos(S, c, L)
        comprobar(rp[0] == mejor and costo(c, rp[1]) <= L and f_cobertura(S, rp[1]) == rp[0],
                  f"V1 ramificación y poda vs exhaustiva, semilla {s}")
        m, e = voraz_modificado(S, c, L), enumeracion_parcial(S, c, L)
        comprobar(costo(c, m["A"]) <= L and costo(c, e["A"]) <= L, f"V1 factibilidad, semilla {s}")
        comprobar(m["f"] >= GARANTIA_MODIFICADO * f_opt - EPS, f"V1 garantía modificado, semilla {s}")
        comprobar(e["f"] >= GARANTIA_ENUMERACION * f_opt - EPS, f"V1 garantía enumeración, semilla {s}")
        k = rng.randint(1, N - 1)
        comprobar(seleccion_exacta_pd_costos(S, [1] * N, k)[0] == seleccion_exacta_pd(S, k)[0],
                  f"V1 costos unitarios = base, semilla {s}")
        for ini in [()] + [A for A in combinations(range(N), 3) if costo(c, A) <= L][:3]:
            comprobar(voraz_razon(S, c, L, ini, traza=[])[:3] == voraz_razon(S, c, L, ini)[:3],
                      f"V1 voraz rápido = voraz trazado, semilla {s}, inicial {ini}")
            n += 1
        n += 6
    from instancias import cargar_v1
    i = cargar_v1(os.path.join(SEG, "variante_1.json"))
    e = enumeracion_parcial(i.S, i.costos, i.L)
    m = voraz_modificado(i.S, i.costos, i.L)
    comprobar(seleccion_exacta_pd_costos(i.S, i.costos, i.L)[0] == 12 and e["f"] == 12 and m["f"] == 12
              and costo(i.costos, m["A"]) <= 12 and sorted(m["A"]) == [0, 1, 4, 7],
              "V1 variante_1.json: voraz modificado {N01, N02, N05, N08} con f = 12 = f*")
    from variante1_costos import ejecutar_caso as ec1
    import json
    import tempfile
    d = json.load(open(os.path.join(SEG, "variante_1.json"), encoding="utf-8"))
    d["parametros"]["presupuesto_participacion_W"] = 0
    d["nodos"][0]["cubre"] = []
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, "borde.json")
        json.dump(d, open(ruta, "w", encoding="utf-8"))
        _, sal, _, _ = ec1(ruta, 1)
        comprobar(sal["restricciones_ok"] and sal["solucion_entregada"]["f"] == 0, "V1 W = 0 y cubre vacío")
    return n + 2


def variante2():
    n = 0
    for s in range(200):
        rng = random.Random(1000 + s)
        k, B = rng.randint(1, 3), rng.randint(0, 7)
        w = [rng.uniform(1, 10) for _ in range(k)]
        topes = [rng.randint(0, 5) for _ in range(k)]
        g = lambda i, x: w[i] * (math.log1p(x + 1) - math.log1p(x))
        x = reparto_voraz_general(g, k, B, topes)
        val = lambda y: sum(w[i] * math.log1p(y[i]) for i in range(k))
        mejor = max(val(y) for y in repartos(topes, B))
        comprobar(all(0 <= x[i] <= topes[i] for i in range(k)) and sum(x) <= B, f"V2 factibilidad, semilla {s}")
        comprobar(abs(val(x) - mejor) <= 1e-9, f"V2 voraz con topes óptimo, semilla {s}")
        n += 2
    from instancias import cargar_v2
    from variante2_rondas import simular, generar_fallas, POLITICAS
    i = cargar_v2(os.path.join(SEG, "variante_2.json"))
    esperado = {"uniforme": [30, 143, 171], "concentrada": [30, 178, 90]}
    for p in POLITICAS:
        tr = []
        r = simular(i, p, i.fallas, tr)
        comprobar([t["utilidad"] for t in tr] == esperado[p] and r["utilidad_total"] == sum(esperado[p]),
                  f"V2 variante_2.json, política {p}: {[t['utilidad'] for t in tr]}")
        n += 1
    tr = []
    simular(i, "uniforme", i.fallas, tr)
    comprobar([t["cupo"] for t in tr] == [5, 6, 5], "V2 variante_2.json: cupos uniformes 5, 6 (arrastre de 1), 5")
    tr = []
    simular(i, "concentrada", i.fallas, tr)
    comprobar([t["cupo"] for t in tr] == [7, 8, 2], "V2 variante_2.json: cupos concentrados 7, 8 (5 + arrastre de 3), 2")
    for s in range(60):
        f = generar_fallas(len(i.ids), i.T, 0.3, s)
        for p in POLITICAS:
            r = simular(i, p, f)
            comprobar(r["gastado"] <= i.B and all(v >= 0 for v in r["restante"]),
                      f"V2 presupuesto total y por nodo, semilla {s}, {p}")
            n += 1
    from instancias import cargar_v2 as c2
    ext = c2(os.path.join(RAIZ, "pruebas", "datos", "entrada_primera_entrega_completa.json"))
    for s in range(30):
        f = generar_fallas(len(ext.ids), ext.T, 0.3, s)
        for p in POLITICAS:
            r = simular(ext, p, f)
            comprobar(r["gastado"] <= ext.B and all(v >= 0 for v in r["restante"]), f"V2 caso 15 nodos, semilla {s}, {p}")
            n += 1
    return n + 1


def grafo_aleatorio(rng, k):
    peso = [[0.0] * k for _ in range(k)]
    for a in range(k):
        for b in range(a):
            if rng.random() < 0.6:
                peso[a][b] = peso[b][a] = rng.choice([1.0, round(rng.uniform(0.1, 1), 2)])
    return peso


def tabla_concava(rng, t):
    g = sorted((rng.randint(0, 9) for _ in range(t)), reverse=True)
    out = [0]
    for v in g:
        out.append(out[-1] + v)
    return out


def variante3():
    n = 0
    for s in range(150):
        rng = random.Random(5000 + s)
        k, B = rng.randint(2, 4), rng.randint(1, 7)
        tab = [tabla_concava(rng, 3) for _ in range(k)]
        topes = [3] * k
        u = lambda i, x: tab[i][x]
        th = tabla_concava(rng, 3)
        h = lambda x: th[x]
        G = Grafo(grafo_aleatorio(rng, k), list(range(k)))
        gam = rng.uniform(0, 1)
        x, pi = reparto_aditivo(u, h, G, B, gam, topes)
        Uad = lambda y: utilidad_aditiva_definicion(u, h, G, y, gam)
        best = max(Uad(y) for y in repartos(topes, B))
        v = lambda m, y: u(m, y) + gam * pi[m] * h(y)
        comprobar(abs(Uad(x) - best) <= 1e-7, f"V3 aditivo óptimo, semilla {s}")
        comprobar(abs(optimo_separable(v, k, B, topes)[0] - best) <= 1e-7, f"V3 aditivo PD, semilla {s}")
        comprobar(abs(Uad(x) - sum(v(m, x[m]) for m in range(k))) <= 1e-9, f"V3 separabilidad, semilla {s}")
        Bc = max(1, B)
        Uc = lambda y: utilidad_competencia(u, G, y, gam, Bc)
        x0, xh = heuristica_competencia(u, G, Bc, gam, topes)
        ex = exacto_competencia(u, G, Bc, gam, topes)
        bestc = max(Uc(y) for y in repartos(topes, Bc))
        comprobar(abs(ex[0] - bestc) <= 1e-9, f"V3 competencia: ramificación y poda = enumeración, semilla {s}")
        comprobar(Uc(xh) >= Uc(x0) - EPS and ex[0] >= Uc(xh) - EPS, f"V3 heurística/exacto, semilla {s}")
        n += 5
    # contraejemplo del informe
    u = lambda i, x: math.log1p(x)
    G = Grafo([[0, 1.0], [1.0, 0]], [0, 1])
    B, gam, topes = 3, 0.5, [3, 3]
    xc = voraz_consciente(u, G, B, gam, topes)
    Uc = lambda y: utilidad_competencia(u, G, y, gam, B)
    ex = exacto_competencia(u, G, B, gam, topes)
    x0, xh = heuristica_competencia(u, G, B, gam, topes)
    comprobar(xc == [2, 1] and abs(Uc(xc) - 1.3776) < 1e-4, "V3 contraejemplo: voraz consciente da (2,1)")
    comprobar(abs(ex[0] - math.log(4)) < 1e-9 and sorted(ex[1]) == [0, 3], "V3 contraejemplo: óptimo (3,0) con U = ln 4")
    comprobar(abs(Uc(xh) - math.log(4)) < 1e-9, "V3 contraejemplo: la heurística llega al óptimo")
    # entrada de la segunda entrega
    from instancias import cargar_v3
    from variante3_grafo import ejecutar_caso
    _, sal, _, _ = ejecutar_caso(os.path.join(SEG, "variante_3.json"), 1)
    ad, co = sal["aditivo"], sal["competencia"]
    comprobar(ad["U"] == 118 and ad["optimo_pd"]["U"] == 118, f"V3 variante_3.json aditivo: U = {ad['U']}")
    comprobar(co["voraz_consciente"]["U"] == 16 and co["voraz_consciente"]["x"] == {"N10": 2},
              f"V3 variante_3.json: voraz consciente {co['voraz_consciente']}")
    comprobar(co["exacto"]["U"] == 18 and co["exacto"]["x"] == {"N09": 2} and co["heuristica"]["U"] == 18,
              f"V3 variante_3.json: óptimo {co['exacto']}, heurística {co['heuristica']['U']}")
    comprobar(len(cargar_v3(os.path.join(SEG, "variante_3.json"))) == 2, "V3 variante_3.json trae aditivo y competencia")
    _, sal, _, _ = ejecutar_caso(os.path.join(RAIZ, "casos", "controles", "control_v3_competencia.json"), 1)
    co = sal["competencia"]
    comprobar(co["voraz_consciente"]["vector"] == [2, 0] and co["voraz_consciente"]["U"] == 7,
              f"V3 control de la guía: voraz (2, 0) con U = 7 ({co['voraz_consciente']})")
    comprobar(co["exacto"]["vector"] == [0, 2] and co["exacto"]["U"] == 9, "V3 control: óptimo (0, 2) con U = 9")
    comprobar(co["heuristica"]["vector"] == [0, 2] and co["heuristica"]["U"] == 9, "V3 control: la heurística llega a 9")
    return n + 10


def main():
    n = variante1() + variante2() + variante3()
    print(f"{n - len(fallas)} de {n} comprobaciones correctas")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
