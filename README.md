# Evaluaciones de respuestas en español

Con Python 3.10 o superior, ejecuta `python3 run_evals.py` desde esta carpeta. El archivo JSONL contiene 20 casos del [tutorial de AIClases](https://aiclases.com/tutoriales/evals-automaticos-prompts-python). Para regenerarlo, ejecuta `python3 generar_dataset.py`, que sobrescribe el archivo.

El adaptador de ejemplo devuelve respuestas fijas según el identificador. Sirve para probar el evaluador. Las cifras son datos de prueba y las latencias corresponden al simulador. Para medir otro sistema, sustituye `responder_sistema` y envíale solo la pregunta. Conserva los campos answer, abstain y latency_ms.

Prueba a cambiar la respuesta C-01 y observa el detalle de fallos. Un resultado inferior al 85 % global o al 100 % en abstención devuelve código 1.

[Más tutoriales](https://aiclases.com/tutoriales) · [Cuadernos](https://aiclases.com/cuadernos)
