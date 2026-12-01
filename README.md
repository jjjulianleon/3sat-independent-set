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
| `hito/` | Hito de control del 1 de diciembre |

## Reproducir

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pruebas.py && .venv/bin/python traza.py
```

Python 3.12, versiones fijadas en `requirements.txt`.
