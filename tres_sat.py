"""Problema B: 3-SAT (decisión).

Instancia: n variables 1..n y una lista F de cláusulas; cada cláusula es una tupla de
exactamente tres literales de variables distintas (+i = x_i, -i = ¬x_i).
Pregunta: ¿existe una asignación que satisfaga todas las cláusulas?
Una asignación es una lista a de largo n + 1 (a[0] no se usa) con a[i] ∈ {True, False}.
"""
import itertools
import re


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


def fuerza_bruta_B(F, n):
    """Oráculo para instancias pequeñas: prueba las 2^n asignaciones."""
    for bits in itertools.product((False, True), repeat=n):
        a = [False, *bits]
        if verificador_B(F, n, a):
            return a
    return None
