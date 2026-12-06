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


# --------------------------------------------------------------------------- historial de ejecución
_LOG = {"ruta": None}


def iniciar_log(dir_salida, descripcion=""):
    """Abre (o continúa) el historial de ejecución `dir_salida`/ejecucion.log.

    Cada ejecución agrega un encabezado con fecha, comando, versión y plataforma; después, todo lo que se
    imprime con log() queda también en el archivo. Si ya hay un historial abierto (por ejemplo, el del
    menú), no se abre otro.
    """
    import datetime
    import sys
    if _LOG["ruta"] is not None:
        return _LOG["ruta"]
    os.makedirs(dir_salida, exist_ok=True)
    _LOG["ruta"] = os.path.join(dir_salida, "ejecucion.log")
    cab = ["", "=" * 100,
           f"Ejecución: {datetime.datetime.now().isoformat(timespec='seconds')}"
           + (f" · {descripcion}" if descripcion else ""),
           "Comando: python " + " ".join(sys.argv),
           f"Versión {version()} · Python {platform.python_version()} · {platform.platform()}",
           "=" * 100]
    with open(_LOG["ruta"], "a", encoding="utf-8") as fh:
        fh.write("\n".join(cab) + "\n")
    return _LOG["ruta"]


def log(msg=""):
    """Imprime en consola y agrega la línea al historial de ejecución (si está abierto)."""
    if _LOG["ruta"] is not None:                  # primero el historial: no se pierde aunque falle la consola
        with open(_LOG["ruta"], "a", encoding="utf-8") as fh:
            fh.write(f"{msg}\n")
    try:
        print(msg, flush=True)
    except (BrokenPipeError, OSError):
        pass


def error_de_caso(etiqueta, ruta, e):
    """Registra el error de un caso sin detener la ejecución de los demás."""
    log(f"[{etiqueta}] {os.path.basename(ruta)}: ERROR ({type(e).__name__}): {e} — se sigue con los demás casos")


def escribir_resumen(dir_salida, titulo, encabezados, filas, notas=()):
    """Escribe resumen.md (tabla Markdown) y resumen.csv (mismas columnas, separador ';') en dir_salida."""
    import csv
    os.makedirs(dir_salida, exist_ok=True)
    L = [f"# {titulo} (versión {version()})", ""]
    for nota in notas:
        L += [nota, ""]
    L += tabla(encabezados, filas)
    with open(os.path.join(dir_salida, "resumen.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(dir_salida, "resumen.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(encabezados)
        w.writerows(filas)


def ms(t):
    """Segundos -> texto en milisegundos con 3 decimales."""
    return f"{t * 1e3:.3f} ms"


def conjunto_txt(nombres):
    """Lista de ids como texto corto: [N01, N02, N05]."""
    return "[" + ", ".join(str(x) for x in nombres) + "]"


def reparto_txt(x):
    """dict id -> unidades como texto: N01=2, N05=1 (solo x > 0)."""
    partes = [f"{k}={v}" for k, v in x.items() if v]
    return ", ".join(partes) if partes else "ninguno"


def ruta_txt(p):
    """Ruta para mostrar: relativa a la raíz del repositorio si está dentro de él."""
    p = os.path.abspath(p)
    return os.path.relpath(p, RAIZ) if p.startswith(RAIZ + os.sep) else p
