"""
Validación experimental de las variantes del Subproyecto 2.

Ejecutar desde la raíz del repositorio:   python Informe/code/experimentos_variantes.py
Genera:  Informe/img/v*.png  y  Informe/code/resultados_variantes.json

Usa las implementaciones de src/ (las mismas que ejecuta el menú). Instancias sintéticas con semillas fijas.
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

from entrada import Caso, CasoExtendido, PARAMETROS_VARIANTES                       # noqa: E402
from variante1_costos import (voraz_modificado, enumeracion_parcial, seleccion_exacta_pd_costos,  # noqa: E402
                              GARANTIA_MODIFICADO, GARANTIA_ENUMERACION)
from variante2_rondas import simular, generar_fallas, comparar, POLITICAS            # noqa: E402
from variante3_grafo import (utilidad_competencia, voraz_consciente, heuristica_competencia,  # noqa: E402
                             exacto_enumeracion, reparto_aditivo, utilidad_aditiva_definicion, H)
from solucion import reparto_voraz_general                                          # noqa: E402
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
            f_opt = seleccion_exacta_pd_costos(S, c, L)[0]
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
        t = medir(lambda: voraz_modificado(S, c, L))
        g = N * N
        filas.append(dict(N=N, t=t, g=g, r=t / g))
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
def caso_rondas(N, T, P, semilla, k=5, B=30):
    rng = random.Random(semilla)
    S = instancia_cobertura(N, 40, 3, 8, semilla)
    base = Caso(f"sintetico_{N}_{T}", N, k, B, [f"N{i + 1:02d}" for i in range(N)],
                [round(rng.uniform(5, 15), 1) for _ in range(N)], S, {"tipo": "log"})
    return CasoExtendido(base, None, None, T, [P] * N, None, dict(PARAMETROS_VARIANTES))


def exp_v2_politicas():
    filas = []
    configs = [("caso docente (T = 3, P_i = 18)", 15, 3, 18), ("sintético (N = 30, T = 10, P_i = 30)", 30, 10, 30)]
    for nombre, N, T, P in configs:
        if N == 15:
            from entrada import cargar_extendido
            ext = cargar_extendido(os.path.join(RAIZ, "casos", "entrada_G2_red_15_nodos.json"))
        else:
            ext = caso_rondas(N, T, P, SEMILLA)
        for q in (0.0, 0.1, 0.2, 0.3, 0.5):
            c = comparar(ext, q, SEMILLA, 200)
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
        ext = caso_rondas(30, T, 6 * T, SEMILLA)
        f = generar_fallas(30, T, 0.1, SEMILLA)
        t = medir(lambda: simular(ext, "uniforme", f))
        g = T
        filas.append(dict(T=T, t=t, g=g, r=t / g))
    return filas


# ------------------------------------------------------------------ Variante 3
def instancia_grafo(k, semilla):
    rng = random.Random(semilla)
    w = [rng.uniform(1, 15) for _ in range(k)]
    peso = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i):
            peso[i][j] = peso[j][i] = round(rng.uniform(0.2, 0.8), 2)
    return w, peso


def exp_v3_competencia():
    filas = []
    for k, B, gam in ((3, 12, 0.3), (4, 12, 0.3), (5, 10, 0.3), (3, 12, 0.8), (4, 12, 0.8), (5, 10, 0.8)):
        r_ign, r_cv, r_he, opt_cv, opt_he, ad_ok = [], [], [], 0, 0, 0
        for rep in range(100):
            w, peso = instancia_grafo(k, SEMILLA + 1000 * k + rep + int(gam * 10) * 77)
            u = lambda i, x: w[i] * math.log1p(x)
            A = list(range(k))
            Uc = lambda y: utilidad_competencia(u, peso, A, y, gam, B)
            ign = reparto_voraz_general(lambda i, x: u(i, x + 1) - u(i, x), k, B)
            x0, xh = heuristica_competencia(u, peso, A, B, gam)
            ex = exacto_enumeracion(Uc, k, B)[0]
            r_ign.append(Uc(ign) / ex)
            r_cv.append(Uc(x0) / ex)
            r_he.append(Uc(xh) / ex)
            opt_cv += abs(Uc(x0) - ex) <= 1e-9
            opt_he += abs(Uc(xh) - ex) <= 1e-9
            xa, _ = reparto_aditivo(u, H["log"], peso, A, B, 0.5)
            Ua = lambda y: utilidad_aditiva_definicion(u, H["log"], peso, A, y, 0.5)
            ad_ok += abs(Ua(xa) - exacto_enumeracion(Ua, k, B, suma_exacta=True)[0]) <= 1e-7
        filas.append(dict(k=k, B=B, gamma=gam, min_ign=min(r_ign), media_ign=statistics.mean(r_ign),
                          min_cv=min(r_cv), media_cv=statistics.mean(r_cv), opt_cv=opt_cv,
                          min_he=min(r_he), media_he=statistics.mean(r_he), opt_he=opt_he, aditivo_opt=ad_ok, n=100))
    return filas


def exp_v3_tiempo():
    filas = []
    k = 10
    w, peso = instancia_grafo(k, SEMILLA)
    u = lambda i, x: w[i] * math.log1p(x)
    for B in (250, 500, 1000, 2000, 4000, 8000):
        t = medir(lambda: voraz_consciente(u, peso, list(range(k)), B, 0.3))
        g = B * k
        filas.append(dict(B=B, k=k, t=t, g=g, r=t / g))
    return filas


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
    ax.legend(frameon=False, fontsize=8, loc="center right")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, archivo), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    R = {}
    print("V1 razones ...");            R["v1_razon"] = exp_v1_razon()
    print("V1 tiempo modificado ...");  R["v1_tiempo_mod"] = exp_v1_tiempo_mod()
    print("V1 tiempo enumeración ..."); R["v1_tiempo_enum"] = exp_v1_tiempo_enum()
    print("V2 políticas ...");          R["v2_politicas"] = exp_v2_politicas()
    print("V2 tiempo ...");             R["v2_tiempo"] = exp_v2_tiempo()
    print("V3 competencia ...");        R["v3_competencia"] = exp_v3_competencia()
    print("V3 tiempo ...");             R["v3_tiempo"] = exp_v3_tiempo()
    with open(os.path.join(AQUI, "resultados_variantes.json"), "w") as fh:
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
                    lambda f: f"k={f['k']}, γ={f['gamma']}")
    grafica_medido_vs_teoria(R["v3_tiempo"], "B", "Variante 3: voraz consciente ($k=10$)", "$B$", "v3_tiempo.png")
    print(json.dumps(R, indent=1))
