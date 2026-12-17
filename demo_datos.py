"""Calcula con milp los resultados que muestra demo.html y los escribe dentro de ella.

Uso: python demo_datos.py
Reemplaza el bloque entre /*DATOS*/ y /*FIN DATOS*/ de demo.html. Así la demo muestra
resultados reales de ejecutar el código, no números escritos a mano.
"""
import itertools
import json
import random
import re
import statistics

import scipy

import csv
from pathlib import Path

from genetico import maximo_A, resolver_B_ag
from independent_set import relajacion_A, resolver_A
from pruebas import bateria_A, bateria_B, h_sobre_todas, varias_soluciones
from reduccion import f, h
from tres_sat import generar_3sat, verificador_B


def instancia(F, n, soluciones=0):
    nv, aristas, k, etiquetas = f(F)
    estado, S, res = resolver_A(nv, aristas, k)
    st_rel, x_rel = relajacion_A(nv, aristas, k)
    d = dict(F=F, n=n, N=nv, E=len(aristas), k=k, restricciones=len(aristas) + 1, status=int(res.status),
             mensaje=res.message, estado=estado, S=S, relajacion_status=int(st_rel),
             relajacion_x=None if x_rel is None else [round(float(v), 3) + 0.0 for v in x_rel])
    vistas = []
    for _ in range(soluciones):
        e, Si, _ = resolver_A(nv, aristas, k, excluir=tuple(map(tuple, vistas)))
        if e != "si":
            break
        assert verificador_B(F, n, h(Si, etiquetas, n))
        vistas.append(Si)
    d["soluciones"] = vistas
    return d


def tamanos(semilla=2026, ratio=4.26, sizes=(20, 40, 60, 80, 100, 150, 200), por_tamano=5):
    """Solo cuenta variables y restricciones de cada camino (no mide tiempos)."""
    rng = random.Random(semilla)
    filas = []
    for n in sizes:
        m = round(ratio * n)
        E = []
        for _ in range(por_tamano):
            F = generar_3sat(n, m, rng)
            E.append(len(f(F)[1]))
        filas.append(dict(n=n, m=m, directo_var=n, directo_res=m, viaA_var=3 * m, viaA_res=round(statistics.mean(E)) + 1))
    return filas


def ag():
    """Dos corridas del AG con su historia (mismas instancias que genetico.bateria) y el resumen de ag.csv."""
    rng = random.Random(2026)
    Fs = {(n, i): generar_3sat(n, round(4.26 * n), rng) for n in (5, 10, 20, 30, 40) for i in range(5)}
    corridas = []
    for n, i in ((20, 3), (30, 3)):
        F = Fs[(n, i)]
        nv, aristas, k, _ = f(F)
        estado, S, _, historia, sat = resolver_B_ag(F, n, semilla=2026 + i)
        corridas.append(dict(n=n, m=k, N=nv, E=len(aristas), estado=estado, S=len(S), sat=sat,
                             alfa=maximo_A(nv, aristas), historia=historia))
    resumen = None
    if Path("resultados/ag.csv").exists():  # lo escribe make ag
        with open("resultados/ag.csv") as fh:
            filas = list(csv.DictReader(fh))
        resumen = [dict(n=int(n), total=len(g), optimo=sum(r["optimo"] == "True" for r in g),
                        si=sum(r["estado"] == "si" for r in g),
                        seg_ag=round(statistics.mean(float(r["seg_ag"]) for r in g), 2),
                        seg_milp=round(statistics.mean(float(r["seg_milp"]) for r in g), 2))
                   for n in dict.fromkeys(r["n"] for r in filas) for g in [[r for r in filas if r["n"] == n]]]
    return dict(corridas=corridas, resumen=resumen)


def experimento():
    """Resúmenes que escriben make experimento y make proporcion, más la separación «sí» / «no» de H3."""
    def leer(nombre):
        ruta = Path(f"resultados/{nombre}.csv")
        if not ruta.exists():
            return None
        with open(ruta) as fh:
            return list(csv.DictReader(fh))

    def resumen(nombre):
        filas = leer(nombre)
        return filas and [dict(n=int(r["n"]), m=int(r["m"]), camino=r["camino"], t=float(r["tiempo_mediana"]),
                               nodos=round(float(r["nodos_media"])), resueltas=round(5 * float(r["resueltas"])),
                               si=int(r["si"]), no=int(r["no"])) for r in filas]

    filas, h3 = leer("experimento"), []
    for n, camino in dict.fromkeys((int(r["n"]), r["camino"]) for r in filas or []):
        g = {e: [r for r in filas if (int(r["n"]), r["camino"], r["estado"]) == (n, camino, e)] for e in ("si", "no")}
        h3.append(dict(n=n, camino=camino, **{e: g[e] and dict(
            total=len(g[e]), t=statistics.median(float(r["tiempo"]) for r in g[e]),
            nodos=round(statistics.median(int(r["nodos"]) for r in g[e]))) or None for e in g}))
    return dict(resumen=resumen("resumen"), proporcion=resumen("resumen_proporcion"), h3=h3)


if __name__ == "__main__":
    si_A, no_A, no_rel = bateria_A()
    si_B, no_B = bateria_B()
    datos = dict(
        scipy=scipy.__version__,
        si=instancia([(1, -2, 3), (-1, 2, 3), (-1, -2, -3)], 3, soluciones=5),
        no=instancia([tuple(s * v for s, v in zip(sg, (1, 2, 3))) for sg in itertools.product((1, -1), repeat=3)], 3),
        baterias=dict(A_si=si_A, A_no=no_A, A_no_relajacion_factible=no_rel, B_si=si_B, B_no=no_B,
                      h_todas=h_sobre_todas(), h_solver=varias_soluciones()),
        tamanos=tamanos(),
        ag=ag(),
        experimento=experimento(),
    )
    bloque = "/*DATOS*/" + json.dumps(datos, ensure_ascii=False) + "/*FIN DATOS*/"
    html = open("demo.html", encoding="utf-8").read()
    html = re.sub(r"/\*DATOS\*/.*?/\*FIN DATOS\*/", lambda _: bloque, html, flags=re.S)
    open("demo.html", "w", encoding="utf-8").write(html)
    print("demo.html actualizado:", json.dumps(datos["baterias"]))
