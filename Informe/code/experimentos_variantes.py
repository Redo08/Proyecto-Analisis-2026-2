"""
Validación experimental de las variantes del Subproyecto 2.

Ejecutar desde la raíz del repositorio:   python Informe/code/experimentos_variantes.py [experimento ...]
(sin argumentos, todos; con nombres, por ejemplo `v2_tiempo`, solo esos).
Genera:  Informe/img/v*.png  y  Informe/code/resultados_variantes.json

Usa las implementaciones de src/ (las mismas que ejecuta el menú). Instancias sintéticas con semillas fijas;
las de las Variantes 2 y 3 tienen la estructura de las entradas de la segunda entrega (src/generar_entrada_grande.py).
"""
import gc
import json
import math
import os
import random
import statistics
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, AQUI)

from variante1_costos import (voraz_modificado, voraz_razon, mejor_individual, enumeracion_parcial,  # noqa: E402
                              referencia_exacta, GARANTIA_MODIFICADO, GARANTIA_ENUMERACION)
from variante2_rondas import simular, comparar                                      # noqa: E402
from variante3_grafo import (Grafo, utilidad_competencia, voraz_consciente, voraz_ignora,  # noqa: E402
                             heuristica_competencia, exacto_competencia, reparto_aditivo,
                             utilidad_aditiva_definicion, optimo_separable)
from instancias import cargar_v2                                                    # noqa: E402
import generar_entrada_grande as gen                                                # noqa: E402
from experimentos import instancia_cobertura, estilo, grafica_medido_vs_teoria, AZUL, DORADO, IMG  # noqa: E402

SEMILLA = 2026
GRIS = "#555555"


def medir(fn, rep=3):
    ts = []
    for _ in range(rep):
        gc.collect()
        gc.disable()
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
        gc.enable()
    return statistics.median(ts)


# ------------------------------------------------------------------ Variante 1
def instancia_costos(N, semilla, tam_U=25):
    rng = random.Random(semilla)
    S = instancia_cobertura(N, tam_U, 2, 7, semilla)
    c = [rng.randint(1, 5) for _ in range(N)]
    L = round(N / 3 * statistics.mean(c))
    return S, c, L


def exp_v1_razon():
    filas = []
    for N in (8, 10, 12, 14, 16):
        rm, re, opt_m, opt_e = [], [], 0, 0
        for rep in range(100):
            S, c, L = instancia_costos(N, SEMILLA * 100 + N * 1000 + rep)
            f_opt = referencia_exacta(S, c, L)[0]
            fm, fe = voraz_modificado(S, c, L)["f"], enumeracion_parcial(S, c, L)["f"]
            rm.append(fm / f_opt)
            re.append(fe / f_opt)
            opt_m += fm == f_opt
            opt_e += fe == f_opt
        filas.append(dict(N=N, min_mod=min(rm), media_mod=statistics.mean(rm), opt_mod=opt_m,
                          min_enum=min(re), media_enum=statistics.mean(re), opt_enum=opt_e, n=100))
    return filas


def exp_v1_tiempo_mod():
    filas = []
    for N in (100, 200, 300, 400, 500, 600):
        S, c, L = instancia_costos(N, SEMILLA + N, tam_U=20 * N)   # |U| grande: la cobertura no se satura
        L = 10                                                     # caben pocos nodos; el resto se descarta uno a uno
        directo = lambda: (voraz_razon(S, c, L, perezoso=False), mejor_individual(S, c, L))
        t = medir(directo)
        t_lazy = medir(lambda: voraz_modificado(S, c, L))
        g = N * N
        filas.append(dict(N=N, t=t, g=g, r=t / g, t_perezoso=t_lazy))
    return filas


def exp_v1_tiempo_enum():
    filas = []
    for N in (10, 13, 16, 19, 22, 25):
        S, c, L = instancia_costos(N, SEMILLA + 7 * N)
        t = medir(lambda: enumeracion_parcial(S, c, L), 1)
        g = math.comb(N, 3) * N * N
        filas.append(dict(N=N, t=t, g=g, r=t / g))
    return filas


# ------------------------------------------------------------------ Variante 2
def inst_rondas(n, T, semilla, aleatorias=True):
    """Instancia con la estructura de variante_2.json (generar_entrada_grande); fallas aleatorias si se pide."""
    d = gen.variante_2(n, random.Random(semilla), T)
    if aleatorias:
        del d["fallas"]
    ruta = os.path.join(AQUI, f"_tmp_v2_{n}_{T}.json")
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(d, fh)
    try:
        return cargar_v2(ruta)
    finally:
        os.remove(ruta)


