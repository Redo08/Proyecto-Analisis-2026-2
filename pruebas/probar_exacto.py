"""
Prueba de la programación dinámica (Algoritmo 2 del informe) contra la búsqueda exhaustiva.

Uso (desde la raíz del repositorio):   python pruebas/probar_exacto.py

Para cada instancia aleatoria (semillas fijas) comprueba que:
  1. src/solucion.py (seleccion_exacta_pd) y Informe/code/algoritmos.py (seleccion_exacta)
     dan el mismo valor y el mismo grupo que la búsqueda exhaustiva (que recorre los C(N, k) subconjuntos
     en orden y se queda con el primero de valor máximo).
  2. f(A*) recalculada desde cero es igual al valor devuelto.
  3. El número de subproblemas de la PD no supera los nodos internos I(N, k) del árbol de la búsqueda exhaustiva
     (la PD nunca hace más trabajo que el árbol que reemplaza).
  4. Con conjuntos disjuntos (peor caso) los subproblemas igualan esos nodos internos, y con
     conjuntos idénticos (mejor caso) son exactamente (N - k + 1) * k.
Termina con código 0 si todo se cumple y 1 si algo falla.
"""
import math
import os
import random
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "Informe", "code"))

from solucion import seleccion_exacta_pd, f_cobertura          # noqa: E402
from algoritmos import seleccion_exacta, seleccion_exhaustiva  # noqa: E402


def nodos_internos_arbol(N, k):
    """I(N, k) del informe: nodos internos del árbol podado de la búsqueda exhaustiva,
    sum_{j=1..k} C(N-j+1, k-j+1) (estados con j >= 1 lugares libres)."""
    return sum(math.comb(N - j + 1, k - j + 1) for j in range(1, k + 1))


def main():
    fallas, casos = 0, 0
    for semilla in range(300):
        rng = random.Random(semilla)
        N = rng.randint(2, 12)
        k = rng.randint(1, N - 1)
        U = rng.randint(1, 15)
        S = [set(rng.sample(range(U), rng.randint(1, U))) for _ in range(N)]
        v_bf, A_bf = seleccion_exhaustiva(S, k)
        v_pd, A_pd, P = seleccion_exacta_pd(S, k)
        v_in, A_in, P_in = seleccion_exacta(S, k)
        ok = ((v_pd, A_pd) == (v_bf, A_bf) == (v_in, A_in) and f_cobertura(S, A_pd) == v_pd
              and P == P_in <= nodos_internos_arbol(N, k))
        casos += 1
        if not ok:
            fallas += 1
            print(f"FALLA semilla={semilla}: exhaustiva {v_bf, A_bf}, PD {v_pd, A_pd}, informe {v_in, A_in}")
    for N in range(3, 13):                           # casos extremos de la cota de subproblemas
        k = N // 2
        disjuntos = [{j} for j in range(N)]
        iguales = [{0, 1, 2} for _ in range(N)]
        P_peor = seleccion_exacta_pd(disjuntos, k)[2]
        P_mejor = seleccion_exacta_pd(iguales, k)[2]
        casos += 2
        if P_peor != nodos_internos_arbol(N, k):
            fallas += 1
            print(f"FALLA peor caso N={N}: {P_peor} != {nodos_internos_arbol(N, k)}")
        if P_mejor != (N - k + 1) * k:
            fallas += 1
            print(f"FALLA mejor caso N={N}: {P_mejor} != {(N - k + 1) * k}")
    print(f"{casos - fallas} de {casos} comprobaciones correctas")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
