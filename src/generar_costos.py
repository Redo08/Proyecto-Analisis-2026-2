"""
Agrega costos de participación sintéticos a un caso que no los trae (Variante 1).

La Variante 1 reemplaza el cupo k por un presupuesto de participación L: cada nodo j tiene un costo
entero c_j > 0 y la selección debe cumplir sum_{j en A} c_j <= L. Si el caso recibido no incluye esos
datos, este script los genera de forma reproducible (misma semilla => mismos costos) y deja
constancia del origen en la clave "_origen_costos" del JSON.

Por defecto L = round(k * costo promedio), es decir, el presupuesto alcanza en promedio para k nodos,
igual que el cupo de la solución base.

Uso (desde la raíz del repositorio):
    python src/generar_costos.py casos/caso.json -o casos/caso.json
    python src/generar_costos.py casos/caso.json -o casos/c.json --min 1 --max 5 --L 14 --semilla 7
"""
import argparse
import json
import random


def asignar_costos(nodos, minimo=1, maximo=5, semilla=2026):
    """Asigna a cada nodo un costo entero uniforme en [minimo, maximo].

    Args:
        nodos:   lista de dicts de nodo (se modifica: se agrega/reemplaza "costo_participacion").
        minimo:  costo mínimo (>= 1).
        maximo:  costo máximo (>= minimo).
        semilla: semilla del generador.

    Returns:
        La lista de costos asignados, en el orden de los nodos.
    """
    rng = random.Random(semilla)
    costos = [rng.randint(minimo, maximo) for _ in nodos]
    for n, c in zip(nodos, costos):
        n["costo_participacion"] = c
    return costos


def main():
    """Interfaz de línea de comandos: lee un caso, agrega costos y L y escribe el resultado."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help="caso .json de partida")
    ap.add_argument("-o", "--salida", required=True, help="archivo .json a escribir")
    ap.add_argument("--min", type=int, default=1, dest="minimo", help="costo mínimo (1)")
    ap.add_argument("--max", type=int, default=5, dest="maximo", help="costo máximo (5)")
    ap.add_argument("--L", type=int, default=None, help="presupuesto de participación (por defecto round(k * costo promedio))")
    ap.add_argument("--semilla", type=int, default=2026, help="semilla (2026)")
    a = ap.parse_args()
    if not 1 <= a.minimo <= a.maximo:
        ap.error("se exige 1 <= min <= max")
    with open(a.entrada, encoding="utf-8") as fh:
        d = json.load(fh)
    costos = asignar_costos(d["nodos"], a.minimo, a.maximo, a.semilla)
    k = d["parametros"]["cupo_participantes_por_ronda_k"]
    L = a.L if a.L is not None else round(k * sum(costos) / len(costos))
    d["parametros"]["presupuesto_participacion_L"] = L
    d["_origen_costos"] = (f"sintéticos: semilla {a.semilla}, costos enteros en [{a.minimo}, {a.maximo}], "
                           f"L = {L}" + ("" if a.L is not None else " = round(k * costo promedio)")
                           + " (src/generar_costos.py)")
    with open(a.salida, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
    print(f"Escrito {a.salida} (L = {L})")


if __name__ == "__main__":
    main()
