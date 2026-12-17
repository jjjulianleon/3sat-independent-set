"""Problema B: 3-SAT (decisión).

Instancia: n variables 1..n y una lista F de cláusulas; cada cláusula es una tupla de
exactamente tres literales de variables distintas (+i = x_i, -i = ¬x_i).
Pregunta: ¿existe una asignación que satisfaga todas las cláusulas?
Una asignación es una lista a de largo n + 1 (a[0] no se usa) con a[i] ∈ {True, False}.
"""
import itertools
import re

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def generar_3sat(n, m, rng):
    """m cláusulas al azar sobre n ≥ 3 variables, con un random.Random(semilla)."""
    return [tuple(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


def leer_formula(texto):
    """Lee una fórmula escrita a mano. Devuelve (F, n).

    Acepta una cláusula por línea («1 -2 3» o «x1 ¬x2 x3») o entre paréntesis
    («(x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3)»). La negación puede ser ¬, ~, ! o -.
    Exige exactamente tres literales de variables distintas por cláusula.
    """
    grupos = re.findall(r"\(([^()]*)\)", texto) if "(" in texto else texto.splitlines()
    F = []
    for g in grupos:
        lits = [(-1 if neg else 1) * int(v) for neg, v in re.findall(r"([¬~!-]?)\s*x?(\d+)", g)]
        if not lits:
            continue
        if len(lits) != 3 or len({abs(l) for l in lits}) != 3 or 0 in lits:
            raise ValueError(f"la cláusula «{g.strip()}» no tiene exactamente tres literales de variables distintas")
        F.append(tuple(lits))
    if not F:
        raise ValueError("no se encontró ninguna cláusula")
    return F, max(abs(l) for c in F for l in c)


def verificador_B(F, n, a):
    """Comprueba el certificado a, sin solver. Costo O(n + |F|)."""
    if len(a) != n + 1:
        return False
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in F)


def programa_B_directo(F, n):
    """(3.1) 3-SAT directo, sin pasar por A: y_i ∈ {0,1} por variable (y_i = 1 ⇔ x_i verdadera) y, por cláusula,
    Σ_{x_i en la cláusula} y_i + Σ_{¬x_i en la cláusula} (1 − y_i) ≥ 1.

    Pasando las constantes a la derecha: Σ ±y_i ≥ 1 − (#negados). n variables y |F| restricciones.
    """
    M = np.zeros((len(F), n))
    lo = np.ones(len(F))
    for j, c in enumerate(F):
        for l in c:
            M[j, abs(l) - 1] += 1 if l > 0 else -1
            lo[j] -= l < 0
    return M, lo


def resolver_B_directo(F, n, limite=None, registro=False):
    """Devuelve (estado, asignación o None, res), con la misma lectura de estados que resolver_A."""
    M, lo = programa_B_directo(F, n)
    res = milp(c=np.zeros(n), integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(M, lo, np.inf),
               options={"disp": registro, **({"time_limit": limite} if limite else {})})
    if res.status == 0:
        a = [False, *(bool(v) for v in np.round(res.x).astype(int))]
        if not verificador_B(F, n, a):
            raise RuntimeError(f"el solver devolvió algo que no pasa el verificador: {res.x}")
        return "si", a, res
    if res.status == 2:
        return "no", None, res
    return "indeterminado", None, res


def fuerza_bruta_B(F, n):
    """Oráculo para instancias pequeñas: prueba las 2^n asignaciones."""
    for bits in itertools.product((False, True), repeat=n):
        a = [False, *bits]
        if verificador_B(F, n, a):
            return a
    return None
