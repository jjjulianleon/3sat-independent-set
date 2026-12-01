"""(3.3) Experimento: viaje por A (3-SAT → Independent Set → milp) frente a 3-SAT directo con milp.

Uso:
    python experimento.py            # experimento completo (puede tardar; límite de 60 s por llamada)
    python experimento.py --rapido   # prueba de humo: tamaños chicos y límite corto

Por tamaño n se generan `--por-tamano` fórmulas con m = round(ratio · n) cláusulas y semilla fija.
Por cada camino se mide: variables, restricciones, tiempo total, nodos de branch and bound
(res.mip_node_count) y si se resolvió (estado 0 o 2) dentro del límite.
Escribe resultados/experimento.csv y las gráficas en figuras/.
"""
import argparse
import csv
import random
import statistics
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from independent_set import resolver_A
from reduccion import f, h
from tres_sat import generar_3sat, resolver_B_directo, verificador_B


def medir_via_A(F, n, limite):
    t = time.perf_counter()
    nv, aristas, k, etiquetas = f(F)
    estado, S, res = resolver_A(nv, aristas, k, limite=limite)
    if estado == "si":
        assert verificador_B(F, n, h(S, etiquetas, n))
    return dict(camino="via_A", variables=nv, restricciones=len(aristas) + 1, tiempo=time.perf_counter() - t,
                nodos=getattr(res, "mip_node_count", None), estado=estado)


def medir_directo(F, n, limite):
    t = time.perf_counter()
    estado, a, res = resolver_B_directo(F, n, limite=limite)
    return dict(camino="directo", variables=n, restricciones=len(F), tiempo=time.perf_counter() - t,
                nodos=getattr(res, "mip_node_count", None), estado=estado)


def correr(tamanos, por_tamano, ratio, limite, semilla):
    rng = random.Random(semilla)
    filas = []
    for n in tamanos:
        m = round(ratio * n)
        for i in range(por_tamano):
            F = generar_3sat(n, m, rng)
            r_a, r_d = medir_via_A(F, n, limite), medir_directo(F, n, limite)
            if "indeterminado" not in (r_a["estado"], r_d["estado"]):
                assert r_a["estado"] == r_d["estado"], F  # los dos caminos deben dar la misma respuesta
            for r in (r_a, r_d):
                filas.append(dict(n=n, m=m, instancia=i, **r))
            print(f"n={n:4d} m={m:4d} #{i}: via_A {r_a['estado']:>13} {r_a['tiempo']:7.2f} s {r_a['nodos']} nodos"
                  f" | directo {r_d['estado']:>13} {r_d['tiempo']:7.2f} s {r_d['nodos']} nodos", flush=True)
    return filas


def resumir(filas):
    resumen = []
    for (n, camino) in sorted({(r["n"], r["camino"]) for r in filas}):
        g = [r for r in filas if r["n"] == n and r["camino"] == camino]
        resumen.append(dict(n=n, camino=camino, variables=g[0]["variables"],
                            restricciones=statistics.mean(r["restricciones"] for r in g),
                            tiempo_mediana=statistics.median(r["tiempo"] for r in g),
                            # scipy no reporta nodos cuando el estado es 2 (infactible): esas se excluyen de la media
                            nodos_media=statistics.mean([r["nodos"] for r in g if r["nodos"] is not None] or [float("nan")]),
                            resueltas=sum(r["estado"] != "indeterminado" for r in g) / len(g),
                            si=sum(r["estado"] == "si" for r in g), no=sum(r["estado"] == "no" for r in g)))
    return resumen


def graficar(resumen, limite):
    Path("figuras").mkdir(exist_ok=True)
    for clave, etiqueta, log in [("tiempo_mediana", "tiempo (s, mediana)", True), ("nodos_media", "nodos B&B (media)", True),
                                 ("resueltas", f"fracción resuelta en {limite} s", False)]:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        for camino, nombre in [("via_A", "por Independent Set"), ("directo", "3-SAT directo")]:
            pts = [(r["n"], r[clave]) for r in resumen if r["camino"] == camino]
            ax.plot(*zip(*pts), marker="o", label=nombre)
        if log:
            ax.set_yscale("symlog" if clave == "nodos_media" else "log")
        ax.set_xlabel("n (variables de 3-SAT)")
        ax.set_ylabel(etiqueta)
        ax.legend()
        fig.tight_layout()
        fig.savefig(f"figuras/experimento_{clave}.png", dpi=200)
        plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--tamanos", type=int, nargs="+", default=[20, 40, 60, 80, 100, 150, 200])
    p.add_argument("--por-tamano", type=int, default=5)
    p.add_argument("--ratio", type=float, default=4.26, help="cláusulas por variable (m = ratio · n)")
    p.add_argument("--limite", type=float, default=60)
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--rapido", action="store_true", help="prueba de humo: n = 10, 20; 2 por tamaño; límite 5 s")
    a = p.parse_args()
    if a.rapido:
        a.tamanos, a.por_tamano, a.limite = [10, 20], 2, 5
    filas = correr(a.tamanos, a.por_tamano, a.ratio, a.limite, a.semilla)
    resumen = resumir(filas)
    Path("resultados").mkdir(exist_ok=True)
    sufijo = "_rapido" if a.rapido else ""
    for nombre, datos in [(f"experimento{sufijo}.csv", filas), (f"resumen{sufijo}.csv", resumen)]:
        with open(f"resultados/{nombre}", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(datos[0]))
            w.writeheader()
            w.writerows(datos)
    print("\n n   camino   variables  restricciones  mediana(s)  nodos  resueltas  sí/no")
    for r in resumen:
        print(f"{r['n']:4d} {r['camino']:>8} {r['variables']:9d} {r['restricciones']:13.0f} {r['tiempo_mediana']:11.3f}"
              f" {r['nodos_media']:6.0f} {r['resueltas']:9.0%}  {r['si']}/{r['no']}")
    if not a.rapido:
        graficar(resumen, a.limite)
        print("Gráficas en figuras/experimento_*.png")
