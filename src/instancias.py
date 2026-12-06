"""
Lectura de las entradas de las variantes en sus dos formatos y conversión a una instancia por variante.

Formatos aceptados (se reconocen solos; ver docs/manual_tecnico.md §4 y §10):

  * Segunda entrega (formato de la profesora, `casos/segunda_entrega/`): un archivo por variante.
      - Variante 1: parametros.variante = "costos_participacion"; nodos con "cubre" y
        "costo_participacion"; presupuesto "presupuesto_participacion_W". Solo hay selección.
      - Variante 2: parametros.variante = "rondas_con_fallas"; nodos con "cubre", "presupuesto_total_nodo"
        y "utilidad" (tabla: la posición x es u(x)); k = "cupo_participantes_por_ronda_k"; B =
        "presupuesto_ruido_B" (TOTAL para las T rondas); fallas fijadas en "fallas.por_ronda".
      - Variante 3: dos entradas, "aditivo" y "competencia", cada una con parametros (B =
        "presupuesto_ruido_B", "gamma"), "grafo" (aristas u-v, sin pesos) y nodos con "utilidad" y
        "presupuesto_total_nodo"; el aditivo trae además la tabla "h". Participan todos los nodos.
  * Primera entrega (`casos/entrada_G2_red_15_nodos.json`): un solo archivo con "cubre",
    coeficientes w_i (u_i = w_i ln(1+x)), k y B por ronda. Puede traer además los campos de las variantes
    (ejemplo: `pruebas/datos/entrada_primera_entrega_completa.json`).

Las utilidades dadas por tabla se usan tal cual: u(i, x) = tabla_i[x]. Las precondiciones del voraz
(tablas crecientes y cóncavas) se comprueban y se informan en la salida; si no se cumplen, el programa
corre igual pero lo advierte.
"""
import json
import math
import os
from dataclasses import dataclass, field

from entrada import cargar_extendido
from utilidades import construir, describir

H_FUNC = {"log": lambda x: math.log1p(x), "sqrt": lambda x: math.sqrt(1 + x) - 1}
H_TEXTO = {"log": "ln(1+x)", "sqrt": "sqrt(1+x) - 1"}


def _exigir(cond, msg):
    if not cond:
        raise ValueError(msg)


