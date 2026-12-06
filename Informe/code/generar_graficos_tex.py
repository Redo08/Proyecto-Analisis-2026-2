"""
Escribe Informe/tex/graficos.tex (validación experimental) a partir de los JSON de resultados, para que las
tablas del informe correspondan siempre a la última corrida (nada se copia a mano).

    python Informe/code/experimentos.py            # base      -> code/resultados.json
    python Informe/code/experimentos_variantes.py  # variantes -> code/resultados_variantes.json
    python Informe/code/generar_graficos_tex.py    # -> tex/graficos.tex
"""
import json
import math
import os
import platform

AQUI = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(AQUI, "resultados.json"), encoding="utf-8"))
V = json.load(open(os.path.join(AQUI, "resultados_variantes.json"), encoding="utf-8"))


def mil(n):
    return f"{int(n):,}".replace(",", "\\,")


def ms(t):
    v = t * 1000
    return f"{v:.2f}" if v < 10 else f"{v:.1f}"


def cien(x):
    if x >= 1e7:
        m, e = f"{x:.2e}".split("e")
        return f"${m}\\times10^{{{int(e)}}}$"
    return mil(x)


def sci(x):
    m, e = f"{x:.2e}".split("e")
    return f"${m}\\times10^{{{int(e)}}}$"

def estable(filas, factor=2.0):
    """True si el cociente r varía menos de `factor` veces entre el menor y el mayor."""
    r = [f["r"] for f in filas]
    return max(r) <= factor * min(r)


def rango_r(filas):
    r = [f["r"] for f in filas]
    return (f"estable (entre {sci(min(r))} y {sci(max(r))})" if estable(filas)
            else f"decreciente (de {sci(r[0])} a {sci(r[-1])})")


def pend(filas, x):
    a, b = filas[0], filas[-1]
    return math.log(b["t"] / a["t"]) / math.log(b[x] / a[x])


def rango(filas, clave="r", desde=0):
    v = [f[clave] for f in filas[desde:]]
    return min(v), max(v)


def man(x):
    return f"{x:.2e}".split("e")[0]


def tabla(caption, label, cols, encabezado, filas):
    s = [r"\begin{table}[H]", r"\centering", rf"\caption{{{caption}}}" + (rf"\label{{{label}}}" if label else ""),
         rf"\begin{{tabular}}{{{cols}}}", r"\toprule", r"\rowcolor{uccielo} " + " & ".join(encabezado) + r" \\",
         r"\midrule"]
    s += [" & ".join(str(c) for c in f) + r" \\" for f in filas]
    s += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(s)


def figura(imgs, caption, label, ancho=None):
    w = ancho or (0.49 if len(imgs) > 1 else 0.65)
    inc = r"\hfill".join(rf"\includegraphics[width={w}\linewidth]{{img/{i}}}" for i in imgs)
    return "\n".join([r"\begin{figure}[H]", r"\centering", inc, rf"\caption{{{caption}}}", rf"\label{{{label}}}",
                      r"\end{figure}", ""])


out = []
w = out.append

