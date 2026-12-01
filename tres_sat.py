"""Problema B: 3-SAT (decisión).

Instancia: n variables 1..n y una lista F de cláusulas; cada cláusula es una tupla de
exactamente tres literales de variables distintas (+i = x_i, -i = ¬x_i).
Pregunta: ¿existe una asignación que satisfaga todas las cláusulas?
Una asignación es una lista a de largo n + 1 (a[0] no se usa) con a[i] ∈ {True, False}.
"""
import itertools


def generar_3sat(n, m, rng):
    """m cláusulas al azar sobre n ≥ 3 variables, con un random.Random(semilla)."""
    return [tuple(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


def verificador_B(F, n, a):
    """Comprueba el certificado a, sin solver. Costo O(n + |F|)."""
    if len(a) != n + 1:
        return False
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in F)


def fuerza_bruta_B(F, n):
    """Oráculo para instancias pequeñas: prueba las 2^n asignaciones."""
    for bits in itertools.product((False, True), repeat=n):
        a = [False, *bits]
        if verificador_B(F, n, a):
            return a
    return None