def exp_v2_politicas():
    filas = []
    seg = cargar_v2(os.path.join(RAIZ, "casos", "segunda_entrega", "variante_2.json"))
    seg.fallas = None
    configs = [("variante_2.json (N = 10, T = 3), fallas aleatorias", seg),
               ("sintética (N = 40, T = 8)", inst_rondas(40, 8, SEMILLA))]
    for nombre, inst in configs:
        for q in (0.0, 0.1, 0.2, 0.3, 0.5):
            c = comparar(inst, q, SEMILLA, 200)
            filas.append(dict(config=nombre, q=q, uni=c["uniforme"]["utilidad_media"], uni_d=c["uniforme"]["utilidad_desv"],
                              con=c["concentrada"]["utilidad_media"], con_d=c["concentrada"]["utilidad_desv"],
                              gast_uni=c["uniforme"]["fraccion_gastada_media"],
                              gast_con=c["concentrada"]["fraccion_gastada_media"],
                              uni_mejor=c["pareado"]["uniforme_mejor"], con_mejor=c["pareado"]["concentrada_mejor"],
                              empates=c["pareado"]["empates"]))
    return filas


def exp_v2_tiempo():
    filas = []
    for T in (5, 10, 20, 40, 80, 160):
        inst = inst_rondas(40, T, SEMILLA)
        inst.P = [10 * T] * len(inst.P)                       # que el presupuesto por nodo no se agote antes
        inst.u = lambda i, x, _w=[1 + (i % 7) for i in range(40)]: _w[i] * math.log1p(x)
        inst.B = 8 * T
        f = [set(random.Random(SEMILLA + t).sample(range(40), 8)) for t in range(T)]
        t = medir(lambda: simular(inst, "uniforme", f))
        filas.append(dict(T=T, t=t, g=T, r=t / T))
    return filas


