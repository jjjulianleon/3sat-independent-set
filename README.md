# Proyecto Final CMP-4007: 3-SAT → Independent Set

Julián León y María Emilia Granda. Par 1 del menú: resolver 3-SAT (B) traduciéndolo a
Independent Set (A), que se resuelve con programación entera (`scipy.optimize.milp`), y traer la
respuesta de vuelta. Reducción: Dasgupta, Papadimitriou y Vazirani, *Algorithms*, §8.3.

| Archivo | Qué contiene |
|---|---|
| `independent_set.py` | A: programa entero, `resolver_A`, `verificador_A`, relajación lineal, fuerza bruta |
| `tres_sat.py` | B: generador con semilla, `verificador_B`, fuerza bruta |
| `reduccion.py` | `f`, `h` y `resolver_B(x) = h(resolver_A(f(x)))` |
| `pruebas.py` | Baterías (1.4) y (2.5), y `h` sobre todas las soluciones de `f(x)` |
| `traza.py` | Trazas «sí» y «no» paso a paso; figura en `figuras/` |
| `app.py` | App para la demo en vivo: escriben la instancia nueva, milp la resuelve y el viaje se recorre paso a paso con la misma interfaz de `demo.html` (grafo animado, h, verificadores, otras soluciones, relajación y laboratorio para armar S a mano); «▶ Correr guiada» (o G) avanza solo y muestra en cada paso el código Python que corre; el alto de la demo se ajusta en la barra lateral; además, programa entero y AG |
| `demo.html` | Presentación interactiva paso a paso (abrir en el navegador; flechas ← →, N para notas, F para pantalla completa y C para cambiar entre la versión corta, para exponer, y la completa) |
| `demo_datos.py` | Corre milp y escribe en `demo.html` los resultados que muestra |
| `hito/` | Hito de control del 1 de diciembre |
| `genetico.py` | Extra: algoritmo genético para A, regreso con h y comparación con el máximo exacto de milp (`make ag`) |
| `informe/` | Informe final (`informe.tex` → `informe.pdf` con tectonic) |
| `experimento.py` | Parte 3: viaje por A frente a 3-SAT directo (`tres_sat.resolver_B_directo`) |
| `HIPOTESIS.md` | Hipótesis (3.2), escrita y con commit antes de correr el experimento |

## Reproducir

Un comando crea el entorno (Python 3.12, versiones fijadas en `requirements.txt`) y corre las
baterías, las trazas, el algoritmo genético y los dos experimentos (tarda cerca de 40 minutos):

```bash
make todo
```

Por partes: `make pruebas`, `make trazas`, `make ag`, `make experimento`. Prueba rápida del experimento:
`.venv/bin/python experimento.py --rapido`. Hipótesis H2 (n = 60, varias proporciones m/n): `make proporcion`.

## App interactiva

Local: `.venv/bin/streamlit run app.py` y abrir http://localhost:8501.

Con Docker (no necesita Python instalado):

```bash
docker build -t idavuelta . && docker run --rm -p 8501:8501 idavuelta
```

Para la demo en vivo: en la barra lateral, «Escribir», y pegar la fórmula, una cláusula por línea
(`1 -2 3`) o con paréntesis (`(x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3)`).
