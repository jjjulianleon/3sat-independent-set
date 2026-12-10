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
    )
    bloque = "/*DATOS*/" + json.dumps(datos, ensure_ascii=False) + "/*FIN DATOS*/"
    html = open("demo.html", encoding="utf-8").read()
    html = re.sub(r"/\*DATOS\*/.*?/\*FIN DATOS\*/", lambda _: bloque, html, flags=re.S)
    open("demo.html", "w", encoding="utf-8").write(html)
    print("demo.html actualizado:", json.dumps(datos["baterias"]))