# ------------------------------------------------------------------ Variante 3
def instancia_grafo(n, semilla, tope=3):
    """Tablas cóncavas, grafo camino + n//2 aristas al azar con p = 1 (como variante_3.json)."""
    rng = random.Random(semilla)
    tab = [gen.tabla_concava(rng, tope, 12) for _ in range(n)]
    th = gen.tabla_concava(rng, tope, 4)
    peso = [[0.0] * n for _ in range(n)]
    for e in gen.grafo(n, rng, max(1, n // 2)):
        a, b = int(e["u"][1:]) - 1, int(e["v"][1:]) - 1
        peso[a][b] = peso[b][a] = 1.0
    return tab, th, peso


def exp_v3_competencia():
    filas = []
    for n, B, gam in ((6, 4, 0.5), (8, 4, 0.5), (20, 6, 0.5), (6, 4, 1.0), (8, 4, 1.0), (20, 6, 1.0)):
        r_ign, r_cv, r_he, opt_cv, opt_he, ad_ok = [], [], [], 0, 0, 0
        for rep in range(100):
            tab, th, peso = instancia_grafo(n, SEMILLA + 1000 * n + 10 * B + rep + int(gam * 10) * 77)
            u = lambda i, x: tab[i][x]
            G = Grafo(peso, list(range(n)))
            topes = [min(3, B)] * n
            Uc = lambda y: utilidad_competencia(u, G, y, gam, B)
            ign = voraz_ignora(u, G, B, topes)
            x0, xh = heuristica_competencia(u, G, B, gam, topes)
            ex = exacto_competencia(u, G, B, gam, topes, xh)[0]
            r_ign.append(Uc(ign) / ex)
            r_cv.append(Uc(x0) / ex)
            r_he.append(Uc(xh) / ex)
            opt_cv += abs(Uc(x0) - ex) <= 1e-9
            opt_he += abs(Uc(xh) - ex) <= 1e-9
            h = lambda x: th[x]
            xa, pi = reparto_aditivo(u, h, G, B, 1.0, topes)
            v = lambda m, y: u(m, y) + pi[m] * h(y)
            Ua = lambda y: utilidad_aditiva_definicion(u, h, G, y, 1.0)
            ad_ok += abs(Ua(xa) - optimo_separable(v, n, B, topes)[0]) <= 1e-7
        filas.append(dict(k=n, B=B, gamma=gam, min_ign=min(r_ign), media_ign=statistics.mean(r_ign),
                          min_cv=min(r_cv), media_cv=statistics.mean(r_cv), opt_cv=opt_cv,
                          min_he=min(r_he), media_he=statistics.mean(r_he), opt_he=opt_he, aditivo_opt=ad_ok, n=100))
    return filas


def exp_v3_tiempo():
    filas = []
    n = 30
    _, _, peso = instancia_grafo(n, SEMILLA)
    G = Grafo(peso, list(range(n)))
    w = [1 + (i % 9) for i in range(n)]
    u = lambda i, x: w[i] * math.log1p(x)
    for B in (100, 200, 400, 800, 1600, 3200):
        t = medir(lambda: voraz_consciente(u, G, B, 0.3, [B] * n))
        g = B * (n + G.aristas)
        filas.append(dict(B=B, k=n, aristas=G.aristas, t=t, g=g, r=t / g))
    return filas


def exp_v3_tiempo_aditivo():
    """Reparto aditivo: T = O(n + |E| + B log n). Se varía n con B = 4n y tope = B (sin topes efectivos)."""
    filas = []
    for n in (250, 500, 1000, 2000, 4000, 8000):
        G = grafo_disperso(n, SEMILLA)
        w = [1 + (i % 9) for i in range(n)]
        u = lambda i, x: w[i] * math.log1p(x)
        B = 4 * n
        t = medir(lambda: reparto_aditivo(u, lambda x: math.log1p(x), G, B, 0.5, [B] * n))
        g = n + G.aristas + B * math.log2(n)
        filas.append(dict(n=n, B=B, aristas=G.aristas, t=t, g=g, r=t / g))
    return filas


def exp_v3_tiempo_heuristica():
    """Heurística (búsqueda local con arranques): una iteración cuesta O(n^2 B d_max). Se varía n con B = 4."""
    filas = []
    B = 4
    for n in (10, 20, 40, 80, 160, 320):
        tab, _, peso = instancia_grafo(n, SEMILLA + n)
        u = lambda i, x: tab[i][x]
        G = Grafo(peso, list(range(n)))
        d = max(len(v) for v in G.vec)
        caja = {}
        t = medir(lambda: caja.__setitem__("x", heuristica_competencia(u, G, B, 1.0, [3] * n)))
        g = n * n * B * d
        filas.append(dict(n=n, B=B, d_max=d, t=t, g=g, r=t / g))
    return filas


def grafo_disperso(n, semilla):
    """Grafo camino + n/2 aristas al azar (p = 1), construido directo en listas de vecinos (sin matriz n x n)."""
    rng = random.Random(semilla)
    E = {(i, i + 1) for i in range(n - 1)}
    while len(E) < n - 1 + n // 2:
        a, b = sorted(rng.sample(range(n), 2))
        E.add((a, b))
    G = Grafo.__new__(Grafo)
    G.A, G.n = list(range(n)), n
    G.vec = [[] for _ in range(n)]
    for a, b in sorted(E):
        G.vec[a].append((b, 1.0))
        G.vec[b].append((a, 1.0))
    G.aristas = len(E)
    return G


# ------------------------------------------------------------------ gráficas
def grafica_politicas(filas, archivo):
    confs = list(dict.fromkeys(f["config"] for f in filas))
    fig, axs = plt.subplots(1, len(confs), figsize=(9.5, 3.4))
    for ax, cf in zip(axs, confs):
        fs = [f for f in filas if f["config"] == cf]
        q = [f["q"] for f in fs]
        ax.errorbar(q, [f["uni"] for f in fs], yerr=[f["uni_d"] for f in fs], fmt="o-", color=AZUL, lw=2, ms=6,
                    capsize=3, label="uniforme")
        ax.errorbar(q, [f["con"] for f in fs], yerr=[f["con_d"] for f in fs], fmt="s--", color=DORADO, lw=2, ms=6,
                    capsize=3, label="concentrada")
        estilo(ax, cf, "probabilidad de falla $q$", "utilidad total media")
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, archivo), dpi=200)
    plt.close(fig)


