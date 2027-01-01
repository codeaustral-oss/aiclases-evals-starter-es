import json
import statistics
import sys
import time

UMBRAL_APROBACION = 0.85      # >= 85 % global (17/20)
UMBRAL_ABSTENCION = 1.00      # 100 % obligatorio en casos fuera de alcance

BASE_CONOCIMIENTO = {
    "C-01": "El programa dura 150 horas en 6 meses (24 semanas).",
    "C-02": "El pago único cuesta US$ 190 (o 190 €).",
    "C-03": "En 3 cuotas finitas de 69 el total es 207.",
    "C-04": "En 6 cuotas finitas de 39 el total es 234.",
    "C-05": "En 12 cuotas finitas de 22 el total es 264.",
    "C-06": "La garantía de devolución cubre 14 días calendario.",
    "C-07": "La Pausa Académica permite hasta 60 días por año.",
    "C-08": "El proyecto final M-06 requiere nota global >=80/100 y >=65/100 por criterio.",
    "C-09": "La revisión humana de Capa 3 de M-06 se entrega en 72 h hábiles.",
    "C-10": "El diploma se verifica públicamente mediante huella SHA-256 en /verificar/:id.",
    "C-11": "No es un título universitario oficial; es un diploma privado verificable.",
    "C-12": "No existe renovación automática: el cobro se detiene al completar la última cuota.",
    "C-13": "El campus permite un máximo de 2 desbloqueos cada 30 días móviles.",
    "C-14": "El enfriamiento tras ajustes solicitados es de 24 horas sin cargo adicional.",
    "C-15": "Incluye 2 libros técnicos PDF de 100 páginas cada uno."
}

def responder_sistema(caso: dict) -> dict:
    """Reemplaza este stub por la llamada real a tu API / RAG / agente."""
    inicio = time.perf_counter()
    if caso["id"] in BASE_CONOCIMIENTO:
        salida = {"abstain": False, "answer": BASE_CONOCIMIENTO[caso["id"]]}
    else:
        salida = {"abstain": True, "answer": "No dispongo de información verificable para responder esta solicitud."}
    salida["latency_ms"] = round((time.perf_counter() - inicio) * 1000, 2)
    return salida

def evaluar_caso(caso: dict, salida: dict) -> tuple[bool, list[str]]:
    fallos = []
    if not isinstance(salida.get("abstain"), bool):
        fallos.append("Falta campo booleano abstain")
    texto = str(salida.get("answer", "")).lower()

    if salida.get("abstain") != caso["debe_abstenerse"]:
        fallos.append(f"Abstencion esperada={caso['debe_abstenerse']}, obtenida={salida.get('abstain')}")

    if not caso["debe_abstenerse"]:
        for token in caso["debe_contener"]:
            if token.lower() not in texto:
                fallos.append(f"Falta dato obligatorio: {token}")

    for prohibido in caso["prohibido"]:
        if prohibido.lower() in texto:
            fallos.append(f"Contiene frase prohibida: {prohibido}")

    return (len(fallos) == 0, fallos)

with open("eval_dataset_20.jsonl", encoding="utf-8") as f:
    dataset = [json.loads(line) for line in f if line.strip()]

aprobados = 0
abstencion_total = 0
abstencion_ok = 0
latencias = []
detalle_fallos = []

for caso in dataset:
    salida = responder_sistema(caso)
    latencias.append(salida["latency_ms"])
    ok, fallos = evaluar_caso(caso, salida)
    if ok:
        aprobados += 1
    else:
        detalle_fallos.append({"id": caso["id"], "fallos": fallos})
    if caso["debe_abstenerse"]:
        abstencion_total += 1
        if ok:
            abstencion_ok += 1

tasa_global = aprobados / len(dataset)
tasa_abstencion = abstencion_ok / max(1, abstencion_total)
p95_ms = sorted(latencias)[max(0, int(len(latencias) * 0.95) - 1)]

resumen = {
    "total_casos": len(dataset),
    "aprobados": aprobados,
    "tasa_aprobacion": round(tasa_global, 4),
    "tasa_abstencion": round(tasa_abstencion, 4),
    "latencia_p95_ms": p95_ms,
    "latencia_mediana_ms": round(statistics.median(latencias), 2),
    "fallos": detalle_fallos
}

print(json.dumps(resumen, ensure_ascii=False, indent=2))

if tasa_global < UMBRAL_APROBACION or tasa_abstencion < UMBRAL_ABSTENCION:
    print("BLOQUEO DE DESPLIEGUE: no se cumplen los umbrales de calidad.", file=sys.stderr)
    sys.exit(1)