def _leer(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def nombre_de(ruta):
    return os.path.splitext(os.path.basename(ruta))[0]


# --------------------------------------------------------------------------- reconocer el formato
def formato(d):
    """'segunda_entrega', 'primera_entrega' o None."""
    if "aditivo" in d or "competencia" in d:
        return "segunda_entrega"
    p = d.get("parametros", {})
    if p.get("variante") in ("costos_participacion", "rondas_con_fallas"):
        return "segunda_entrega"
    if "presupuesto_ruido_por_ronda_B" in p and "nodos" in d:
        return "primera_entrega"
    return None


def aplica(ruta, variante):
    """True si el archivo trae los datos de la variante (0 = solución base, 1, 2 o 3). No lanza errores."""
    try:
        d = _leer(ruta)
    except (OSError, ValueError):
        return False
    fm = formato(d)
    if fm == "segunda_entrega":
        v = d.get("parametros", {}).get("variante")
        return {1: v == "costos_participacion", 2: v == "rondas_con_fallas",
                3: "aditivo" in d or "competencia" in d}.get(variante, False)
    if fm == "primera_entrega":
        n = d["nodos"]
        return {0: True,
                1: all("costo_participacion" in x for x in n),
                2: "numero_rondas" in d["parametros"] and all("presupuesto_total_nodo" in x for x in n),
                3: "grafo" in d}[variante]
    return False


def diagnostico(ruta):
    """Por qué un archivo no sirve para ninguna opción (para avisarlo en consola en lugar de ignorarlo)."""
    try:
        d = _leer(ruta)
    except (OSError, ValueError) as e:
        return f"no se puede leer como JSON ({type(e).__name__}: {e})"
    if not isinstance(d, dict) or formato(d) is None:
        return "formato no reconocido (no es una entrada de la solución base ni de las variantes)"
    return "no trae los datos de ninguna opción"


# --------------------------------------------------------------------------- piezas comunes
def _ids(nombre, nodos, numero):
    ids = [n["id"] for n in nodos]
    _exigir(len(set(ids)) == len(ids), f"{nombre}: ids de nodos repetidos")
    if numero is not None:
        _exigir(numero == len(ids), f"{nombre}: numero_nodos={numero} pero hay {len(ids)} nodos")
    return ids


def _conjuntos(nombre, nodos, clave="cubre"):
    """S_j = conjunto de elementos que cubre el nodo j. La clave es obligatoria, pero puede estar vacía
    (un nodo que no cubre nada es un dato válido: nunca aporta a f)."""
    faltan = [n["id"] for n in nodos if not isinstance(n.get(clave), list)]
    _exigir(not faltan, f"{nombre}: nodos sin la lista '{clave}': {faltan[:5]}")
    return [set(n[clave]) for n in nodos]


def _entero(nombre, valor, campo, minimo=0):
    _exigir(isinstance(valor, int) and not isinstance(valor, bool) and valor >= minimo,
            f"{nombre}: {campo} debe ser un entero >= {minimo} (es {valor!r})")
    return valor


def _tablas(nombre, nodos):
    """Tablas de utilidad y topes por nodo. tope_i = min(presupuesto_total_nodo, len(tabla) - 1)."""
    tablas, topes = [], []
    for n in nodos:
        t = n.get("utilidad")
        _exigir(isinstance(t, list) and len(t) >= 1 and all(isinstance(v, (int, float)) for v in t),
                f"{nombre}: el nodo {n['id']} necesita 'utilidad' (lista de números, posición x = u(x))")
        P = _entero(nombre, n.get("presupuesto_total_nodo", len(t) - 1), f"presupuesto_total_nodo de {n['id']}")
        _exigir(P <= len(t) - 1, f"{nombre}: el nodo {n['id']} tiene presupuesto_total_nodo={P} pero su tabla "
                                 f"de utilidad solo llega a x={len(t) - 1}")
        tablas.append([float(v) for v in t])
        topes.append(P)
    return tablas, topes


def precondiciones_tabla(nombre_tabla, ids, tablas):
    """Comprueba que cada tabla sea creciente (ganancias >= 0) y cóncava (ganancias no crecientes).

    Returns: lista de chequeos (dict nombre, esperado, obtenido, cumple).
    """
    malos_crec, malos_conc = [], []
    for i, t in zip(ids, tablas):
        g = [t[x + 1] - t[x] for x in range(len(t) - 1)]
        if any(v < -1e-12 for v in g):
            malos_crec.append(i)
        if any(g[x] < g[x + 1] - 1e-12 for x in range(len(g) - 1)):
            malos_conc.append(i)
    return [dict(nombre=f"{nombre_tabla}: creciente (ganancias >= 0)", esperado="todos los nodos",
                 obtenido="sí" if not malos_crec else f"no: {malos_crec[:5]}", cumple=not malos_crec),
            dict(nombre=f"{nombre_tabla}: cóncava (ganancias no crecientes)", esperado="todos los nodos",
                 obtenido="sí" if not malos_conc else f"no: {malos_conc[:5]}", cumple=not malos_conc)]


def _grafo(nombre, aristas, ids):
    """Matriz simétrica de pesos p_ij. Sin 'peso_influencia' el peso es 1 (vecinos en el sentido del enunciado)."""
    pos = {x: m for m, x in enumerate(ids)}
    N = len(ids)
    peso = [[0.0] * N for _ in range(N)]
    ponderado = False
    for e in aristas:
        _exigir(e.get("u") in pos and e.get("v") in pos, f"{nombre}: arista con nodo desconocido {e}")
        _exigir(e["u"] != e["v"], f"{nombre}: el grafo no admite lazos ({e['u']})")
        w = e.get("peso_influencia", 1)
        ponderado |= "peso_influencia" in e
        _exigir(isinstance(w, (int, float)) and 0 <= w <= 1, f"{nombre}: peso_influencia fuera de [0, 1] en {e}")
        a, b = pos[e["u"]], pos[e["v"]]
        peso[a][b] = peso[b][a] = float(w)
    return peso, ponderado


# --------------------------------------------------------------------------- Variante 1
@dataclass
class Inst1:
    """Selección con costos de participación: max f(A) = |unión de S_j| sujeto a sum c_j <= L.

    reparto: None (segunda entrega: solo selección) o dict(B, u, descripcion) para repartir B entre los
    elegidos con la Parte 1 (primera entrega).
    """
    nombre: str
    formato: str
    ids: list
    S: list
    costos: list
    L: int
    etiqueta_L: str
    origen_costos: str
    reparto: dict = None


def cargar_v1(ruta):
    d = _leer(ruta)
    nombre, fm = nombre_de(ruta), formato(d)
    if fm == "segunda_entrega":
        p, nodos = d["parametros"], d["nodos"]
        _exigir(p.get("variante") == "costos_participacion", f"{nombre}: no es una entrada de la Variante 1")
        ids = _ids(nombre, nodos, p.get("numero_nodos"))
        S = _conjuntos(nombre, nodos)
        c = [_entero(nombre, n.get("costo_participacion"), f"costo_participacion de {n['id']}", 1) for n in nodos]
        L = _entero(nombre, p.get("presupuesto_participacion_W"), "parametros.presupuesto_participacion_W")
        return Inst1(nombre, fm, ids, S, c, L, "W", "dados en la entrada")
    if fm == "primera_entrega":
        ext = cargar_extendido(ruta)
        _exigir(ext.costos is not None,
                f"{nombre}: la Variante 1 necesita 'costo_participacion' en cada nodo y "
                "parametros.presupuesto_participacion_L. Se pueden generar con: python src/generar_costos.py")
        b = ext.base
        rep = dict(B=b.B, u=construir(b.utilidad, b.coef), coef=b.coef, utilidad=b.utilidad,
                   descripcion=describir(b.utilidad))
        return Inst1(nombre, fm, b.ids, b.S, ext.costos, ext.L, "L", d.get("_origen_costos", "dados en la entrada"),
                     rep)
    raise ValueError(f"{nombre}: formato de entrada no reconocido")


# --------------------------------------------------------------------------- Variante 2
@dataclass
class Inst2:
    """T rondas con fallas.

    B es el presupuesto de ruido TOTAL para las T rondas; cada política decide cuánto se puede gastar en
    cada ronda y lo que una ronda no gasta pasa a la siguiente. P[i] = presupuesto_total_nodo (tope de lo
    que el nodo i puede recibir en todo el proyecto). u(i, x) = utilidad del nodo i con x unidades en una
    ronda. fallas[t] = conjunto de índices que fallan en la ronda t+1, o None si se sortean con q.
    """
    nombre: str
    formato: str
    ids: list
    S: list
    k: int
    T: int
    B: int
    P: list
    u: object
    descripcion_u: str
    tablas: list
    fallas: list
    q: float
    semilla: int
    simulaciones: int
    nota_B: str = ""


def cargar_v2(ruta):
    d = _leer(ruta)
    nombre, fm = nombre_de(ruta), formato(d)
    if fm == "segunda_entrega":
        p, nodos = d["parametros"], d["nodos"]
        _exigir(p.get("variante") == "rondas_con_fallas", f"{nombre}: no es una entrada de la Variante 2")
        ids = _ids(nombre, nodos, p.get("numero_nodos"))
        S = _conjuntos(nombre, nodos)
        T = _entero(nombre, p.get("numero_rondas"), "parametros.numero_rondas", 1)
        k = _entero(nombre, p.get("cupo_participantes_por_ronda_k"), "parametros.cupo_participantes_por_ronda_k", 1)
        B = _entero(nombre, p.get("presupuesto_ruido_B"), "parametros.presupuesto_ruido_B")
        tablas, P = _tablas(nombre, nodos)
        fal = d.get("fallas", {})
        pv = d.get("parametros_variantes", {})
        fallas = None
        if fal.get("modo", "fijadas") == "fijadas" and "por_ronda" in fal:
            pos = {x: m for m, x in enumerate(ids)}
            _exigir(len(fal["por_ronda"]) == T, f"{nombre}: fallas.por_ronda debe tener {T} rondas")
            for r in fal["por_ronda"]:
                _exigir(all(x in pos for x in r), f"{nombre}: falla de un nodo desconocido en {r}")
            fallas = [{pos[x] for x in r} for r in fal["por_ronda"]]
        u = lambda i, x, _t=tablas: _t[i][x]
        return Inst2(nombre, fm, ids, S, k, T, B, P, u, "tabla 'utilidad' de cada nodo (posición x = u(x))",
                     tablas, fallas, fal.get("probabilidad", pv.get("probabilidad_falla_q", 0.1)),
                     pv.get("semilla_fallas", 2026), pv.get("simulaciones", 200),
                     "presupuesto_ruido_B: total para las T rondas")
    if fm == "primera_entrega":
        ext = cargar_extendido(ruta)
        b = ext.base
        _exigir(ext.T is not None and ext.P is not None,
                f"{nombre}: la Variante 2 necesita parametros.numero_rondas y 'presupuesto_total_nodo' en cada nodo")
        pr = ext.params
        return Inst2(nombre, fm, b.ids, b.S, b.k, ext.T, b.B * ext.T, ext.P, construir(b.utilidad, b.coef),
                     describir(b.utilidad), None, None, pr["probabilidad_falla_q"], pr["semilla_fallas"],
                     pr["simulaciones"],
                     f"presupuesto_ruido_por_ronda_B = {b.B} por ronda, B = {b.B} × T = {b.B * ext.T} en total")
    raise ValueError(f"{nombre}: formato de entrada no reconocido")


# --------------------------------------------------------------------------- Variante 3
@dataclass
class Inst3:
    """Reparto con nodos relacionados (modo 'aditivo' o 'competencia') entre los participantes A.

    peso[i][j] = p_ij (1 si son vecinos y la entrada no trae pesos; 0 si no son vecinos).
    topes[i] = máximo de unidades del nodo i (None = sin tope). h(x) solo en el aditivo.
    seleccion: None (participan todos) o dict(A, f, traza) si los participantes salen de la Parte 2.
    """
    nombre: str
    formato: str
    modo: str
    ids: list
    A: list
    B: int
    gamma: float
    peso: list
    ponderado: bool
    u: object
    descripcion_u: str
    tablas: list
    topes: list
    h: object = None
    descripcion_h: str = ""
    tabla_h: list = None
    seleccion: dict = None
    coef: list = None
    utilidad: dict = None
    nota: str = ""
    extra: dict = field(default_factory=dict)


def _v3_segunda(nombre, sub, modo):
    p, nodos = sub["parametros"], sub["nodos"]
    ids = _ids(nombre, nodos, p.get("numero_nodos"))
    B = _entero(nombre, p.get("presupuesto_ruido_B"), f"{modo}.parametros.presupuesto_ruido_B")
    gamma = p.get("gamma")
    _exigir(isinstance(gamma, (int, float)) and gamma >= 0, f"{nombre}: {modo}.parametros.gamma debe ser >= 0")
    if modo == "competencia":
        _exigir(gamma <= 1, f"{nombre}: en competencia se exige 0 <= gamma <= 1")
        _exigir(B > 0, f"{nombre}: en competencia B debe ser > 0 (aparece dividiendo)")
    tablas, topes = _tablas(nombre, nodos)
    peso, ponderado = _grafo(nombre, sub.get("grafo", []), ids)
    u = lambda i, x, _t=tablas: _t[i][x]
    inst = Inst3(nombre, "segunda_entrega", modo, ids, list(range(len(ids))), B, float(gamma), peso, ponderado, u,
                 "tabla 'utilidad' de cada nodo (posición x = u(x))", tablas, topes,
                 nota="Participan todos los nodos de la entrada")
    if modo == "aditivo":
        th = sub.get("h")
        _exigir(isinstance(th, list) and len(th) >= max(topes) + 1 and all(isinstance(v, (int, float)) for v in th),
                f"{nombre}: el aditivo necesita la tabla 'h' con al menos {max(topes) + 1} valores")
        th = [float(v) for v in th]
        inst.h, inst.descripcion_h, inst.tabla_h = (lambda x, _t=th: _t[x]), "tabla 'h' de la entrada", th
    return inst


def cargar_v3(ruta):
    """Devuelve la lista de instancias de la Variante 3 del archivo (aditivo y/o competencia)."""
    d = _leer(ruta)
    nombre, fm = nombre_de(ruta), formato(d)
    if fm == "segunda_entrega":
        modos = [m for m in ("aditivo", "competencia") if m in d]
        _exigir(modos, f"{nombre}: no es una entrada de la Variante 3")
        return [_v3_segunda(nombre, d[m], m) for m in modos]
    if fm == "primera_entrega":
        from solucion import seleccion_voraz_traza
        ext = cargar_extendido(ruta)
        b = ext.base
        _exigir(ext.peso is not None, f"{nombre}: la Variante 3 necesita la clave 'grafo'")
        tr = []
        A, fA = seleccion_voraz_traza(b.S, b.k, tr)
        u = construir(b.utilidad, b.coef)
        pr = ext.params
        ponderado = any(ext.peso[i][j] not in (0.0, 1.0) for i in range(b.N) for j in range(b.N))
        comun = dict(ids=b.ids, A=A, B=b.B, peso=ext.peso, ponderado=ponderado, u=u,
                     descripcion_u=describir(b.utilidad), tablas=None, topes=None,
                     seleccion=dict(A=A, f=fA, traza=tr, k=b.k), coef=b.coef, utilidad=b.utilidad,
                     nota=f"Participan los k = {b.k} nodos de la selección voraz (Parte 2)")
        hn = pr["h_aditivo"]
        return [Inst3(nombre, fm, "aditivo", gamma=pr["gamma_aditivo"], h=H_FUNC[hn], descripcion_h=H_TEXTO[hn], **comun),
                Inst3(nombre, fm, "competencia", gamma=pr["gamma_competencia"], **comun)]
    raise ValueError(f"{nombre}: formato de entrada no reconocido")