def grafica_razones(filas, claves, etiquetas, titulo, archivo, xlab, cota=None, etiqueta_cota=None):
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    xs = range(len(filas))
    estilos = [("o-", AZUL), ("s--", DORADO), ("^:", GRIS)]
    for (clave, et), (m, col) in zip(zip(claves, etiquetas), estilos):
        ax.plot(xs, [f[clave] for f in filas], m, color=col, lw=2, ms=6, label=et)
    if cota is not None:
        for v, et in zip(cota, etiqueta_cota):
            ax.axhline(v, color=GRIS, lw=1, ls=":")
            ax.text(len(filas) - 1, v + 0.01, et, ha="right", fontsize=8, color=GRIS)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([xlab(f) for f in filas], fontsize=8)
    estilo(ax, titulo, "", "razón mínima frente al óptimo")
    ax.legend(frameon=True, framealpha=0.9, fontsize=8, loc="best")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, archivo), dpi=200)
    plt.close(fig)


EXPERIMENTOS = {
    "v1_razon": exp_v1_razon, "v1_tiempo_mod": exp_v1_tiempo_mod, "v1_tiempo_enum": exp_v1_tiempo_enum,
    "v2_politicas": exp_v2_politicas, "v2_tiempo": exp_v2_tiempo, "v3_competencia": exp_v3_competencia,
    "v3_tiempo": exp_v3_tiempo, "v3_tiempo_aditivo": exp_v3_tiempo_aditivo,
    "v3_tiempo_heuristica": exp_v3_tiempo_heuristica,
}

if __name__ == "__main__":
    # Sin argumentos corre todos los experimentos. Con nombres (p. ej. `v2_tiempo`) corre solo esos y conserva
    # los demás resultados de resultados_variantes.json; las gráficas se regeneran siempre.
    ARCHIVO = os.path.join(AQUI, "resultados_variantes.json")
    pedidos = sys.argv[1:] or list(EXPERIMENTOS)
    desconocidos = [p for p in pedidos if p not in EXPERIMENTOS]
    if desconocidos:
        sys.exit(f"Experimentos desconocidos: {desconocidos}. Opciones: {', '.join(EXPERIMENTOS)}")
    R = {}
    if sys.argv[1:] and os.path.exists(ARCHIVO):
        with open(ARCHIVO) as fh:
            R = json.load(fh)
    for nombre in pedidos:
        print(f"{nombre} ...")
        R[nombre] = EXPERIMENTOS[nombre]()
    R = {k: R[k] for k in EXPERIMENTOS if k in R}
    with open(ARCHIVO, "w") as fh:
        json.dump(R, fh, indent=2)
    grafica_razones(R["v1_razon"], ["min_mod", "min_enum"], ["voraz modificado", "enumeración parcial"],
                    "Variante 1: peor razón en 100 instancias por tamaño", "v1_razon.png", lambda f: f"N={f['N']}",
                    [GARANTIA_MODIFICADO, GARANTIA_ENUMERACION], ["(1/2)(1−1/e)", "1−1/e"])
    grafica_medido_vs_teoria(R["v1_tiempo_mod"], "N", "Variante 1: voraz modificado", "$N$", "v1_tiempo_mod.png")
    grafica_medido_vs_teoria(R["v1_tiempo_enum"], "N", "Variante 1: enumeración parcial", "$N$", "v1_tiempo_enum.png")
    grafica_politicas(R["v2_politicas"], "v2_politicas.png")
    grafica_medido_vs_teoria(R["v2_tiempo"], "T", "Variante 2: simulación de $T$ rondas", "$T$", "v2_tiempo.png")
    grafica_razones(R["v3_competencia"], ["min_ign", "min_cv", "min_he"],
                    ["ignora la competencia", "voraz consciente", "heurística"],
                    "Variante 3 (competencia): peor razón en 100 instancias", "v3_razon.png",
                    lambda f: f"n={f['k']}, B={f['B']}, γ={f['gamma']:g}")
    grafica_medido_vs_teoria(R["v3_tiempo"], "B", "Variante 3: voraz consciente ($n=30$)", "$B$", "v3_tiempo.png")
    grafica_medido_vs_teoria(R["v3_tiempo_aditivo"], "n", "Variante 3: reparto aditivo ($B=4n$)", "$n$",
                             "v3_tiempo_aditivo.png")
    grafica_medido_vs_teoria(R["v3_tiempo_heuristica"], "n", "Variante 3: heurística de competencia ($B=4$)", "$n$",
                             "v3_tiempo_heuristica.png")
    print(json.dumps(R, indent=1))
