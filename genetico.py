"""Extra: algoritmo genético para A (Independent Set), con regreso a B por h.

El AG busca; no demuestra nada. Por eso todo lo que devuelve pasa por los mismos verificadores:
  1. verificador_A: S es independiente.
  2. h(S) y verificador_B: la asignación satisface x.
  3. Optimalidad: |S| se compara con α(f(x)), el máximo exacto que calcula milp (maximo_A).
El AG nunca puede decir «no»: si no llega a |S| = m, el resultado es «indeterminado».

Uso: python genetico.py   (batería con semilla; escribe resultados/ag.csv)
"""
import csv
import random
import time
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from independent_set import programa_A, verificador_A
from reduccion import f, h
from tres_sat import generar_3sat, verificador_B


def reparar(bits, vecinos, rng):
    """Convierte cualquier vector de bits en un independiente maximal.

    Recorre los vértices en orden aleatorio: primero conserva los marcados que no chocan con los ya
    elegidos; después agrega todo vértice que todavía quepa. Costo O(N + |E|).
    """
    orden = list(range(len(bits)))
    rng.shuffle(orden)
    S = set()
    for v in orden:
        if bits[v] and not vecinos[v] & S:
            S.add(v)
    for v in orden:
        if v not in S and not vecinos[v] & S:
            S.add(v)
    return [int(v in S) for v in range(len(bits))]


def ag_A(n, aristas, objetivo=None, poblacion=50, generaciones=300, semilla=2026):
    """AG sobre vectores de bits x ∈ {0,1}^n (el mismo x_v del programa entero).

    Aptitud: |S| (todo individuo se repara, así que siempre es independiente).
    Selección por torneo de 3, cruce uniforme, mutación bit a bit con prob. 1/n, elitismo de 1.
    Para cuando |S| ≥ objetivo o tras `generaciones`. Devuelve (S, historia del mejor |S|).
    """
    rng = random.Random(semilla)
    vecinos = [set() for _ in range(n)]
    for u, v in aristas:
        vecinos[u].add(v)
        vecinos[v].add(u)
    pob = [reparar([rng.random() < 0.5 for _ in range(n)], vecinos, rng) for _ in range(poblacion)]
    historia = []
    for g in range(generaciones + 1):
        pob.sort(key=sum, reverse=True)
        historia.append(sum(pob[0]))
        if (objetivo is not None and historia[-1] >= objetivo) or g == generaciones:
            break
        hijos = [pob[0]]
        while len(hijos) < poblacion:
            p, q = (max(rng.sample(pob, 3), key=sum) for _ in range(2))
            hijo = [a if rng.random() < 0.5 else b for a, b in zip(p, q)]
            hijo = [1 - b if rng.random() < 1 / n else b for b in hijo]
            hijos.append(reparar(hijo, vecinos, rng))
        pob = hijos
    S = [v for v in range(n) if pob[0][v]]
    if not verificador_A(n, aristas, len(S), S):
        raise RuntimeError("el AG devolvió un S que no es independiente")
    return S, historia


def maximo_A(n, aristas, limite=60):
    """α(G) exacto con milp: el programa de A con k = 0 y objetivo máx Σ x_v.

    Devuelve α, o None si milp no terminó con estado 0 (por ejemplo, por el límite de tiempo).
    """
    M, lo, hi = programa_A(n, aristas, 0)
    res = milp(c=-np.ones(n), integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(M, lo, hi), options={"time_limit": limite})
    if res.status != 0:
        return None
    S = [v for v in range(n) if round(res.x[v]) == 1]
    if not verificador_A(n, aristas, len(S), S):
        raise RuntimeError("milp devolvió un máximo que no es independiente")
    return len(S)


def resolver_B_ag(F, n, **kw):
    """El viaje con el AG en lugar de milp: h(ag_A(f(x))).

    Devuelve (estado, S, asignación, historia, cláusulas satisfechas) con estado «si» o «indeterminado».
    """
    nv, aristas, k, etiquetas = f(F)
    S, historia = ag_A(nv, aristas, objetivo=k, **kw)
    a = h(S, etiquetas, n)
    satisfechas = sum(any((l > 0) == a[abs(l)] for l in c) for c in F)
    ok = verificador_B(F, n, a)
    if len(S) == k and not ok:
        raise RuntimeError(f"|S| = m pero h(S) no satisface x: S={S}")
    return ("si" if ok else "indeterminado"), S, a, historia, satisfechas


def bateria(tamanos=(5, 10, 20, 30, 40), por_tamano=5, ratio=4.26, semilla=2026):
    rng = random.Random(semilla)
    filas = []
    for nvar in tamanos:
        for i in range(por_tamano):
            F = generar_3sat(nvar, round(ratio * nvar), rng)
            nv, aristas, k, _ = f(F)
            t = time.perf_counter()
            estado, S, _, historia, sat = resolver_B_ag(F, nvar, semilla=semilla + i)
            t_ag = time.perf_counter() - t
            t = time.perf_counter()
            alfa = maximo_A(nv, aristas)
            t_milp = time.perf_counter() - t
            if alfa is not None and len(S) > alfa:
                raise RuntimeError("el AG superó al máximo exacto: imposible")
            filas.append(dict(n=nvar, m=k, vertices=nv, S_ag=len(S), alfa_milp=alfa,
                              optimo=alfa is not None and len(S) == alfa, estado=estado,
                              clausulas_sat=sat, generaciones=len(historia) - 1,
                              seg_ag=round(t_ag, 3), seg_milp=round(t_milp, 3)))
            print(*filas[-1].values(), sep="\t", flush=True)
    return filas


if __name__ == "__main__":
    print("n\tm\tN\t|S| AG\tα milp\tóptimo\testado\tsat\tgen\ts AG\ts milp")
    filas = bateria()
    Path("resultados").mkdir(exist_ok=True)
    with open("resultados/ag.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=filas[0])
        w.writeheader()
        w.writerows(filas)
    print(f"\nEl AG llegó al máximo exacto en {sum(r['optimo'] for r in filas)} de {len(filas)} instancias; "
          f"«sí» certificado en {sum(r['estado'] == 'si' for r in filas)}. Escrito resultados/ag.csv")