# ------------------------------------------------------------------ metodología
w(r"""% ARCHIVO GENERADO por Informe/code/generar_graficos_tex.py a partir de code/resultados.json y
% code/resultados_variantes.json. No editar las tablas a mano: regenerar con los tres scripts.
{\sloppy
\section{Validación experimental}\label{sec:experimentos}

\subsection{Metodología}

\paragraph{Implementación.} Los algoritmos se implementaron en Python siguiendo el pseudocódigo de las Secciones~\ref{sec:p1}--\ref{sec:variantes}.""" +
  f" Los experimentos se ejecutaron con Python {R.get('python', platform.python_version())}." + r"""

\paragraph{Instancias sintéticas (reproducibles).} Todas las instancias se generan con semillas fijas (semilla base $2026$):
\begin{itemize}
  \item \textbf{Parte 1.} Pesos $w_i\sim U[1,100]$ y utilidad $u_i(x)=w_i\ln(1+x)$, creciente y cóncava, evaluable en $O(1)$.
  \item \textbf{Parte 2 y Variante 1.} Utilidad de cobertura. Cada nodo $j$ tiene un conjunto $S_j$ de categorías elegidas al azar de un universo $U$, con $|S_j|$ aleatorio entre $s_{\min}$ y $s_{\max}$; en la Variante 1, costos enteros $c_j\sim U\{1,\dots,5\}$.
  \item \textbf{Variantes 2 y 3.} Instancias con la estructura de las instancias de prueba (utilidades en tabla, crecientes y cóncavas; grafo camino con aristas extra, sin pesos), y la propia instancia de prueba de la Variante 2 con fallas aleatorias.
\end{itemize}

\paragraph{Medición.} Cada punto es la \textbf{mediana} de 5 ejecuciones (3 o 1 en los algoritmos más lentos) medidas con un reloj de alta resolución, con el recolector de basura desactivado durante la medición. Se usan al menos 6 tamaños por experimento.

\paragraph{Contraste con la teoría.} Para cada tamaño se calcula el cociente
\[
r = \frac{T_{\text{medido}}}{g},
\]
donde $g$ es la función de la cota deducida. Si la deducción es correcta, $r$ se mantiene aproximadamente constante al crecer el tamaño (y si $g$ es solo una cota superior, $r$ puede bajar, pero no crecer). En las gráficas, los puntos son los tiempos medidos y la línea es $c\cdot g$, con $c$ igual a la media geométrica de los cocientes $r$ (ajuste por mínimos cuadrados en escala logarítmica). En escala log--log, un costo $n^a$ se ve como una recta de pendiente $a$.

\subsection{Crecimiento teórico}

La Figura~\ref{fig:teorico} compara el número de evaluaciones de $f$ que predicen las cotas de la Sección~\ref{sec:exacto} y la Sección~\ref{sec:voraz} con $k=N/2$.

\begin{figure}[H]
\centering
\begin{tikzpicture}
\begin{semilogyaxis}[
  width=0.8\linewidth, height=6cm,
  xlabel={$N$}, ylabel={evaluaciones de $f$},
  legend pos=north west, legend style={font=\small},
  grid=major, domain=2:30, samples=29]
  \addplot[thick,color=red!70!black] {2^x};
  \addlegendentry{$2^N$ (búsqueda exhaustiva, todos los subconjuntos)}
  \addplot[thick,dashed,color=institucional] {x*(x/2)};
  \addlegendentry{$N\cdot k$ con $k=N/2$ (voraz)}
\end{semilogyaxis}
\end{tikzpicture}
\caption{Crecimiento teórico (escala logarítmica): exponencial frente a polinomial.}
\label{fig:teorico}
\end{figure}
""")

# ------------------------------------------------------------------ Parte 1
op = R["reparto_opt"]
w(r"""%% ---------------------------------------------------------------------
\subsection{Parte 1: reparto voraz}

\paragraph{Optimalidad.} Antes de medir tiempos se comprobó el Teorema~\ref{teo:optimo} contra fuerza bruta: en """ +
  rf"\textbf{{{op['casos']} instancias}} pequeñas ($2\le N\le 4$, $1\le B\le 8$) que enumeran todos los repartos con $\sum_i x_i\le B$, el voraz obtuvo la utilidad óptima en \textbf{{{op['iguales']} de {op['casos']}}}." + r"""

\paragraph{Variando $B$ con $N$ fijo.} La teoría predice crecimiento lineal en $B$.
""")
fil = lambda rows: [[mil(f["N"]), mil(f["B"]), ms(f["t"]), sci(f["r"])] for f in rows]
w(tabla(r"Parte 1 con $N$ fijo. Teoría: $g(N,B)=N+B\log_2 N$.", None, "rrrr",
        ["$N$", "$B$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"], fil(R["reparto_B"])))
w(r"\paragraph{Variando $N$ con $B=10N$.} La teoría predice $\Theta(N + B\log N)=\Theta(N\log N)$." + "\n")
w(tabla(r"Parte 1 con $B=10N$. Teoría: $g(N,B)=N+B\log_2 N$.", None, "rrrr",
        ["$N$", "$B$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"], fil(R["reparto_N"])))
w(figura(["reparto_B.png", "reparto_N.png"],
         r"Parte 1: tiempo medido (puntos) frente a $c\cdot(N+B\log_2 N)$ (línea), en escala log--log.", "fig:reparto"))
