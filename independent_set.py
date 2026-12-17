"""Problema A: Independent Set (decisión).

Instancia: n vértices 0..n-1, lista de aristas (u, v) y un entero k.
Pregunta: ¿existe S ⊆ V con |S| ≥ k y sin aristas entre vértices de S?
"""
import itertools

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def verificador_A(n, aristas, k, S):
    """Comprueba un certificado S en aritmética entera, sin solver. Costo O(|S| + |E|)."""
    S = set(S)
    if len(S) < k or not all(0 <= v < n for v in S):
        return False
    return not any(u in S and v in S for u, v in aristas)


def programa_A(n, aristas, k, excluir=()):
    """Formulación (1.2): x_v ∈ {0,1} por vértice; x_u + x_v ≤ 1 por arista; Σ x_v ≥ k.

    Factibilidad, sin objetivo. n variables y |E| + 1 restricciones.
    Devuelve la matriz M y las cotas lo ≤ M x ≤ hi.
    `excluir` agrega, por cada S ya encontrado, el corte Σ_{v∈S} x_v ≤ |S| − 1, que prohíbe S
    (y todo superconjunto suyo). Sirve para pedirle al solver OTRAS soluciones de la misma instancia.
    """
    M = np.zeros((len(aristas) + 1 + len(excluir), n))
    for r, (u, v) in enumerate(aristas):
        M[r, u] = M[r, v] = 1
    M[len(aristas), :] = 1
    for r, S in enumerate(excluir, start=len(aristas) + 1):
        M[r, list(S)] = 1
    lo = [-np.inf] * len(aristas) + [k] + [-np.inf] * len(excluir)
    hi = [1] * len(aristas) + [np.inf] + [len(S) - 1 for S in excluir]
    return M, lo, hi


def _correr(n, aristas, k, entero, limite, excluir=(), registro=False):
    M, lo, hi = programa_A(n, aristas, k, excluir)
    return milp(
        c=np.zeros(n),
        integrality=np.ones(n) if entero else np.zeros(n),
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(M, lo, hi),
        options={"disp": registro, **({"time_limit": limite} if limite else {})},
    )


def resolver_A(n, aristas, k, limite=None, excluir=(), registro=False):
    """Devuelve (estado, S, res) con estado en {"si", "no", "indeterminado"}.

    El solver no se cree: estado 0 se redondea y se verifica; solo el estado 2 es «no»;
    cualquier otro (límite de tiempo, «Solve error») es «indeterminado».
    registro=True imprime el registro de HiGHS (lo usa experimento.py para leer los nodos).
    """
    if k <= 0 and not excluir:
        return "si", [], None  # S = ∅ basta; no hace falta solver
    res = _correr(n, aristas, k, entero=True, limite=limite, excluir=excluir, registro=registro)
    if res.status == 0:
        x = np.round(res.x).astype(int)
        S = [v for v in range(n) if x[v] == 1]
        if not verificador_A(n, aristas, k, S):
            raise RuntimeError(f"el solver devolvió algo que no pasa el verificador: {res.x}")
        return "si", S, res
    if res.status == 2:
        return "no", None, res
    return "indeterminado", None, res


def relajacion_A(n, aristas, k):
    """La relajación lineal (x_v ∈ [0,1]) del mismo programa. Devuelve (status, x)."""
    res = _correr(n, aristas, k, entero=False, limite=None)
    return res.status, res.x


def fuerza_bruta_A(n, aristas, k):
    """Oráculo para instancias pequeñas: prueba todos los subconjuntos de tamaño k.

    Basta tamaño exactamente k: todo subconjunto de un independiente es independiente.
    """
    if k <= 0:
        return []
    for S in itertools.combinations(range(n), k):
        if verificador_A(n, aristas, k, S):
            return list(S)
    return None
