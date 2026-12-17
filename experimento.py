"""(3.3) Experimento: viaje por A (3-SAT → Independent Set → milp) frente a 3-SAT directo con milp.

Uso:
    python experimento.py            # experimento completo (puede tardar; límite de 60 s por llamada)
    python experimento.py --rapido   # prueba de humo: tamaños chicos y límite corto
    python experimento.py --nombre proporcion --tamanos 60 --ratio 3 3.5 4 4.26 4.5 5 6   # hipótesis H2

Por tamaño n y proporción se generan `--por-tamano` fórmulas con m = round(ratio · n) cláusulas y semilla fija.
Por cada camino se mide: variables, restricciones, tiempo total, nodos de branch and bound
y si se resolvió (estado 0 o 2) dentro del límite. scipy no da los nodos cuando el estado es 2
(infactible), así que se leen siempre del registro de HiGHS.
Escribe resultados/<nombre>.csv (tras cada fórmula), resultados/resumen*.csv y las gráficas en figuras/.
"""
import argparse
import csv
import os
import random
import re
import statistics
import sys
import tempfile
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from independent_set import resolver_A
from reduccion import f, h
from tres_sat import generar_3sat, resolver_B_directo, verificador_B


def con_nodos(resolver, *args, **kw):
    """Corre resolver(..., registro=True) y lee «Nodes» del registro, que HiGHS escribe en el descriptor 1."""
    sys.stdout.flush()
    copia = os.dup(1)
    with tempfile.TemporaryFile() as tmp:
        os.dup2(tmp.fileno(), 1)
        try:
            r = resolver(*args, registro=True, **kw)
        finally:
            sys.stdout.flush()
            os.dup2(copia, 1)
            os.close(copia)
        tmp.seek(0)
        m = re.search(rb"^  Nodes +(\d+)", tmp.read(), re.M)
    nodos = int(m.group(1)) if m else None
    de_scipy = getattr(r[2], "mip_node_count", None)
    assert de_scipy is None or nodos == de_scipy, (nodos, de_scipy)
    return *r, nodos


def medir_via_A(F, n, limite):
    t = time.perf_counter()
    nv, aristas, k, etiquetas = f(F)
    estado, S, _, nodos = con_nodos(resolver_A, nv, aristas, k, limite=limite)
    if estado == "si":
        assert verificador_B(F, n, h(S, etiquetas, n))
    return dict(camino="via_A", variables=nv, restricciones=len(aristas) + 1, tiempo=time.perf_counter() - t,
                nodos=nodos, estado=estado)


def medir_directo(F, n, limite):
    t = time.perf_counter()
    estado, a, _, nodos = con_nodos(resolver_B_directo, F, n, limite=limite)
    return dict(camino="directo", variables=n, restricciones=len(F), tiempo=time.perf_counter() - t,
                nodos=nodos, estado=estado)


def guardar(ruta, datos):
    Path(ruta).parent.mkdir(exist_ok=True)
    with open(ruta, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(datos[0]))
        w.writeheader()
        w.writerows(datos)


def correr(tamanos, por_tamano, ratios, limite, semilla, ruta):
    rng = random.Random(semilla)
    filas = []
    for n, m in [(n, round(ratio * n)) for n in tamanos for ratio in ratios]:
        for i in range(por_tamano):
            F = generar_3sat(n, m, rng)
            r_a, r_d = medir_via_A(F, n, limite), medir_directo(F, n, limite)
            if "indeterminado" not in (r_a["estado"], r_d["estado"]):
                assert r_a["estado"] == r_d["estado"], F  # los dos caminos deben dar la misma respuesta
            for r in (r_a, r_d):
                filas.append(dict(n=n, m=m, instancia=i, **r))
            guardar(ruta, filas)  # tras cada fórmula: si se corta la corrida, no se pierde lo medido
            print(f"n={n:4d} m={m:4d} #{i}: via_A {r_a['estado']:>13} {r_a['tiempo']:7.2f} s {r_a['nodos']} nodos"
                  f" | directo {r_d['estado']:>13} {r_d['tiempo']:7.2f} s {r_d['nodos']} nodos", flush=True)
    return filas