rb, rn = R["reparto_B"], R["reparto_N"]
lo, hi = rango(rb)
lo4, hi4 = rango(rn[:5])
fac = rn[-1]["t"] / rn[0]["t"]
fac_g = rn[-1]["g"] / rn[0]["g"]
w(rf"\paragraph{{Análisis.}} Con $N$ fijo, el cociente $r$ se mantiene entre ${man(lo)}$ y ${man(hi)}\times10^{{{int(f'{hi:.2e}'.split('e')[1])}}}$ y la pendiente log--log es {pend(rb, 'B'):.2f}: el tiempo es \textbf{{lineal en $B$}}, como predice el término $B\log N$. "
  rf"Con $B=10N$, el cociente es estable hasta $N={mil(rn[4]['N'])}$ (entre {sci(lo4)} y {sci(hi4)}) y luego sube hasta {sci(rn[-1]['r'])} en $N={mil(rn[-1]['N'])}$. "
  r"La causa no es el algoritmo sino la memoria: el análisis supone el modelo RAM, en el que todo acceso cuesta lo mismo, pero cuando el montículo deja de caber en la memoria caché del procesador, cada \textsc{Extraer-Máximo} e \textsc{Insertar} se vuelve más lento. "
  rf"El crecimiento observado sigue siendo cercano a $N\log N$ (un factor ${fac:.0f}$ al multiplicar $N$ por ${rn[-1]['N'] // rn[0]['N']}$, frente a ${fac_g:.0f}$ predicho) y está muy lejos de un crecimiento cuadrático, que daría un factor ${(rn[-1]['N'] // rn[0]['N']) ** 2}$." + "\n")

