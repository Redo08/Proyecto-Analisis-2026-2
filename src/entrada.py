"""
Lectura y validación de un caso (archivo JSON).

Convierte el archivo de entrada en un objeto `Caso` listo para los algoritmos y rechaza, con un
mensaje que nombra el caso, cualquier dato inválido. El formato completo está en
docs/manual_tecnico.md §4. Las claves que este módulo no conoce se ignoran (así, un caso con campos
de variantes no soportadas, como grafo de influencia, costos de participación o rondas, se ejecuta
igual con la solución base).
"""
import json
import os
from dataclasses import dataclass

from utilidades import validar


@dataclass
class Caso:
    """Un caso de prueba ya validado. Los nodos se identifican por su posición 0..N-1 en el archivo.

    Atributos:
        nombre:    nombre del archivo sin extensión (identifica el caso en resultados/).
        N:         número de nodos.
        k:         cupo de participantes (1 <= k < N).
        B:         presupuesto de ruido, en unidades enteras (>= 0).
        ids:       ids de los nodos ("N01", ...) en el orden del archivo; ids[i] es el nodo i.
        coef:      coef[i] = coeficiente_utilidad (w_i > 0) del nodo i.
        S:         S[i] = conjunto (set) de categorías de datos del nodo i (clave "cubre"); f(A) = |unión de S[j]|.
        utilidad:  especificación de u_i(x), p. ej. {"tipo": "log"} (ver utilidades.py).
    """
    nombre: str
    N: int
    k: int
    B: int
    ids: list
    coef: list
    S: list
    utilidad: dict


def _exigir(cond, msg):
    """Lanza ValueError(msg) si `cond` es falsa. Evita repetir if/raise en las validaciones."""
    if not cond:
        raise ValueError(msg)


def cargar(ruta, utilidad=None):
    """Lee `ruta` (JSON), valida todos los campos y devuelve un `Caso`.

    Args:
        ruta:     camino del archivo .json.
        utilidad: especificación de u_i(x) que, si no es None, tiene prioridad sobre la clave
                  "funcion_utilidad" del archivo (así lo usa la opción --utilidad de la CLI).

    Returns:
        Caso con las categorías de cada nodo convertidas a conjuntos.

    Raises:
        ValueError: faltan claves obligatorias (si falta "cubre", el mensaje indica cómo
            generarlo), numero_nodos no coincide con len(nodos), ids repetidos, k fuera de
            1 <= k < N, B no entero o negativo, coeficiente <= 0, categorías vacías o función de
            utilidad inválida.
        OSError / json.JSONDecodeError: el archivo no existe o no es JSON válido.

    Complejidad: O(N + total de categorías).
    """
    with open(ruta, encoding="utf-8") as fh:
        d = json.load(fh)
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    for clave in ("parametros", "nodos"):
        _exigir(clave in d, f"{nombre}: falta la clave '{clave}'")
    p = d["parametros"]
    for clave in ("numero_nodos", "cupo_participantes_por_ronda_k", "presupuesto_ruido_por_ronda_B"):
        _exigir(clave in p, f"{nombre}: falta parametros.{clave}")

    nodos = d["nodos"]
    N = len(nodos)
    _exigir(p["numero_nodos"] == N, f"{nombre}: numero_nodos={p['numero_nodos']} pero hay {N} nodos")
    ids = [n["id"] for n in nodos]
    _exigir(len(set(ids)) == N, f"{nombre}: ids de nodos repetidos")
    k, B = p["cupo_participantes_por_ronda_k"], p["presupuesto_ruido_por_ronda_B"]
    _exigir(isinstance(k, int) and 1 <= k < N, f"{nombre}: se exige 1 <= k < N (k={k}, N={N})")
    _exigir(isinstance(B, int) and B >= 0, f"{nombre}: B debe ser un entero >= 0 (B={B})")
    coef = [n["coeficiente_utilidad"] for n in nodos]
    _exigir(all(c > 0 for c in coef), f"{nombre}: todo coeficiente_utilidad debe ser > 0")

    cubre = [n.get("cubre", n.get("categorias")) for n in nodos]       # 'categorias': nombre anterior
    sin_cat = [ids[i] for i, c in enumerate(cubre) if c is None]
    _exigir(not sin_cat, f"{nombre}: falta 'cubre' en los nodos {sin_cat[:5]}. "
                         "Se pueden generar con: python src/generar_categorias.py <caso.json> -o <salida.json>")
    S = [set(c) for c in cubre]
    vacios = [ids[i] for i, s in enumerate(S) if not s]
    _exigir(not vacios, f"{nombre}: nodos con 'cubre' vacío: {vacios[:5]}")

    try:
        spec = validar(utilidad or d.get("funcion_utilidad"))
    except ValueError as e:
        raise ValueError(f"{nombre}: {e}") from None

    return Caso(nombre, N, k, B, ids, coef, S, spec)


