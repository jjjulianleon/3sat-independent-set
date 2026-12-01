"""Baterías (1.4) y (2.5). Uso: python pruebas.py

Son evidencia, no demostración: las pruebas de corrección van escritas en el informe.
"""
import itertools
import random

from independent_set import fuerza_bruta_A, resolver_A, verificador_A
from reduccion import f, h, resolver_B
from tres_sat import fuerza_bruta_B, generar_3sat, verificador_B

SEMILLA = 2026


def bateria_A(cuantas=40):
    """(1.4) Grafos al azar: el solver y la fuerza bruta coinciden; todo certificado pasa el verificador."""
    rng = random.Random(SEMILLA)
    si = no = 0
    for _ in range(cuantas):
        n = rng.randint(4, 10)
        aristas = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < rng.choice((0.2, 0.5, 0.8))]
        k = rng.randint(1, n)
        estado, S, _ = resolver_A(n, aristas, k)
        oraculo = fuerza_bruta_A(n, aristas, k)
        assert estado in ("si", "no"), estado
        assert (estado == "si") == (oraculo is not None), (n, aristas, k)
        if estado == "si":
            assert verificador_A(n, aristas, k, S)
            si += 1
        else:
            no += 1
    return si, no


def bateria_B(cuantas=40):
    """(2.5) Fórmulas al azar: el viaje completo coincide con la fuerza bruta; toda h(S) pasa verificador_B."""
    rng = random.Random(SEMILLA)
    si = no = 0
    for i in range(cuantas):
        n = rng.randint(3, 5)
        m = rng.randint(2, 6) if i % 2 else rng.randint(4 * n, 6 * n)  # pocas cláusulas: casi siempre «sí»
        F = generar_3sat(n, m, rng)
        estado, a = resolver_B(F, n)
        oraculo = fuerza_bruta_B(F, n)
        assert estado in ("si", "no"), estado
        assert (estado == "si") == (oraculo is not None), F
        if estado == "si":
            assert verificador_B(F, n, a)
            si += 1
        else:
            no += 1
    return si, no


def h_sobre_todas(cuantas=40):
    """(2.5) h sobre TODAS las soluciones de f(x), no solo la que devuelve el solver."""
    rng = random.Random(SEMILLA + 1)
    total = 0
    for _ in range(cuantas):
        n, m = rng.randint(3, 4), rng.randint(2, 4)
        F = generar_3sat(n, m, rng)
        nv, aristas, k, etiquetas = f(F)
        for r in range(k, nv + 1):
            for S in itertools.combinations(range(nv), r):
                if verificador_A(nv, aristas, k, S):
                    assert verificador_B(F, n, h(S, etiquetas, n)), (F, S)
                    total += 1
    return total


if __name__ == "__main__":
    print("Batería A (Independent Set vs fuerza bruta): %d «sí», %d «no»: OK" % bateria_A())
    print("Batería B (viaje completo vs fuerza bruta):  %d «sí», %d «no»: OK" % bateria_B())
    print("h sobre todas las soluciones de f(x): %d soluciones revisadas: OK" % h_sobre_todas())