def resumir(filas):
    resumen = []
    for (n, m, camino) in sorted({(r["n"], r["m"], r["camino"]) for r in filas}):
        g = [r for r in filas if (r["n"], r["m"], r["camino"]) == (n, m, camino)]
        resumen.append(dict(n=n, m=m, camino=camino, variables=g[0]["variables"],
                            restricciones=statistics.mean(r["restricciones"] for r in g),
                            tiempo_mediana=statistics.median(r["tiempo"] for r in g),
                            nodos_media=statistics.mean([r["nodos"] for r in g if r["nodos"] is not None] or [float("nan")]),
                            resueltas=sum(r["estado"] != "indeterminado" for r in g) / len(g),
                            si=sum(r["estado"] == "si" for r in g), no=sum(r["estado"] == "no" for r in g)))
    return resumen


def graficar(resumen, limite, nombre_archivo, por_ratio):
    Path("figuras").mkdir(exist_ok=True)
    for clave, etiqueta, log in [("tiempo_mediana", "tiempo (s, mediana)", True), ("nodos_media", "nodos B&B (media)", True),
                                 ("resueltas", f"fracción resuelta en {limite} s", False)]:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        for camino, nombre, color in [("via_A", "por Independent Set", "#0B8F6A"), ("directo", "3-SAT directo", "#B5179E")]:
            pts = [(r["m"] / r["n"] if por_ratio else r["n"], r[clave]) for r in resumen if r["camino"] == camino]
            ax.plot(*zip(*pts), marker="s" if camino == "via_A" else "o", color=color, label=nombre)
        if log:
            ax.set_yscale("symlog" if clave == "nodos_media" else "log")
        ax.set_xlabel("m/n (cláusulas por variable)" if por_ratio else "n (variables de 3-SAT)")
        ax.set_ylabel(etiqueta)
        if clave == "tiempo_mediana":
            ax.axhline(limite, color="gray", ls="--", lw=1)  # en el límite, el tiempo es solo el corte
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2, frameon=False)
        fig.tight_layout()
        fig.savefig(f"figuras/{nombre_archivo}_{clave}.png", dpi=200)
        plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--tamanos", type=int, nargs="+", default=[20, 40, 60, 80, 100, 150, 200])
    p.add_argument("--por-tamano", type=int, default=5)
    p.add_argument("--ratio", type=float, nargs="+", default=[4.26], help="cláusulas por variable (m = ratio · n)")
    p.add_argument("--nombre", default="experimento", help="nombre de los archivos de salida")
    p.add_argument("--limite", type=float, default=60)
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--rapido", action="store_true", help="prueba de humo: n = 10, 20; 2 por tamaño; límite 5 s")
    a = p.parse_args()
    if a.rapido:
        a.tamanos, a.por_tamano, a.limite = [10, 20], 2, 5
    sufijo = "_rapido" if a.rapido else ""
    filas = correr(a.tamanos, a.por_tamano, a.ratio, a.limite, a.semilla, f"resultados/{a.nombre}{sufijo}.csv")
    resumen = resumir(filas)
    guardar("resultados/resumen" + ("" if a.nombre == "experimento" else f"_{a.nombre}") + f"{sufijo}.csv", resumen)
    print("\n n    m   camino   variables  restricciones  mediana(s)  nodos  resueltas  sí/no")
    for r in resumen:
        print(f"{r['n']:4d} {r['m']:4d} {r['camino']:>8} {r['variables']:9d} {r['restricciones']:13.0f} {r['tiempo_mediana']:11.3f}"
              f" {r['nodos_media']:6.0f} {r['resueltas']:9.0%}  {r['si']}/{r['no']}")
    if not a.rapido:
        graficar(resumen, a.limite, a.nombre, len(a.ratio) > 1)
        print(f"Gráficas en figuras/{a.nombre}_*.png")
