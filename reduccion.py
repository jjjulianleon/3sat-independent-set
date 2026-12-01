"""La reducción 3-SAT → Independent Set (DPV §8.3, págs. 263–265): f, h y el viaje completo."""
from independent_set import resolver_A
from tres_sat import verificador_B


def f(F):
    """Traducción: un triángulo por cláusula y una arista entre cada par de literales opuestos.

    El vértice 3j + p es el literal p de la cláusula j. Devuelve (n_vertices, aristas, k, etiquetas)
    con k = número de cláusulas y etiquetas[v] = literal del vértice v.
    """
    etiquetas = [l for c in F for l in c]
    aristas = []
    for j in range(len(F)):
        a, b, c = 3 * j, 3 * j + 1, 3 * j + 2
        aristas += [(a, b), (a, c), (b, c)]
    for u in range(len(etiquetas)):
        for v in range(u + 1, len(etiquetas)):
            if etiquetas[u] == -etiquetas[v]:
                aristas.append((u, v))
    return len(etiquetas), aristas, len(F), etiquetas


def h(S, etiquetas, n):
    """Regreso: x_i = True si S tiene un vértice con literal x_i, False si tiene ¬x_i.

    Las variables que S no toca quedan en False (cualquier valor sirve).
    """
    a = [False] * (n + 1)
    for v in S:
        a[abs(etiquetas[v])] = etiquetas[v] > 0
    return a


def resolver_B(F, n, limite=None):
    """resolver_B(x) = h(resolver_A(f(x))). Devuelve (estado, asignación o None)."""
    nv, aristas, k, etiquetas = f(F)
    estado, S, _ = resolver_A(nv, aristas, k, limite=limite)
    if estado != "si":
        return estado, None
    a = h(S, etiquetas, n)
    if not verificador_B(F, n, a):
        raise RuntimeError(f"h(S) no satisface la fórmula: S={S}")
    return "si", a
