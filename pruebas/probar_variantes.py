"""
Pruebas de las variantes contra métodos exhaustivos (instancias pequeñas, semillas fijas).

Uso (desde la raíz del repositorio):   python pruebas/probar_variantes.py

Variante 1 (costos):
  1. La PD OPT(i, b, C) da el mismo óptimo que revisar todos los subconjuntos con c(A) <= L.
  2. Con costos unitarios y L = k, coincide con la PD de la solución base (la base es un caso particular).
  3. Voraz modificado >= (1/2)(1 - 1/e) f*  y  enumeración parcial >= (1 - 1/e) f*  (Khuller et al., 1999).
Variante 2 (rondas):
  4. El voraz con topes (reparto_voraz_general) es óptimo frente a enumerar todos los repartos con
     0 <= x_i <= tope_i y sum x <= B (Lema de topes).
  5. En simulaciones aleatorias ningún nodo gasta más que su presupuesto total.
Variante 3 (grafo):
  6. Caso aditivo: el voraz sobre v_j es óptimo frente a la enumeración, y U(definición) = sum v_j.
  7. Caso de competencia: el contraejemplo del informe (dos nodos u = ln(1+x), p = 1, gamma = 1/2, B = 3)
     reproduce que el voraz consciente da (2, 1) con U = 1.3776 < ln 4 = U(3, 0), y la heurística lo corrige.
  8. La heurística nunca es peor que el voraz consciente y el exacto nunca es peor que la heurística.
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
from variante1_costos import (seleccion_exacta_pd_costos, voraz_modificado, enumeracion_parcial,  # noqa: E402
                              costo, GARANTIA_MODIFICADO, GARANTIA_ENUMERACION)
from variante3_grafo import (reparto_aditivo, utilidad_aditiva_definicion, utilidad_competencia,  # noqa: E402
                             voraz_consciente, heuristica_competencia, exacto_enumeracion, H)

EPS = 1e-9
fallas = []


def comprobar(cond, msg):
    if not cond:
        fallas.append(msg)
        print("FALLA:", msg)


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
        m, e = voraz_modificado(S, c, L), enumeracion_parcial(S, c, L)
        comprobar(costo(c, m["A"]) <= L and costo(c, e["A"]) <= L, f"V1 factibilidad, semilla {s}")
        comprobar(m["f"] >= GARANTIA_MODIFICADO * f_opt - EPS, f"V1 garantía modificado, semilla {s}")
        comprobar(e["f"] >= GARANTIA_ENUMERACION * f_opt - EPS, f"V1 garantía enumeración, semilla {s}")
        k = rng.randint(1, N - 1)
        comprobar(seleccion_exacta_pd_costos(S, [1] * N, k)[0] == seleccion_exacta_pd(S, k)[0],
                  f"V1 costos unitarios = base, semilla {s}")
        n += 5
    return n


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
        mejor = max(val(y) for y in product(*[range(t + 1) for t in topes]) if sum(y) <= B)
        comprobar(all(0 <= x[i] <= topes[i] for i in range(k)) and sum(x) <= B, f"V2 factibilidad, semilla {s}")
        comprobar(abs(val(x) - mejor) <= 1e-9, f"V2 voraz con topes óptimo, semilla {s}")
        n += 2
    from entrada import cargar_extendido
    from variante2_rondas import simular, generar_fallas, POLITICAS
    caso = os.path.join(RAIZ, "casos", "entrada_G2_red_15_nodos.json")
    ext = cargar_extendido(caso)
    for s in range(50):
        f = generar_fallas(ext.base.N, ext.T, 0.3, s)
        for p in POLITICAS:
            r = simular(ext, p, f)
            comprobar(all(0 <= v for v in r["restante"]), f"V2 presupuesto total, semilla {s}, {p}")
            n += 1
    return n


def variante3():
    n = 0
    u_log = lambda w: (lambda i, x: w[i] * math.log1p(x))
    for s in range(150):
        rng = random.Random(5000 + s)
        k, B = rng.randint(2, 4), rng.randint(1, 8)
        w = [rng.uniform(1, 10) for _ in range(k)]
        A = list(range(k))
        peso = [[0 if i == j else round(rng.random(), 2) for j in range(k)] for i in range(k)]
        for i in range(k):
            for j in range(i):
                peso[i][j] = peso[j][i]
        u = u_log(w)
        gam = rng.uniform(0, 1)
        x, pi = reparto_aditivo(u, H["log"], peso, A, B, gam)
        Uad = lambda y: utilidad_aditiva_definicion(u, H["log"], peso, A, y, gam)
        ex = exacto_enumeracion(Uad, k, B, suma_exacta=True)
        sep = sum(u(j, x[m]) + gam * pi[m] * math.log1p(x[m]) for m, j in enumerate(A))
        comprobar(abs(Uad(x) - ex[0]) <= 1e-7, f"V3 aditivo óptimo, semilla {s}")
        comprobar(abs(Uad(x) - sep) <= 1e-9, f"V3 separabilidad, semilla {s}")
        Uc = lambda y: utilidad_competencia(u, peso, A, y, gam, B)
        x0, xh = heuristica_competencia(u, peso, A, B, gam)
        exc = exacto_enumeracion(Uc, k, B)
        comprobar(Uc(xh) >= Uc(x0) - EPS and exc[0] >= Uc(xh) - EPS, f"V3 heurística/exacto, semilla {s}")
        n += 3
    # contraejemplo del informe
    u = u_log([1.0, 1.0])
    peso = [[0, 1.0], [1.0, 0]]
    A, B, gam = [0, 1], 3, 0.5
    xc = voraz_consciente(u, peso, A, B, gam)
    Uc = lambda y: utilidad_competencia(u, peso, A, y, gam, B)
    ex = exacto_enumeracion(Uc, 2, B)
    x0, xh = heuristica_competencia(u, peso, A, B, gam)
    comprobar(xc == [2, 1] and abs(Uc(xc) - 1.3776) < 1e-4, "V3 contraejemplo: voraz consciente da (2,1)")
    comprobar(abs(ex[0] - math.log(4)) < 1e-9 and sorted(ex[1]) == [0, 3], "V3 contraejemplo: óptimo (3,0) con U = ln 4")
    comprobar(abs(Uc(xh) - math.log(4)) < 1e-9, "V3 contraejemplo: la heurística llega al óptimo")
    return n + 3


def main():
    n = variante1() + variante2() + variante3()
    print(f"{n - len(fallas)} de {n} comprobaciones correctas")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
