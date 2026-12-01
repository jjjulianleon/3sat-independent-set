"""App interactiva del viaje de ida y vuelta 3-SAT → Independent Set. Uso: streamlit run app.py"""
import itertools
import random
import time

import matplotlib.pyplot as plt
import streamlit as st

from independent_set import programa_A, relajacion_A, resolver_A, verificador_A
from reduccion import f, h
from tres_sat import fuerza_bruta_B, generar_3sat, leer_formula, verificador_B
from traza import dibujar, formula, literal

LIMITE = 60  # segundos por llamada a milp
MAX_DIBUJO = 12  # cláusulas: más que esto y el grafo deja de leerse

EJEMPLOS = {
    "Ejemplo «sí» (3 cláusulas)": "(x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x1 ∨ ¬x2 ∨ ¬x3)",
    "Ejemplo «no» (las 8 cláusulas sobre x1, x2, x3)": "\n".join(
        " ".join(str(s * v) for s, v in zip(signos, (1, 2, 3))) for signos in itertools.product((1, -1), repeat=3)),
}

st.set_page_config(page_title="3-SAT → Independent Set", layout="wide")
st.title("Ida y vuelta: 3-SAT → Independent Set")
st.caption("x de B (3-SAT) —f→ f(x) de A (Independent Set) —milp→ S —h→ h(S), comprobada por verificador_B. "
           "Reducción: Dasgupta, Papadimitriou y Vazirani, §8.3.")

# ---------------------------------------------------------------- instancia x
with st.sidebar:
    st.header("Instancia x de 3-SAT")
    modo = st.radio("Origen", ["Escribir", "Ejemplo", "Generar con semilla"])
    if modo == "Escribir":
        texto = st.text_area("Una cláusula por línea («1 -2 3») o entre paréntesis («(x1 ∨ ¬x2 ∨ x3) ∧ …»)",
                             EJEMPLOS["Ejemplo «sí» (3 cláusulas)"], height=180)
    elif modo == "Ejemplo":
        texto = EJEMPLOS[st.selectbox("Ejemplo", list(EJEMPLOS))]
    else:
        n_gen = st.number_input("n (variables)", 3, 200, 4)
        m_gen = st.number_input("m (cláusulas)", 1, 300, 6)
        semilla = st.number_input("Semilla", 0, 10**9, 2026)
        F_gen = generar_3sat(int(n_gen), int(m_gen), random.Random(int(semilla)))
        texto = "\n".join(" ".join(map(str, c)) for c in F_gen)
        st.code(texto if m_gen <= 30 else "\n".join(texto.splitlines()[:30]) + "\n…", language=None)

try:
    F, n = leer_formula(texto)
except ValueError as e:
    st.error(f"Fórmula inválida: {e}")
    st.stop()
m = len(F)


@st.cache_data(show_spinner="Resolviendo con milp…")
def viaje(F, n, excluir=()):
    """Corre el viaje completo y guarda solo datos simples (para el caché)."""
    nv, aristas, k, etiquetas = f(F)
    t = time.perf_counter()
    estado, S, res = resolver_A(nv, aristas, k, limite=LIMITE, excluir=excluir)
    seg = time.perf_counter() - t
    a = h(S, etiquetas, n) if estado == "si" else None
    return dict(nv=nv, aristas=aristas, k=k, etiquetas=etiquetas, estado=estado, S=S, a=a, seg=seg,
                status=res.status if res else None, mensaje=res.message if res else "",
                nodos=getattr(res, "mip_node_count", None), x=None if res is None or res.x is None else list(res.x),
                ok_A=estado == "si" and verificador_A(nv, aristas, k, S),
                ok_B=a is not None and verificador_B(F, n, a))


F = tuple(F)
r = viaje(F, n)

# ---------------------------------------------------------------- resumen
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("x: variables / cláusulas", f"{n} / {m}")
c2.metric("f(x): vértices / aristas", f"{r['nv']} / {len(r['aristas'])}")
c3.metric("milp: status", r["status"], {"si": "sí", "no": "no (infactible)", "indeterminado": "indeterminado"}[r["estado"]],
          delta_color="off")
c4.metric("Tiempo / nodos B&B", f"{r['seg']:.3f} s", f"{r['nodos'] if r['nodos'] is not None else '—'} nodos",
          delta_color="off")
c5.metric("verificador_B(h(S))", "aprobado" if r["ok_B"] else ("—" if r["estado"] != "si" else "FALLA"))

t1, t2, t3, t4, t5, t6 = st.tabs(["① Instancia x", "② Traducción f(x)", "③ Programa entero de A",
                                  "④ Regreso h(S)", "⑤ Otras soluciones", "⑥ Relajación lineal"])

with t1:
    st.markdown(f"**x =** {formula(F)}")
    st.write(f"n = {n} variables, m = {m} cláusulas, cada una con exactamente tres literales de variables distintas.")
    if n <= 20 and st.button("Comparar con fuerza bruta (2ⁿ asignaciones)"):
        a_fb = fuerza_bruta_B(list(F), n)
        coincide = (a_fb is not None) == (r["estado"] == "si")
        st.write(f"Fuerza bruta: **{'sí' if a_fb else 'no'}** · viaje completo: **{r['estado']}** · "
                 f"{'coinciden ✅' if coincide else 'NO coinciden ❌'}")