# ------------------------------------------------------------------ voraz
w(r"""%% ---------------------------------------------------------------------
\subsection{Parte 2: selección voraz}

Universo $|U|=1000$ y $|S_j|\in[10,30]$, de modo que $\tau=O(s)$ con $s\le 30$ constante. La columna ``evaluaciones'' cuenta las ganancias $\Delta_j(A)$ calculadas, y coincide exactamente con la fórmula $kN-k(k-1)/2$ de la Sección~\ref{sec:voraz}.
""")
fv = lambda rows: [[mil(f["N"]), f["k"], mil(f["ev"]), ms(f["t"]), sci(f["r"])] for f in rows]
for rows, cap in ((R["voraz_N"], r"Selección voraz con $k=20$ fijo. Teoría: $g=kN-k(k-1)/2$."),
                  (R["voraz_k"], r"Selección voraz con $N=2000$ fijo. Teoría: $g=kN-k(k-1)/2$.")):
    assert all(f["ev"] == f["g"] for f in rows)
    w(tabla(cap, None, "rrrrr", ["$N$", "$k$", "evaluaciones", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"], fv(rows)))
w(figura(["voraz_N.png", "voraz_k.png"], r"Selección voraz: tiempo medido frente a $c\cdot(kN-k(k-1)/2)$, en escala log--log.",
         "fig:voraz"))
vk = R["voraz_k"]
lo, hi = rango(R["voraz_N"])
w(rf"\paragraph{{Análisis.}} Con $k$ fijo, $r$ es prácticamente constante (entre ${man(lo)}$ y ${man(hi)}\times10^{{-6}}$\,s por evaluación) y la pendiente log--log es {pend(R['voraz_N'], 'N'):.2f}: el tiempo es \textbf{{lineal en $N$}}. "
  rf"Con $N$ fijo, la pendiente es {pend(vk, 'k'):.2f}, algo menor que 1, y $r$ baja de {sci(vk[0]['r'])} a {sci(vk[-1]['r'])}. "
  r"La razón es que $\tau=O(s)$ es una cota superior: cuando $k$ es grande casi todas las categorías ya están cubiertas, y calcular $S_j\setminus C(A)$ produce conjuntos pequeños, que son más baratos de construir. El número de evaluaciones sí sigue exactamente $\Theta(Nk)$." + "\n")

# ------------------------------------------------------------------ exacto
w(r"""%% ---------------------------------------------------------------------
\subsection{Parte 2: selección exacta por programación dinámica}

El Teorema~\ref{teo:efpd} predice que el tiempo es proporcional al número de subproblemas, $T=\Theta(P)$ para $|U|$ y $s$ acotados, con $P$ entre $(N-k+1)k$ y $\min\{Nk2^{|U|},\,I(N,k)\}$. Se midieron dos familias con $k=N/2$: una donde casi todas las coberturas parciales son distintas ($|U|=60\ge N$, $|S_j|\in[3,8]$), cercana al peor caso $P=I(N,k)$, y otra con pocas categorías ($|U|=10$, $|S_j|\in[2,5]$), donde muchas coberturas se repiten.
""")
ex, exu = R["exacto"], R["exacto_U"]
w(tabla(r"Programación dinámica, peor caso práctico ($|U|=60$). Teoría: $P\le I(N,k)$; $g=I(N,k)$.", None, "rrrrrrr",
        ["$N$", "$k$", r"$\binom{N}{k}$", "$I(N,k)$", "$P$ medido", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"],
        [[f["N"], f["k"], mil(f["comb"]), mil(f["arbol"]), mil(f["P"]), ms(f["t"]), sci(f["r"])] for f in ex]))
w(tabla(r"Programación dinámica con pocas categorías ($|U|=10$). Teoría: $P\le N\,k\,2^{|U|}$; $g=P$.", None, "rrrrrrr",
        ["$N$", "$k$", r"$\binom{N}{k}$", r"$N\,k\,2^{|U|}$", "$P$ medido", r"$T_{\text{medido}}$ (ms)", "$r=T/P$"],
        [[f["N"], f["k"], cien(f["comb"]), mil(f["cota"]), mil(f["P"]), ms(f["t"]), sci(f["r"])] for f in exu]))
w(figura(["exacto.png", "exacto_U.png"],
         r"Programación dinámica: tiempo medido frente a $c\cdot g$. Izquierda: peor caso práctico (escala semilogarítmica). Derecha: $|U|=10$ (escala log--log).",
         "fig:exacto"))
grandes = [f["r"] for f in ex + exu if f["P"] >= 2000]
fr = [f["P"] / f["arbol"] for f in ex]
u40 = exu[-1]
w(rf"\paragraph{{Análisis.}} En las dos familias el cociente tiempo/subproblema queda en el mismo orden de magnitud: con $P\ge2\,000$ se mantiene entre ${man(min(grandes))}$ y ${man(max(grandes))}\times10^{{-7}}$\,s, y los valores mayores aparecen solo en las instancias más pequeñas (menos de un milisegundo), donde pesan los costos fijos y el ruido de medición. Esto confirma $T=\Theta(P)$. "
  rf"Con $|U|=60$, $P$ está entre el {100 * min(fr):.0f}\,\% y el {100 * max(fr):.0f}\,\% de $I(N,k)$: casi no hay subproblemas repetidos y el crecimiento es exponencial, cerca de $\times4$ cada vez que $N$ sube 2, como en la búsqueda exhaustiva. "
  rf"Con $|U|=10$ el comportamiento cambia: $P$ queda muy por debajo de $N\,k\,2^{{10}}$ y en $N={u40['N']}$ la programación dinámica encuentra el óptimo con {mil(u40['P'])} subproblemas en {ms(u40['t'])}\,ms, mientras que la búsqueda exhaustiva necesitaría $\binom{{{u40['N']}}}{{{u40['k']}}}\approx{cien(u40['comb'])[1:-1]}$ evaluaciones. "
  r"Es la predicción del Lema~\ref{lem:subproblemas}: el costo exponencial se traslada de $N$ a $|U|$, pero no desaparece." + "\n")

# ------------------------------------------------------------------ razón
w(r"""%% ---------------------------------------------------------------------
\subsection{Parte 2: verificación de la cota \texorpdfstring{$(1-1/e)$}{(1-1/e)}}

Como pide el enunciado, la cota del Teorema~\ref{teo:nwf} se verificó en instancias pequeñas calculando el óptimo por \textbf{fuerza bruta}, es decir, evaluando $f$ en los $\binom{N}{k}$ subconjuntos. En cada instancia se comprobó además que la programación dinámica (Algoritmo~\ref{alg:exacto}) entrega el mismo valor y el mismo grupo. Para cada configuración $(N,k)$ se generaron 100 instancias con $|U|=25$ y $|S_j|\in[2,7]$, y se calculó la razón $f(A_g)/f(A^*)$.
""")
rz = R["razon"]
w(tabla("Razón entre la utilidad del voraz y la óptima (100 instancias por fila; óptimo por fuerza bruta).", None, "rrrrrrr",
        ["$N$", "$k$", r"$\binom{N}{k}$", "razón mínima", "razón media", "veces óptimo", "PD coincide"],
        [[f["N"], f["k"], mil(f["comb"]), f"{f['minimo']:.3f}", f"{f['media']:.3f}", f["optimos"],
          f"{f['pd_igual']}/{f['n']}"] for f in rz]))
rp = R["razon_prueba"]
w(rf"\paragraph{{Instancia de prueba.}} Con $N={rp['N']}$ y $k={rp['k']}$, la fuerza bruta evalúa los {mil(rp['comb'])} subconjuntos y obtiene $f(A^*)={rp['optimo']}$; el voraz obtiene $f(A_g)={rp['voraz']}$, una razón de ${rp['voraz'] / rp['optimo']:.3f}\ge 1-1/e$"
  + (", y la programación dinámica entrega el mismo grupo óptimo." if rp["pd_igual"] else ".") + "\n")
w(figura(["razon.png"], r"Razón media y mínima frente a la cota $1-1/e$.", "fig:razon"))
tot = sum(f["n"] for f in rz)
fallos = [100 - 100 * f["optimos"] / f["n"] for f in rz]
w(rf"\paragraph{{Análisis.}} En las {tot} instancias la razón fue siempre mayor que $1-1/e\approx0.632$; la peor fue ${min(f['minimo'] for f in rz):.3f}$. La cota se cumple con amplio margen: es una garantía para el peor caso posible, y las instancias aleatorias están lejos de ese peor caso. "
  rf"El voraz no siempre es óptimo: falló entre el {min(fallos):.0f}\,\% y el {max(fallos):.0f}\,\% de las veces, lo cual es consistente con la NP-dureza. "
  r"Un ejemplo pequeño donde falla es $S_1=\{1,2,3,4\}$, $S_2=\{1,2,5\}$, $S_3=\{3,4,6\}$ con $k=2$: el voraz elige $S_1$ primero y obtiene $5$, mientras que el óptimo $\{S_2,S_3\}$ cubre $6$ (razón $5/6$)." + "\n")

# ------------------------------------------------------------------ Variante 1
v1 = V["v1_razon"]
w(r"""%% ---------------------------------------------------------------------
\subsection{Variante 1: costos de participación}\label{sec:exp_v1}

\paragraph{Calidad.} Para cada $N$ se generaron 100 instancias con $|U|=25$, $|S_j|\in[2,7]$, $c_j\in\{1,\dots,5\}$ y $L=\mathrm{round}(N\bar c/3)$, y se compararon los dos algoritmos de \textcite{khuller1999} con el óptimo exacto (programación dinámica $\OPT(i,b,C)$).
""")
w(tabla("Variante 1: razón frente al óptimo (100 instancias por fila).", None, "rrrrrrr",
        ["$N$", "instancias", r"\shortstack{mín.\\modificado}", r"\shortstack{media\\modificado}", r"\shortstack{óptimo\\modificado}",
         r"\shortstack{mín.\\enumeración}", r"\shortstack{óptimo\\enumeración}"],
        [[f["N"], f["n"], f"{f['min_mod']:.3f}", f"{f['media_mod']:.3f}", f["opt_mod"], f"{f['min_enum']:.3f}", f["opt_enum"]] for f in v1]))
w(figura(["v1_razon.png"], r"Variante 1: peor razón observada frente a las garantías $\frac12(1-\frac1e)$ y $1-1/e$.", "fig:v1razon"))
tm, te = V["v1_tiempo_mod"], V["v1_tiempo_enum"]
w(r"\paragraph{Tiempo.} El voraz modificado (Algoritmo~\ref{alg:vorazmod}) se midió con $|U|=20N$ (la cobertura no se satura y el ciclo recorre todos los candidatos, que es el peor caso del Teorema~\ref{teo:efmod}) y $L=10$. La enumeración parcial se midió con $|U|=25$ y se toma $g=\binom N3N^2$, la cota del Teorema~\ref{teo:enum}." + "\n")
w(tabla(r"Variante 1, voraz modificado. Teoría: $g=N^2$.", None, "rrr",
        ["$N$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"],
        [[mil(f["N"]), ms(f["t"]), sci(f["r"])] for f in tm]))
w(tabla(r"Variante 1, enumeración parcial. Teoría: $g=\binom N3 N^2$.", None, "rrrr",
        ["$N$", "$g$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"], [[f["N"], mil(f["g"]), ms(f["t"]), sci(f["r"])] for f in te]))
w(figura(["v1_tiempo_mod.png", "v1_tiempo_enum.png"], r"Variante 1: tiempo medido frente a $c\cdot g$ (log--log).", "fig:v1tiempo"))
nmod = sum(f["n"] for f in v1)
w(rf"\paragraph{{Análisis.}} En las {nmod} instancias el voraz modificado nunca bajó de ${min(f['min_mod'] for f in v1):.3f}$ y la enumeración parcial de ${min(f['min_enum'] for f in v1):.3f}$, muy por encima de las garantías $0.316$ y $0.632$. "
  rf"La enumeración fue óptima en {sum(f['opt_enum'] for f in v1)} de {nmod} instancias y el voraz modificado en {sum(f['opt_mod'] for f in v1)}: la enumeración paga su costo con mejor calidad. "
  rf"En tiempo, el voraz modificado directo tiene pendiente log--log {pend(tm, 'N'):.2f} y cociente $r$ {rango_r(tm)}, como predice $O(N^2)$. "
  + (rf"La enumeración parcial tiene pendiente {pend(te, 'N'):.2f} y cociente $r$ {rango_r(te)}: en estas instancias crece como $\binom N3N^2=\Theta(N^5)$, la cota del Teorema~\ref{{teo:enum}}." if estable(te) else
     rf"La enumeración parcial tiene pendiente {pend(te, 'N'):.2f} y $r$ decreciente: $O(N^5)$ es una cota superior, porque cada voraz desde una semilla termina cuando ya no cabe nadie en $L$ (no recorre los $N$ candidatos) y muchas semillas de 3 nodos no caben en $L$.") + "\n")

# ------------------------------------------------------------------ Variante 2
v2 = V["v2_politicas"]
w(r"""%% ---------------------------------------------------------------------
\subsection{Variante 2: \texorpdfstring{$T$}{T} rondas con fallas}\label{sec:exp_v2}

\paragraph{Comparación de políticas con fallas aleatorias.} Con fallas conocidas (la instancia de prueba) el resultado es uno solo y está en la Tabla~\ref{tab:v2caso}. Para ver cómo cambia la comparación con la probabilidad de falla, se reemplazaron las fallas por fallas aleatorias con probabilidad $q$ y se hicieron 200 simulaciones con números aleatorios comunes (semillas $2026,\dots,2225$): con los datos de la instancia de prueba y en una instancia sintética con la misma estructura y más rondas ($N=40$, $k=8$, $T=8$).
""")
etq = lambda f: "prueba" if "variante_2" in f["config"] else "sintética"
w(tabla("Variante 2: utilidad total media (desviación estándar) y comparación pareada en 200 simulaciones.", None, "lrrrrr",
        ["instancia", "$q$", "uniforme", "concentrada", r"\shortstack{gana\\uniforme}", r"\shortstack{gana\\concentrada}"],
        [[etq(f) if i % 5 == 0 else "", f"{f['q']:.1f}",
          f"{f['uni']:.1f} ({f['uni_d']:.1f})", f"{f['con']:.1f} ({f['con_d']:.1f})", f["uni_mejor"], f["con_mejor"]]
         for i, f in enumerate(v2)]))
w(figura(["v2_politicas.png"], r"Variante 2: utilidad total media ($\pm$ una desviación estándar) según la probabilidad de falla.",
         "fig:v2", ancho=0.95))
t2 = V["v2_tiempo"]
w(tabla(r"Variante 2: una simulación con $N=40$, $k=8$, $B=8T$ y 8 fallas por ronda. Teoría: lineal en $T$, $g=T$.", None, "rrr",
        ["$T$", r"$T_{\text{medido}}$ (ms)", "$r=T_{\\text{medido}}/T$"], [[f["T"], ms(f["t"]), sci(f["r"])] for f in t2]))
w(figura(["v2_tiempo.png"], r"Variante 2: tiempo de una simulación frente a $c\cdot T$ (log--log).", "fig:v2tiempo"))
seg = [f for f in v2 if "variante_2" in f["config"]]
sin = [f for f in v2 if "variante_2" not in f["config"]]
w(r"\paragraph{Análisis.} "
  rf"Con las cuotas de la guía, la uniforme gana en promedio para todo $q$ en las dos instancias (con los datos de la instancia de prueba y $q=0$, ${seg[0]['uni']:.0f}$ frente a ${seg[0]['con']:.0f}$; en la sintética, ${sin[0]['uni']:.0f}$ frente a ${sin[0]['con']:.0f}$), pero no en todas las realizaciones: con $q={seg[-1]['q']:.1f}$ la concentrada gana {seg[-1]['con_mejor']} de las 200 comparaciones pareadas en la instancia de prueba (frente a {seg[0]['con_mejor']} con $q=0$). "
  r"Son las dos fuerzas que se ven en la Tabla~\ref{tab:v2caso}: guardar presupuesto permite usarlo en un nodo valioso que aparece más tarde y, como $u_i$ es cóncava, repartir el gasto entre rondas rinde más que concentrarlo; pero lo que se guarda para nodos que después fallan puede quedar sin usar, y gastarlo pronto es un seguro contra eso, que pesa más cuanto mayor es $q$. "
  rf"La concentrada además deja sin asignar las unidades que pierde el piso de sus cuotas (gastó en promedio el {100 * seg[0]['gast_con']:.0f}\,\% de $B$ en la instancia de prueba, frente al {100 * seg[0]['gast_uni']:.0f}\,\% de la uniforme). "
  r"Por eso la comparación \textbf{depende de la instancia}: de las fallas y de la relación entre $B$, $P_i$, $k$ y $T$. "
  + (rf"En tiempo, la simulación es lineal en $T$, como predice $O(T(Nk\tau+N+B\log N))$: la pendiente log--log es {pend(t2, 'T'):.2f} y el cociente $r$ es {rango_r(t2)}; los valores algo mayores con $T$ pequeño son los costos fijos de cada simulación, que no dependen de $T$." if estable(t2) else
     rf"En tiempo, la simulación es lineal en $T$, como predice $O(T(Nk\tau+N+B\log N))$: la pendiente log--log es {pend(t2, 'T'):.2f} y $r$ baja de {sci(t2[0]['r'])} en $T={t2[0]['T']}$ a un valor que, desde $T={t2[2]['T']}$, se mantiene entre {sci(min(f['r'] for f in t2[2:]))} y {sci(max(f['r'] for f in t2[2:]))}; en las corridas más cortas pesan los costos fijos (crear las estructuras de la simulación), que no dependen de $T$.") + "\n")

# ------------------------------------------------------------------ Variante 3
v3 = V["v3_competencia"]
w(r"""%% ---------------------------------------------------------------------
\subsection{Variante 3: nodos relacionados}\label{sec:exp_v3}

\paragraph{Calidad en el caso de competencia.} Para cada configuración se generaron 100 instancias con la estructura de la instancia de prueba: utilidades en tabla, crecientes y cóncavas, con tope 3; grafo camino más $n/2$ aristas al azar, sin pesos ($p=1$). Se compararon las tres estrategias con el óptimo exacto (ramificación y poda). En las mismas instancias se verificó el Teorema~\ref{teo:aditivo}: en el caso aditivo ($\gamma=1$) el voraz sobre $v_j$ coincidió con el óptimo de la programación dinámica en todas.
""")
w(tabla("Variante 3 (competencia): razón frente al óptimo (100 instancias por fila).", None, "rrrrrrrr",
        ["$n$", "$B$", r"$\gamma$", r"\shortstack{mín.\\ignora}", r"\shortstack{media\\ignora}", r"\shortstack{mín.\\consciente}",
         r"\shortstack{óptimo\\consciente}", r"\shortstack{óptimo\\heurística}"],
        [[f["k"], f["B"], f"{f['gamma']:g}", f"{f['min_ign']:.3f}", f"{f['media_ign']:.3f}", f"{f['min_cv']:.3f}", f["opt_cv"], f["opt_he"]]
         for f in v3]))
w(figura(["v3_razon.png"], r"Variante 3 (competencia): peor razón observada de cada estrategia.", "fig:v3razon"))
t3 = V["v3_tiempo"]
w(tabla(rf"Variante 3, voraz consciente con $n={t3[0]['k']}$ y $|E|={t3[0]['aristas']}$. Teoría: $g=B(n+|E|)$.", None, "rrr",
        ["$B$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"], [[mil(f["B"]), ms(f["t"]), sci(f["r"])] for f in t3]))
w(figura(["v3_tiempo.png"], r"Variante 3: tiempo del voraz consciente frente a $c\cdot B(n+|E|)$ (log--log).", "fig:v3tiempo"))
ta = V["v3_tiempo_aditivo"]
w(tabla(r"Variante 3, reparto aditivo con $B=4n$ (grafo camino más $n/2$ aristas). Teoría: $g=n+|E|+B\log_2 n$.", None, "rrrrr",
        ["$n$", "$|E|$", "$B$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"],
        [[mil(f["n"]), mil(f["aristas"]), mil(f["B"]), ms(f["t"]), sci(f["r"])] for f in ta]))
th = V["v3_tiempo_heuristica"]
w(tabla(r"Variante 3, heurística de competencia (12 arranques) con $B=4$. Teoría por iteración: $g=n^2B\,d_{\max}$.", None, "rrrrr",
        ["$n$", r"$d_{\max}$", "$g$", r"$T_{\text{medido}}$ (ms)", "$r=T/g$"],
        [[f["n"], f["d_max"], mil(f["g"]), ms(f["t"]), sci(f["r"])] for f in th]))
w(figura(["v3_tiempo_aditivo.png", "v3_tiempo_heuristica.png"],
         r"Variante 3: reparto aditivo frente a $c\,(n+|E|+B\log_2 n)$ y heurística frente a $c\,n^2B\,d_{\max}$ (log--log).",
         "fig:v3tiempo2"))
nv3 = sum(f["n"] for f in v3)
alto = [f for f in v3 if f["gamma"] >= 1]
bajo = [f for f in v3 if f["gamma"] < 1]
w(rf"\paragraph{{Análisis.}} El caso aditivo fue óptimo en {sum(f['aditivo_opt'] for f in v3)} de {nv3} instancias, como garantiza el teorema. "
  rf"En el caso de competencia, ignorar la interacción cuesta cuando es moderada ($\gamma=0.5$: peor razón ${min(f['min_ign'] for f in bajo):.3f}$) y mucho más cuando es fuerte ($\gamma=1$: peor razón ${min(f['min_ign'] for f in alto):.3f}$). "
  rf"El voraz consciente (por ganancia total) mejora mucho (peor razón ${min(f['min_cv'] for f in v3):.3f}$), pero solo fue óptimo en {sum(f['opt_cv'] for f in v3)} de {nv3} instancias, lo que confirma el Teorema~\ref{{teo:contraejemplo}}: no es un algoritmo exacto. "
  rf"La heurística (búsqueda local con movimientos de bloque desde varios arranques) fue óptima en {sum(f['opt_he'] for f in v3)} de {nv3} instancias, con peor razón ${min(f['min_he'] for f in v3):.4f}$. Con un solo arranque (el voraz consciente), la misma búsqueda local quedaba en óptimos locales en entre el 4 y el 20\,\% de las instancias con $n\le8$; los arranques adicionales son los que la corrigen. Como no tiene garantía demostrada, estos números describen su comportamiento en estas instancias, no una cota. "
  rf"En tiempo, el voraz consciente es lineal en $B$ (pendiente {pend(t3, 'B'):.2f}, $r$ estable), como predice $O(B(n+|E|))$; "
  rf"el reparto aditivo sigue a $n+|E|+B\log n$ (pendiente {pend(ta, 'n'):.2f} frente a $n$, con $r$ entre {sci(min(f['r'] for f in ta))} y {sci(max(f['r'] for f in ta))}), y la heurística tiene $r$ decreciente "
  rf"(pendiente {pend(th, 'n'):.2f} frente a $n$): $O(n^2B\,d_{{\max}})$ por iteración es una cota superior, porque casi todos los pares $(a,b)$ se descartan sin evaluar ningún movimiento (el nodo $a$ no tiene unidades que dar), y con $n$ pequeño pesan los costos fijos de los 12 arranques." + "\n}\n")

with open(os.path.join(os.path.dirname(AQUI), "tex", "graficos.tex"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(out))
print("tex/graficos.tex escrito")
