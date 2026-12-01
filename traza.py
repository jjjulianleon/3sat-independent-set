"""Trazas (2.6) y del hito: una instancia «sí» y una «no», paso a paso. Uso: python traza.py"""
import itertools
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from independent_set import programa_A, relajacion_A, resolver_A, verificador_A
from reduccion import f, h
from tres_sat import verificador_B


def literal(l):
    return ("x" if l > 0 else "¬x") + str(abs(l))


def formula(F):
    return " ∧ ".join("(" + " ∨ ".join(literal(l) for l in c) + ")" for c in F)


def dibujar(F, aristas, etiquetas, S=()):
    """Un triángulo por cláusula; aristas entre literales opuestos en rojo punteado; S en verde."""
    pos = {}
    for j in range(len(F)):
        x0 = 3.2 * j
        pos[3 * j], pos[3 * j + 1], pos[3 * j + 2] = (x0, 0), (x0 + 1.4, 0), (x0 + 0.7, 1.2)
    fig, ax = plt.subplots(figsize=(1.9 * len(F) + 1, 3))
    for u, v in aristas:
        triangulo = u // 3 == v // 3
        (x1, y1), (x2, y2) = pos[u], pos[v]
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(
            arrowstyle="-", color="0.35" if triangulo else "#c0392b", lw=1.4,
            ls="-" if triangulo else "--", connectionstyle="arc3" if triangulo else "arc3,rad=-0.35"))
    for v, (x, y) in pos.items():
        ax.scatter(x, y, s=900, zorder=3, color="#27ae60" if v in S else "white", edgecolors="black")
        ax.text(x, y, literal(etiquetas[v]), ha="center", va="center", zorder=4, fontsize=10)
        ax.text(x, y - 0.42, str(v), ha="center", va="center", fontsize=7, color="0.4")
    for j in range(len(F)):
        ax.text(3.2 * j + 0.7, 1.75, f"C{j + 1}", ha="center", fontsize=9)
    ax.set_axis_off()
    ax.set_ylim(-0.8, 2.1)
    fig.tight_layout()
    return fig


def traza(F, n, nombre):
    print(f"\n=== Instancia {nombre} ===")
    print("x =", formula(F), f"   (n = {n} variables, m = {len(F)} cláusulas)")
    nv, aristas, k, etiquetas = f(F)
    print(f"f(x): G con {nv} vértices, {len(aristas)} aristas, k = {k}")
    print("  vértice → literal:", ", ".join(f"{v}:{literal(l)}" for v, l in enumerate(etiquetas)))
    print("  aristas de triángulo:", [e for e in aristas if e[0] // 3 == e[1] // 3])
    print("  aristas entre opuestos:", [e for e in aristas if e[0] // 3 != e[1] // 3])
    M, lo, hi = programa_A(nv, aristas, k)
    print(f"Programa entero: {nv} variables x_v ∈ {{0,1}}, {M.shape[0]} restricciones "
          f"({len(aristas)} de arista + 1 de tamaño)")
    estado, S, res = resolver_A(nv, aristas, k)
    print(f"milp: status = {res.status} ({res.message})  →  {estado}")
    if estado == "si":
        print("  x redondeado =", [int(v in S) for v in range(nv)])
        print("  S =", S, "=", [literal(etiquetas[v]) for v in S], "  verificador_A:", verificador_A(nv, aristas, k, S))
        a = h(S, etiquetas, n)
        print("h(S) =", {f"x{i}": a[i] for i in range(1, n + 1)}, "  verificador_B:", verificador_B(F, n, a))
        Path("figuras").mkdir(exist_ok=True)
        fig = dibujar(F, aristas, etiquetas, S)
        fig.savefig(f"figuras/traza_{nombre}.png", dpi=200)
        plt.close(fig)
        print(f"  figura: figuras/traza_{nombre}.png")
    st, x = relajacion_A(nv, aristas, k)
    print(f"Relajación lineal: status = {st}, x = {[round(float(v), 3) for v in x] if x is not None else None}")


if __name__ == "__main__":
    traza([(1, -2, 3), (-1, 2, 3), (-1, -2, -3)], 3, "si")
    # Las 8 cláusulas posibles sobre x1, x2, x3: cada asignación viola exactamente una.
    traza([tuple(s * v for s, v in zip(signos, (1, 2, 3))) for signos in itertools.product((1, -1), repeat=3)], 3, "no")
