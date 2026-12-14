"""Servicio de solo lectura para n8n. Opcionalmente clasifica con un modelo local."""
import argparse
import csv
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

DATOS = Path(__file__).resolve().parents[1] / "ventas" / "mensual.csv"
ACCIONES = {
    "volumen": "Comparar los pedidos por canal y revisar el calendario de promociones.",
    "devoluciones": "Revisar la tasa de devoluciones por categoría y canal.",
    "ticket": "Comparar unidades por pedido y descuentos por categoría.",
}


def clasificar(indicadores, modelo):
    body = dict(model=modelo, stream=False, format="json", options={"temperature": 0},
                prompt='Elige qué revisar según los cambios mensuales. Devuelve solo un objeto JSON '
                       'con clave foco y valor volumen, devoluciones o ticket. Datos agregados: '
                       + json.dumps(indicadores))
    req = Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=45) as r:
        foco = json.loads(json.load(r)["response"])["foco"]
    if foco not in ACCIONES:
        raise ValueError("Categoría inválida")
    return foco


def generar(modelo=None, archivo=DATOS):
    with archivo.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    anterior, actual = filas[-2:]
    def indice(mes):
        y, m = map(int, mes.split("-"))
        return y*12 + m
    if indice(actual["mes"]) - indice(anterior["mes"]) != 1:
        raise ValueError("Se necesitan meses consecutivos.")
    def cambio(k):
        base = Decimal(anterior[k])
        return float(round((Decimal(actual[k])/base-1)*100, 2)) if base else None
    def tasa(f):
        return int(f["devueltos"])/int(f["pedidos"])
    datos = {"mes":actual["mes"], "ventas_mxn":float(actual["neto_mxn"]),
             "ventas_pct":cambio("neto_mxn"), "pedidos_pct":cambio("pedidos"),
             "ticket_pct":cambio("ticket_mxn"), "devolucion_pp":round(100*(tasa(actual)-tasa(anterior)),2)}
    foco = "volumen" if abs(datos["pedidos_pct"] or 0) >= abs(datos["ticket_pct"] or 0) else "ticket"
    if datos["devolucion_pp"] >= 1:
        foco = "devoluciones"
    origen = "reglas"
    if modelo:
        try:
            foco = clasificar(datos, modelo)
            origen = "modelo local"
        except (OSError, ValueError, KeyError, TypeError):
            origen = "reglas por fallo del modelo"
    return dict(**datos, origen=origen, foco=foco, accion=ACCIONES[foco])


class Servicio(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/resumen":
            self.send_error(404)
            return
        try:
            payload = json.dumps(generar(self.server.modelo), ensure_ascii=False).encode()
        except (OSError, ArithmeticError, ValueError, KeyError):
            self.send_error(422, "Revisar reporte mensual")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--servir", action="store_true")
    p.add_argument("--modelo", help="Nombre de un modelo instalado en Ollama local")
    args = p.parse_args()
    if args.servir:
        with HTTPServer(("127.0.0.1", 8765), Servicio) as server:
            server.modelo = args.modelo
            print("GET http://127.0.0.1:8765/resumen")
            server.serve_forever()
    else:
        print(json.dumps(generar(args.modelo), ensure_ascii=False, indent=2))
