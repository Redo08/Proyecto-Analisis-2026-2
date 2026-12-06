"""
Menú principal del proyecto — Subproyecto 2 (Grupo 2): reparto de presupuesto y selección de participantes.

    python src/menu.py                      # menú interactivo
    python src/menu.py --opcion 2           # sin preguntas: ejecuta la opción 2 sobre todos los casos
    python src/menu.py --opcion 5 casos/mi_caso.json -r 10
    python src/menu.py --opcion 4 entrada_grande/variante_3.json    # una entrada nueva con la misma estructura

Opciones:
    1  Solución base: selección voraz (Parte 2) + reparto voraz (Parte 1), con óptimo exacto por PD
    2  Variante 1: costos de participación y presupuesto L (Khuller, Moss y Naor, 1999)
    3  Variante 2: T rondas con fallas y presupuesto total por nodo (políticas uniforme y concentrada)
    4  Variante 3: nodos relacionados por un grafo (caso aditivo y caso de competencia)
    5  Ejecutar todo (1 a 4)
    0  Salir

Cada opción toma, de los archivos dados (por defecto casos/ y sus subcarpetas), los que traen los datos de
esa opción: la base usa el formato de la primera entrega; las variantes aceptan ese formato y el de la
segunda entrega (casos/segunda_entrega/variante_1.json, variante_2.json, variante_3.json).
Cada opción escribe resultados/<opción>/<caso>/{salida.json, traza.json, traza.md}, resumen.md y resumen.csv.
Todo lo que se muestra en consola queda además en resultados/ejecucion.log (historial: fecha, comando,
versión y plataforma de cada ejecución). Un caso con error se informa y no detiene a los demás.
Código de salida (modo --opcion): 0 si todas las restricciones se cumplen, 1 si alguna falla.
"""
import argparse
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from comun import RAIZ, version, consola_utf8, log, iniciar_log, ruta_txt   # noqa: E402
import ejecutar_casos                                 # noqa: E402
import variante1_costos                               # noqa: E402
import variante2_rondas                               # noqa: E402
import variante3_grafo                                # noqa: E402
from instancias import aplica, diagnostico            # noqa: E402

OPCIONES = {
    1: ("Solución base (selección voraz + reparto voraz)", "base",
        lambda rutas, d, r: ejecutar_casos.ejecutar(rutas, d, r)),
    2: ("Variante 1: costos de participación (Khuller et al., 1999)", "variante1_costos",
        lambda rutas, d, r: variante1_costos.ejecutar(rutas, d, r)),
    3: ("Variante 2: T rondas con fallas (uniforme vs. concentrada)", "variante2_rondas",
        lambda rutas, d, r: variante2_rondas.ejecutar(rutas, d, r)),
    4: ("Variante 3: nodos relacionados (aditivo y competencia)", "variante3_grafo",
        lambda rutas, d, r: variante3_grafo.ejecutar(rutas, d, r)),
}


def correr(opcion, entradas, salida, repeticiones):
    """Ejecuta una opción (1-4) o todas (5) sobre los archivos que traen los datos de esa opción.
    Devuelve True si todas las restricciones se cumplen."""
    elegidas = list(OPCIONES) if opcion == 5 else [opcion]
    ok = True
    for r in variante1_costos.archivos(entradas):                 # avisar de los archivos que no sirven
        if not any(aplica(r, v) for v in range(4)):
            log(f"Aviso: se omite {ruta_txt(r)}: {diagnostico(r)}")
    for o in elegidas:
        titulo, carpeta, fn = OPCIONES[o]
        log(f"\n=== {o}. {titulo} ===")
        rutas = variante1_costos.archivos(entradas, o - 1)
        if not rutas:
            log("Ninguno de los archivos trae los datos de esta opción; se omite.")
            ok &= opcion == 5
            continue
        log("Casos: " + ", ".join(ruta_txt(r) for r in rutas))
        try:
            ok_o = fn(rutas, os.path.join(salida, carpeta), repeticiones)
        except Exception as e:                                        # noqa: BLE001 — el menú nunca se cae
            log(f"Error ({type(e).__name__}): {e}")
            ok_o = False
        log(f"→ Resultados en {ruta_txt(os.path.join(salida, carpeta))} | restricciones: {'OK' if ok_o else 'FALLAN'}")
        ok &= ok_o
    return ok


def interactivo(entradas, salida, repeticiones):
    """Menú en consola. Se repite hasta elegir 0."""
    while True:
        print(f"\n{'=' * 72}\n Proyecto ADA 2026-B · Grupo 2 · Reparto de presupuesto y selección de "
              f"participantes\n Versión {version()} · entradas: {', '.join(os.path.relpath(e, RAIZ) if e.startswith(RAIZ) else e for e in entradas)}\n{'=' * 72}")
        for o, (titulo, _, _) in OPCIONES.items():
            print(f"  {o}. {titulo}")
        print("  5. Ejecutar todo (1 a 4)\n  0. Salir")
        try:
            eleccion = input("\nElija una opción: ").strip()
        except EOFError:
            return
        if eleccion == "0":
            return
        if eleccion not in {"1", "2", "3", "4", "5"}:
            print("Opción no válida.")
            continue
        correr(int(eleccion), entradas, salida, repeticiones)
        try:
            input("\nPresione Enter para volver al menú...")
        except EOFError:
            return


def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="*", default=[os.path.join(RAIZ, "casos")],
                    help="archivos .json y/o carpetas (por defecto casos/)")
    ap.add_argument("--opcion", type=int, choices=[1, 2, 3, 4, 5], help="ejecuta sin menú")
    ap.add_argument("-o", "--salida", default=os.path.join(RAIZ, "resultados"))
    ap.add_argument("-r", "--repeticiones", type=int, default=5, help="repeticiones para la mediana de tiempo")
    a = ap.parse_args()
    if not variante1_costos.archivos(a.entradas):
        sys.exit("No se encontraron casos .json")
    iniciar_log(a.salida, "menú" if a.opcion is None else f"menú, opción {a.opcion}")
    if a.opcion is None:
        interactivo(a.entradas, a.salida, a.repeticiones)
    else:
        sys.exit(0 if correr(a.opcion, a.entradas, a.salida, a.repeticiones) else 1)


if __name__ == "__main__":
    main()
