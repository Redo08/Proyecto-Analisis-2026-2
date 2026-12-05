"""
Genera entradas sintéticas con la MISMA estructura que los archivos de la segunda entrega
(casos/segunda_entrega/variante_1.json, variante_2.json y variante_3.json), pero del tamaño que se pida.
Sirve para ensayar la sustentación, donde se recibirá una entrada más grande con esa estructura.

También genera la solución base (formato de casos/entrada_G2_red_15_nodos.json, con "cubre"). Con
--compleja los conjuntos son más grandes y se solapan más, los grafos son más densos y los topes mayores.

Uso (desde la raíz):
    python src/generar_entrada_grande.py -n 50 -o casos/sinteticas/n50
    python src/menu.py --opcion 5 casos/sinteticas/n50
    python src/generar_entrada_grande.py -n 200 --solo 1 --compleja --sufijo -o entradas_grandes/variante_1

Los datos son aleatorios con semilla fija (por defecto 2026) y cumplen las condiciones del enunciado:
utilidades crecientes y cóncavas (en tabla), h creciente y cóncava, grafo no dirigido sin lazos.
"""
import argparse
import json
import os
import random


def tabla_concava(rng, tope, escala):
    """Tabla u(0..tope) creciente y cóncava: ganancias enteras positivas no crecientes."""
    g = sorted((rng.randint(1, escala) for _ in range(tope)), reverse=True)
    t = [0]
    for v in g:
        t.append(t[-1] + v)
    return t


def ids(n):
    ancho = max(2, len(str(n)))
    return [f"N{i + 1:0{ancho}d}" for i in range(n)]


def conjunto(rng, U, minimo, maximo, prefijo="e"):
    return [f"{prefijo}{x}" for x in sorted(rng.sample(range(1, U + 1), rng.randint(minimo, maximo)))]


def base(n, rng, compleja=False):
    """Solución base: k participantes, B unidades, coeficiente w_i y categorías "cubre" (con solapamiento)."""
    U = max(20, min(2 * n, 100_000))
    s_min, s_max = (5, 30) if compleja else (3, 7)
    nodos = [dict(id=i, coeficiente_utilidad=round(rng.uniform(1, 100), 1),
                  cubre=conjunto(rng, U, min(s_min, U), min(s_max, U), "C")) for i in ids(n)]
    k = max(2, min(n - 1, 200, n // 20 if n >= 100 else n // 3))
    return dict(parametros=dict(numero_nodos=n, cupo_participantes_por_ronda_k=k, presupuesto_ruido_por_ronda_B=min(5 * n, 100_000)),
                nodos=nodos)


def variante_1(n, rng, compleja=False):
    U = max(12, 2 * n if compleja else int(1.2 * n))
    s_min, s_max = (2, 12) if compleja else (1, 4)
    nodos = [dict(id=i, costo_participacion=rng.randint(1, 20 if compleja else 6),
                  cubre=conjunto(rng, U, s_min, min(s_max, U))) for i in ids(n)]
    W = max(6, round(sum(x["costo_participacion"] for x in nodos) / 4))
    return dict(caso="variante_1", parametros=dict(variante="costos_participacion", numero_nodos=n,
                                                   presupuesto_participacion_W=W,
                                                   f="cardinalidad de la unión de cubre"), nodos=nodos)


def variante_2(n, rng, T=None, compleja=False):
    T = T or max(3, n // 10)
    k = max(2, n // 5)
    nodos, e = [], 1
    for i in ids(n):
        P = rng.randint(1, 10 if compleja else 4)
        if compleja:                                                 # conjuntos que se solapan
            cubre = conjunto(rng, 3 * n, 2, min(15, 3 * n))
        else:
            c = rng.randint(1, 6)
            cubre = [f"e{x}" for x in range(e, e + c)]
            e += c
        nodos.append(dict(id=i, presupuesto_total_nodo=P, utilidad=tabla_concava(rng, P, 50), cubre=cubre))
    B = round(sum(x["presupuesto_total_nodo"] for x in nodos) * 0.6)
    fallas = [sorted(rng.sample([x["id"] for x in nodos], rng.randint(0, n // 3))) for _ in range(T)]
    return dict(caso="variante_2", parametros=dict(variante="rondas_con_fallas", numero_nodos=n, numero_rondas=T,
                                                   cupo_participantes_por_ronda_k=k, presupuesto_ruido_B=B),
                fallas=dict(modo="fijadas", por_ronda=fallas), nodos=nodos)


def grafo(n, rng, extra):
    v = ids(n)
    E = {(v[i], v[i + 1]) for i in range(n - 1)}                      # camino N01-...-Nn
    while len(E) < n - 1 + extra:
        a, b = sorted(rng.sample(range(n), 2))
        E.add((v[a], v[b]))
    return [dict(u=a, v=b) for a, b in sorted(E)]


def variante_3(n, rng, compleja=False):
    G = grafo(n, rng, 3 * n if compleja and n >= 10 else max(1, n // 2))
    tope = 5 if compleja else 3
    ad = dict(parametros=dict(variante="grafo_aditivo", numero_nodos=n, presupuesto_ruido_B=max(4, (4 * n) // 5),
                              gamma=1),
              h=tabla_concava(rng, tope, 4), grafo=G,
              nodos=[dict(id=i, presupuesto_total_nodo=tope, utilidad=tabla_concava(rng, tope, 10)) for i in ids(n)])
    co = dict(parametros=dict(variante="grafo_competencia", numero_nodos=n, presupuesto_ruido_B=max(2, n // 5),
                              gamma=1), grafo=G,
              nodos=[dict(id=i, presupuesto_total_nodo=tope, utilidad=tabla_concava(rng, tope, 12)) for i in ids(n)])
    return dict(caso="variante_3", aditivo=ad, competencia=co)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-n", type=int, default=50, help="número de nodos (por defecto 50)")
    ap.add_argument("-o", "--salida", required=True, help="carpeta donde escribir variante_1/2/3.json")
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--solo", nargs="+", choices=["base", "1", "2", "3"], help="qué archivos generar (por defecto todos)")
    ap.add_argument("--compleja", action="store_true", help="conjuntos más grandes y solapados, grafo más denso")
    ap.add_argument("--sufijo", action="store_true", help="agrega _n<N> al nombre (los resultados no se pisan)")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    todos = (("base", "base", base), ("1", "variante_1", variante_1), ("2", "variante_2", variante_2),
             ("3", "variante_3", variante_3))
    for clave, nombre, f in todos:
        if a.solo and clave not in a.solo:
            continue
        d = f(a.n, random.Random(f"{a.semilla}-{nombre}"), compleja=a.compleja)
        d["_origen"] = (f"sintético: src/generar_entrada_grande.py -n {a.n} --semilla {a.semilla} --solo {clave}"
                        + (" --compleja" if a.compleja else ""))
        if a.sufijo:
            nombre = f"{nombre}_n{a.n}"
        with open(os.path.join(a.salida, nombre + ".json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
    print(f"Entradas de {a.n} nodos escritas en {a.salida}")


if __name__ == "__main__":
    main()
