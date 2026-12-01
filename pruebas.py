"""Baterías (1.4) y (2.5). Uso: python pruebas.py

Son evidencia, no demostración: las pruebas de corrección van escritas en el informe.
"""
import itertools
import random

from independent_set import fuerza_bruta_A, relajacion_A, resolver_A, verificador_A
from reduccion import f, h, resolver_B
from tres_sat import fuerza_bruta_B, generar_3sat, resolver_B_directo, verificador_B

SEMILLA = 2026


def bateria_A(cuantas=40):
    """(1.4) Grafos al azar: el solver y la fuerza bruta coinciden; todo certificado pasa el verificador.

    (1.5) En las mismas instancias se resuelve la relajación lineal y se cuentan los «no» con relajación factible.
    """
    rng = random.Random(SEMILLA)
    si = no = no_relajado_factible = 0
    for _ in range(cuantas):
        n = rng.randint(4, 10)
        aristas = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < rng.choice((0.2, 0.5, 0.8))]
        k = rng.randint(1, n)
        estado, S, _ = resolver_A(n, aristas, k)
        oraculo = fuerza_bruta_A(n, aristas, k)
        assert estado in ("si", "no"), estado
        assert (estado == "si") == (oraculo is not None), (n, aristas, k)
        st_rel, _ = relajacion_A(n, aristas, k)
        if estado == "si":
            assert verificador_A(n, aristas, k, S)
            assert st_rel == 0  # si el entero es factible, la relajación también
            si += 1
        else:
            no += 1
            no_relajado_factible += st_rel == 0
    return si, no, no_relajado_factible


def varias_soluciones(cuantas=40, por_instancia=5):
    """(2.5) Le pide al SOLVER hasta 5 soluciones distintas de una misma f(x) (cortes Σ_{v∈S} x_v ≤ |S|−1)
    y comprueba que h(S) pasa verificador_B en cada una."""
    rng = random.Random(SEMILLA + 2)
    total = 0
    for _ in range(cuantas):
        n = rng.randint(3, 8)
        F = generar_3sat(n, rng.randint(3, 2 * n), rng)
        nv, aristas, k, etiquetas = f(F)
        vistas = []
        for _ in range(por_instancia):
            estado, S, _ = resolver_A(nv, aristas, k, excluir=tuple(vistas))
            assert estado in ("si", "no"), estado
            if estado == "no":
                break
            assert S not in vistas
            assert verificador_B(F, n, h(S, etiquetas, n)), (F, S)
            vistas.append(S)
        total += len(vistas)
    return total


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
        estado_d, a_d, _ = resolver_B_directo(F, n)  # (3.1) el camino directo también coincide
        assert estado_d == estado, F
        if estado == "si":
            assert verificador_B(F, n, a) and verificador_B(F, n, a_d)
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
    print("Batería A (Independent Set vs fuerza bruta): %d «sí», %d «no»: OK; "
          "relajación factible en %d de los «no»" % bateria_A())
    print("Batería B (viaje completo y 3-SAT directo vs fuerza bruta): %d «sí», %d «no»: OK" % bateria_B())
    print("h sobre todas las soluciones de f(x): %d soluciones revisadas: OK" % h_sobre_todas())
    print("h sobre varias soluciones devueltas por el solver: %d soluciones: OK" % varias_soluciones())