@dataclass
class CasoExtendido:
    """Caso con los datos que usan las variantes, además de los de la solución base.

    Atributos:
        base:      el `Caso` de la solución base (categorías, k, B, coeficientes, utilidad).
        costos:    costos[i] = costo_participacion (entero > 0) del nodo i, o None si el caso no los trae.
        L:         presupuesto de participación (Variante 1), o None.
        T:         número de rondas (Variante 2), o None.
        P:         P[i] = presupuesto_total_nodo del nodo i para las T rondas (Variante 2), o None.
        peso:      peso[i][j] = peso_influencia de la arista {i, j} (simétrico, 0 si no hay arista;
                   Variante 3), o None si el caso no trae grafo.
        params:    parámetros de modelado de las variantes (q, semillas, gamma, h), con los valores por
                   defecto del equipo completados (ver PARAMETROS_VARIANTES).
    """
    base: Caso
    costos: list
    L: int
    T: int
    P: list
    peso: list
    params: dict


# Parámetros de modelado que la entrada recibida no fija. Son decisiones del equipo y pueden
# cambiarse en el JSON (clave "parametros_variantes") o desde la línea de comandos del menú.
PARAMETROS_VARIANTES = {
    "probabilidad_falla_q": 0.1,       # Variante 2: probabilidad de que un nodo falle en una ronda
    "semilla_fallas": 2026,            # Variante 2: semilla de la simulación que se traza
    "simulaciones": 200,               # Variante 2: simulaciones para comparar políticas
    "gamma_aditivo": 0.5,              # Variante 3: peso del efecto de los vecinos (caso aditivo)
    "h_aditivo": "log",                # Variante 3: h(x) del caso aditivo (log: ln(1+x), sqrt: sqrt(1+x)-1)
    "gamma_competencia": 0.3,          # Variante 3: intensidad de la competencia, 0 <= gamma <= 1
}


def cargar_extendido(ruta, utilidad=None):
    """Carga el caso con `cargar` y agrega, si están, los datos de las variantes.

    Los campos de cada variante son opcionales aquí; cada variante exige los suyos al ejecutarse,
    con un mensaje que indica qué falta y cómo generarlo.

    Raises:
        ValueError: costos no enteros positivos, L negativo, T < 1, presupuesto_total_nodo negativo,
            aristas con nodos desconocidos, lazos, pesos fuera de [0, 1] o parámetros inválidos.

    Complejidad: O(N + |E| + N^2) (la matriz de pesos es N x N).
    """
    caso = cargar(ruta, utilidad)
    with open(ruta, encoding="utf-8") as fh:
        d = json.load(fh)
    nombre, p, nodos = caso.nombre, d["parametros"], d["nodos"]
    pos = {i: n for n, i in enumerate(caso.ids)}

    costos = L = None
    if all("costo_participacion" in n for n in nodos):
        costos = [n["costo_participacion"] for n in nodos]
        _exigir(all(isinstance(c, int) and c > 0 for c in costos),
                f"{nombre}: costo_participacion debe ser un entero > 0")
        L = p.get("presupuesto_participacion_L")
        _exigir(isinstance(L, int) and L >= 0, f"{nombre}: falta parametros.presupuesto_participacion_L (entero >= 0)")

    T = p.get("numero_rondas")
    P = None
    if T is not None:
        _exigir(isinstance(T, int) and T >= 1, f"{nombre}: numero_rondas debe ser un entero >= 1")
    if all("presupuesto_total_nodo" in n for n in nodos):
        P = [n["presupuesto_total_nodo"] for n in nodos]
        _exigir(all(isinstance(x, int) and x >= 0 for x in P),
                f"{nombre}: presupuesto_total_nodo debe ser un entero >= 0")

    peso = None
    if "grafo" in d:
        peso = [[0.0] * caso.N for _ in range(caso.N)]
        for e in d["grafo"]:
            _exigir(e["u"] in pos and e["v"] in pos, f"{nombre}: arista con nodo desconocido {e}")
            _exigir(e["u"] != e["v"], f"{nombre}: el grafo no admite lazos ({e['u']})")
            w = e["peso_influencia"]
            _exigir(0 <= w <= 1, f"{nombre}: peso_influencia fuera de [0, 1] en {e}")
            a, b = pos[e["u"]], pos[e["v"]]
            peso[a][b] = peso[b][a] = float(w)

    params = dict(PARAMETROS_VARIANTES)
    params.update(d.get("parametros_variantes", {}))
    _exigir(0 <= params["probabilidad_falla_q"] < 1, f"{nombre}: se exige 0 <= q < 1")
    _exigir(params["simulaciones"] >= 1, f"{nombre}: simulaciones debe ser >= 1")
    _exigir(params["gamma_aditivo"] >= 0, f"{nombre}: gamma_aditivo debe ser >= 0")
    _exigir(0 <= params["gamma_competencia"] <= 1, f"{nombre}: se exige 0 <= gamma_competencia <= 1")
    _exigir(params["h_aditivo"] in ("log", "sqrt"), f"{nombre}: h_aditivo debe ser 'log' o 'sqrt'")
    return CasoExtendido(caso, costos, L, T, P, peso, params)
