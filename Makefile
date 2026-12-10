PY = .venv/bin/python

# Un comando para reproducir todo: make todo
todo: pruebas trazas ag experimento

.venv:
	python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt

pruebas: .venv
	$(PY) pruebas.py

trazas: .venv
	$(PY) traza.py

experimento: .venv
	$(PY) experimento.py

ag: .venv
	$(PY) genetico.py

demo: .venv
	$(PY) demo_datos.py && open demo.html

app: .venv
	.venv/bin/streamlit run app.py

.PHONY: todo pruebas trazas ag experimento demo app
