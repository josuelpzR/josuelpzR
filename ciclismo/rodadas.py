"""Resumen de ciclismo. Solo la opción --strava consulta una cuenta real."""
import argparse
import json
import os
import random
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

BASE = Path(__file__).resolve().parent
TIPOS = {"Ride", "GravelRide", "MountainBikeRide", "VirtualRide"}


def ejemplo():
    rng = random.Random(17)
    for semana in range(16):
        for dia, base in [(1, 32), (3, 45), (6, 76)]:
            fecha = date(2025, 8, 11) + timedelta(days=semana*7+dia)
            km = (base + .7*semana + rng.uniform(-6, 6)) * (.68 if semana%4 == 3 else 1)
            desnivel = round(km * rng.uniform(4, 17))
            velocidad = 28.5 - .32 * desnivel/km + semana*.08 + rng.uniform(-1,1)
            yield dict(id=semana*10+dia, sport_type="Ride", distance=round(km*1000),
                       moving_time=round(km*3600/velocidad), total_elevation_gain=desnivel,
                       start_date_local=f"{fecha}T07:00:00Z")


def strava(token):
    # El token se conserva solo en memoria. Se descartan rutas y metadatos.
    for pagina in range(1, 11):
        url = f"https://www.strava.com/api/v3/athlete/activities?per_page=100&page={pagina}"
        req = Request(url, headers={"Authorization": "Bearer " + token})
        with urlopen(req, timeout=20) as r:
            lote = json.load(r)
        if not isinstance(lote, list):
            raise ValueError("Respuesta de actividades inesperada.")
        if not lote:
            return
        yield from lote
    print("Límite de 10 páginas alcanzado. El historial puede ser parcial.")


def transformar(actividades):
    filas, vistos = [], set()
    for a in actividades:
        if a["id"] in vistos or a.get("sport_type", a.get("type")) not in TIPOS:
            continue
        segundos, metros = int(a["moving_time"]), float(a["distance"])
        if segundos <= 0 or metros <= 0:
            continue
        vistos.add(a["id"])
        dia = date.fromisoformat(a["start_date_local"][:10])
        filas.append(dict(fecha=dia.isoformat(), semana=(dia-timedelta(days=dia.weekday())).isoformat(),
                          km=metros/1000, segundos=segundos, ascenso_m=a.get("total_elevation_gain"),
                          kmh=3.6*metros/segundos))
    if not filas:
        raise ValueError("Sin rodadas válidas para analizar.")
    return pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)


def agregar(df):
    semanal = df.groupby("semana").agg(rodadas=("km","size"), km=("km","sum"),
          segundos=("segundos","sum"), ascenso_m=("ascenso_m",lambda s:s.sum(min_count=1)))
    semanal["kmh"] = 3600 * semanal.km / semanal.segundos
    return semanal.reset_index()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--strava", action="store_true", help="Lee STRAVA_ACCESS_TOKEN y guarda en privado/")
    online = p.parse_args().strava
    if online and not os.environ.get("STRAVA_ACCESS_TOKEN"):
        p.error("Se necesita un token de lectura vigente en STRAVA_ACCESS_TOKEN.")
    destino = BASE/"privado" if online else BASE
    destino.mkdir(exist_ok=True)
    df = transformar(strava(os.environ["STRAVA_ACCESS_TOKEN"]) if online else ejemplo())
    resumen = agregar(df)
    df.to_csv(destino/"rodadas.csv", index=False, float_format="%.4f")
    resumen.to_csv(destino/"semanas.csv", index=False, float_format="%.3f")
    print(f"{len(df)} rodadas | {df.km.sum():.1f} km | {3600*df.km.sum()/df.segundos.sum():.2f} km/h")


if __name__ == "__main__":
    main()
