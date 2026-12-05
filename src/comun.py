"""
Utilidades compartidas por las variantes: versión, medición de tiempo, escritura de salidas y tablas.
"""
import json
import os
import platform
import statistics
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
EPS = 1e-9


def version():
    """Versión de la entrega (archivo VERSION de la raíz); se estampa en todas las salidas."""
    with open(os.path.join(RAIZ, "VERSION"), encoding="utf-8") as fh:
        return fh.read().strip()


def entorno():
    """Versión de Python y sistema operativo, para acompañar los tiempos."""
    return dict(python=platform.python_version(), sistema=platform.platform())


def medir(fn, repeticiones, presupuesto_s=3.0):
    """Ejecuta fn() hasta `repeticiones` veces y devuelve (mediana, todas) en segundos (time.perf_counter).

    Si las ejecuciones ya hechas suman más de `presupuesto_s` segundos, no repite más (así una entrada
    grande no multiplica un algoritmo lento por las repeticiones); la mediana es de las que se hicieron.
    """
    ts = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
        if sum(ts) > presupuesto_s:
            break
    return statistics.median(ts), ts


def chk(nombre, esperado, obtenido, cumple):
    """Un chequeo de verificación calculado (no una afirmación genérica)."""
    return dict(nombre=nombre, esperado=esperado, obtenido=obtenido, cumple=bool(cumple))


def escribir(dir_caso, salida, traza, md):
    """Escribe salida.json, traza.json y traza.md en dir_caso (lo crea si no existe)."""
    os.makedirs(dir_caso, exist_ok=True)
    for nombre, obj in (("salida.json", salida), ("traza.json", traza)):
        with open(os.path.join(dir_caso, nombre), "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(dir_caso, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(md)


def tabla(encabezados, filas):
    """Tabla Markdown a partir de encabezados y filas (listas de valores ya formateados)."""
    L = ["| " + " | ".join(encabezados) + " |", "|" + "---|" * len(encabezados)]
    L += ["| " + " | ".join(str(v) for v in f) + " |" for f in filas]
    return L


def tabla_verificacion(cs):
    """Sección de verificación de restricciones en Markdown."""
    filas = [[c["nombre"], c["esperado"], c["obtenido"], "CUMPLE" if c["cumple"] else "NO CUMPLE"] for c in cs]
    return tabla(["Chequeo", "Esperado", "Obtenido", "Estado"], filas)


def ids(caso, idx):
    """Cambia índices de nodo por sus ids del archivo."""
    return [caso.ids[j] for j in idx]


def natural(x):
    """Clave de orden natural: 'e2' antes que 'e10'."""
    import re
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", str(x))]


def f3(v):
    """Número con 3 decimales (o el valor tal cual si no es real)."""
    return f"{v:.3f}" if isinstance(v, float) else v


def consola_utf8():
    """En Windows la consola puede no ser UTF-8; así los símbolos (→, Σ, γ) no rompen la salida."""
    import sys
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