with t2:
    st.markdown("Un vértice por cada aparición de literal (el vértice 3j + p es el literal p de la cláusula j), "
                "un **triángulo** por cláusula (gris) y una arista entre cada par de **literales opuestos** "
                f"(rojo). Meta: **k = m = {m}**.")
    tri = [e for e in r["aristas"] if e[0] // 3 == e[1] // 3]
    st.write(f"N = 3m = {r['nv']} vértices · {len(tri)} aristas de triángulo · "
             f"{len(r['aristas']) - len(tri)} entre opuestos · construcción en O(m²).")
    if m <= MAX_DIBUJO:
        st.pyplot(dibujar(F, r["aristas"], r["etiquetas"]))
    else:
        st.info(f"Con más de {MAX_DIBUJO} cláusulas el grafo no se lee; se muestra solo la tabla.")
    st.dataframe([{"vértice": v, "cláusula": f"C{v // 3 + 1}", "literal": literal(l)} for v, l in enumerate(r["etiquetas"])],
                 hide_index=True, height=250)

with t3:
    st.latex(r"x_v \in \{0,1\}\ \ \forall v, \qquad x_u + x_v \le 1\ \ \forall uv \in E, \qquad \sum_v x_v \ge k")
    M, _, _ = programa_A(r["nv"], r["aristas"], r["k"])
    st.write(f"{M.shape[1]} variables, {M.shape[0]} restricciones ({len(r['aristas'])} de arista + 1 de tamaño). "
             f"Sin objetivo: factibilidad. Límite de tiempo: {LIMITE} s.")
    st.write(f"**milp** → status **{r['status']}**: {r['mensaje']}")
    st.markdown("Lectura del estado: **0** = encontró solución (se redondea y se verifica) · **2** = infactible, "
                "o sea «no» · cualquier otro = **indeterminado** (no es un «no»).")
    if r["estado"] == "si":
        st.write("x redondeado =", "".join(str(int(v in r["S"])) for v in range(r["nv"])))
        st.write(f"S = {r['S']} = {[literal(r['etiquetas'][v]) for v in r['S']]} · "
                 f"verificador_A: **{'aprobado' if r['ok_A'] else 'FALLA'}**")
        if m <= MAX_DIBUJO:
            st.pyplot(dibujar(F, r["aristas"], r["etiquetas"], r["S"]))

with t4:
    if r["estado"] != "si":
        st.warning("No hay S que traer de vuelta: f(x) es «no» (o indeterminado), así que x es «no».")
    else:
        st.markdown("**h:** xᵢ = V si S tiene un vértice con literal xᵢ; F si tiene uno con ¬xᵢ; "
                    "las variables que S no toca quedan en F.")
        tocadas = {abs(r["etiquetas"][v]) for v in r["S"]}
        st.dataframe([{"variable": f"x{i}", "valor": "V" if r["a"][i] else "F",
                       "origen": "de S" if i in tocadas else "libre (cualquiera sirve)"} for i in range(1, n + 1)],
                     hide_index=True)
        elegido = {v // 3: v for v in r["S"]}
        filas = []
        for j, c in enumerate(F):
            valores = [f"{literal(l)}={'V' if r['a'][abs(l)] == (l > 0) else 'F'}" for l in c]
            filas.append({"cláusula": f"C{j + 1}", "literales": "  ".join(valores),
                          "vértice de S": literal(r["etiquetas"][elegido[j]]) if j in elegido else "—",
                          "satisfecha": "✅" if any(r["a"][abs(l)] == (l > 0) for l in c) else "❌"})
        st.dataframe(filas, hide_index=True)
        if r["ok_B"]:
            st.success("verificador_B: h(S) satisface todas las cláusulas.")
        else:
            st.error("verificador_B: FALLA")

with t5:
    st.markdown("El solver no tiene por qué devolver la solución «bonita». Aquí se le piden **otras** soluciones de "
                "la misma f(x) agregando, por cada S ya visto, el corte Σ_{v∈S} xᵥ ≤ |S| − 1, y se aplica h a cada una.")
    cuantas = st.slider("Cuántas soluciones pedir", 1, 20, 5)
    if r["estado"] == "si":
        vistas = []
        for _ in range(cuantas):
            ri = viaje(F, n, tuple(tuple(S) for S in vistas))
            if ri["estado"] != "si":
                st.write(f"No hay más soluciones (status {ri['status']}).")
                break
            vistas.append(ri["S"])
            st.write(f"S{len(vistas)} = {[literal(r['etiquetas'][v]) for v in ri['S']]} → h(S) = "
                     + " ".join(f"x{i}={'V' if ri['a'][i] else 'F'}" for i in range(1, n + 1))
                     + f" → verificador_B: {'✅' if ri['ok_B'] else '❌'}")
    else:
        st.warning("f(x) no tiene soluciones.")

with t6:
    st_rel, x_rel = relajacion_A(r["nv"], r["aristas"], r["k"])
    st.markdown("Mismo programa con xᵥ ∈ [0, 1] en vez de {0, 1}. Poner **todo en ½** cumple cada arista "
                "(½ + ½ ≤ 1) y suma 3m/2 ≥ m: la relajación es factible **siempre**, también cuando x es «no».")
    st.write(f"Relajación: status **{st_rel}** ({'factible' if st_rel == 0 else 'infactible'}) · "
             f"programa entero: **{r['estado']}**")
    if st_rel == 0 and r["estado"] == "no":
        st.error("La relajación dice «sí» a una fórmula insatisfacible: la programación lineal sola no decide 3-SAT.")
    if x_rel is not None:
        fig, ax = plt.subplots(figsize=(min(12, 0.3 * r["nv"] + 2), 2.2))
        ax.bar(range(r["nv"]), x_rel, color="#2980b9")
        ax.set_xlabel("vértice v")
        ax.set_ylabel("x_v")
        ax.set_ylim(0, 1.05)
        st.pyplot(fig)
