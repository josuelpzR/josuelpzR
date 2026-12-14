"""Prueba integral de los ejemplos públicos. No se necesitan cuentas ni tokens."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np
import pandas as pd

from ciclismo.rodadas import agregar, ejemplo, transformar
from pronostico.estimar import atributos
from reportes import resumen

ROOT = Path(__file__).resolve().parent


def ejecutar(script):
    subprocess.run([sys.executable, "-B", script], cwd=ROOT, check=True)


def leer(ruta):
    return pd.read_csv(ROOT/ruta)


def probar_ventas():
    ejecutar("ventas/analizar.py")
    d = leer("ventas/detalle.csv")
    m = leer("ventas/mensual.csv")
    assert len(m) == 24 and len(d) == 288 and d.pedidos.sum() == 40392
    assert d.devoluciones.sum() == 1976
    assert (d.neto_ct <= d.bruto_ct).all()
    assert round(leer("ventas/diario.csv").neto_mxn.sum()*100) == d.neto_ct.sum()
    assert np.allclose(d.groupby("mes").neto_ct.sum().values/100, m.neto_mxn)
    r = leer("ventas/ranking.csv")
    assert list(r[r.posicion==1].categoria) == ["Cascos"]*3


def probar_prediccion():
    ejecutar("pronostico/estimar.py")
    y = leer("ventas/diario.csv")
    y.index = pd.to_datetime(y.fecha)
    serie = y.neto_mxn
    cambio = serie.copy()
    cambio.iloc[-30:] *= 2
    pd.testing.assert_frame_equal(atributos(serie).iloc[:-29], atributos(cambio).iloc[:-29])
    v = leer("pronostico/validacion.csv")
    assert len(v)==120 and v.fecha.is_unique and v.corte.nunique()==4
    assert (v.fecha>v.corte).all() and np.isfinite(v.modelo).all()
    assert np.allclose(v.semanal,serie.shift(7).tail(120))
    assert np.allclose(leer("pronostico/metricas.csv").mae_mxn,
                       [(v.observado-v[col]).abs().mean() for col in ("semanal","modelo")],atol=.02)


def probar_bici():
    ejecutar("ciclismo/rodadas.py")
    lote = list(ejemplo())
    muestra = lote + [lote[0], dict(lote[0], id=501, sport_type="Run"),
                      dict(lote[0], id=502, moving_time=0)]
    df = transformar(muestra)
    s = agregar(df)
    assert len(df)==48 and len(s)==16
    assert np.isclose(s.km.sum(),df.km.sum())
    assert np.isclose(np.average(s.kmh,weights=s.segundos),df.km.sum()*3600/df.segundos.sum())


def probar_reporte():
    datos = resumen.generar()
    assert datos==json.loads((ROOT/"reportes/ejemplo.json").read_text(encoding="utf-8"))
    with patch.object(resumen,"clasificar",side_effect=TimeoutError):
        assert resumen.generar("prueba")["origen"]=="reglas por fallo del modelo"
    with patch.object(resumen,"clasificar",return_value="ticket"):
        assert resumen.generar("prueba")["accion"]==resumen.ACCIONES["ticket"]
    flujo = json.loads((ROOT/"reportes/cierre.json").read_text(encoding="utf-8"))
    nodos = {n["name"] for n in flujo["nodes"]}
    assert len(nodos)==4 and not flujo["active"]
    for inicio, bloques in flujo["connections"].items():
        assert inicio in nodos
        for rama in bloques["main"]:
            assert all(destino["node"] in nodos for destino in rama)


def probar_bi():
    ejecutar("powerbi.py")
    rutas = list(ROOT.glob("*/powerbi/*.pbip"))
    assert len(rutas)==3
    def cargar(p):
        return json.loads(p.read_text(encoding="utf-8"))
    for pbip in rutas:
        informe = pbip.parent/cargar(pbip)["artifacts"][0]["report"]["path"]
        modelo = informe/cargar(informe/"definition.pbir")["datasetReference"]["byPath"]["path"]
        tabla = cargar(modelo/"model.bim")["model"]["tables"][0]
        campos = {tabla["name"]+"."+x["name"] for x in tabla["columns"]+tabla["measures"]}
        paginas = informe/"definition/pages"
        pagina = paginas/cargar(paginas/"pages.json")["activePageName"]
        visuales = list(pagina.glob("visuals/*/visual.json"))
        assert len(visuales)==6 and cargar(pagina/"page.json")["name"]==pagina.name
        for v in visuales:
            roles = cargar(v)["visual"]["query"]["queryState"]
            for rol in roles.values():
                assert all(p["queryRef"] in campos for p in rol["projections"])


def probar_documentos():
    for f in ROOT.rglob("*.md"):
        for enlace in re.findall(r'\]\(([^)]*)\)',f.read_text(encoding="utf-8")):
            if not enlace.startswith(("http://","https://","#")):
                assert (f.parent/enlace).exists(), (f,enlace)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Ejecutar sin -O para habilitar las comprobaciones.")
    ejecutar("conciliacion/prueba.py")
    probar_ventas()
    probar_prediccion()
    probar_bici()
    probar_reporte()
    probar_bi()
    ejecutar("graficas.py")
    probar_documentos()
    print("Pruebas locales completadas.")
