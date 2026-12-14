"""Genera una tienda ficticia de accesorios de ciclismo y ejecuta las vistas SQL."""
import csv
import math
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
PRODUCTOS = {"Luces": (420, 235), "Cascos": (1250, 780),
             "Guantes": (345, 190), "Bolsas": (690, 355)}


def pedidos(seed=935):
    rng = random.Random(seed)
    inicio = date(2024, 1, 1)
    identificador = 0
    for i in range((date(2026, 1, 1) - inicio).days):
        d = inicio + timedelta(days=i)
        ciclo = 1 + .17 * math.cos(2 * math.pi * (d.month-11) / 12)
        volumen = (40 + i * .022) * ciclo * (1.45 if d.weekday() >= 5 else 1)
        if d.month == 11 and 15 <= d.day <= 21:
            volumen *= 1.6
        for _ in range(max(1, round(rng.gauss(volumen, 6)))):
            identificador += 1
            canal = rng.choices(["Web", "Marketplace", "App"], [5, 3, 2])[0]
            categoria = rng.choices(list(PRODUCTOS), [30, 18, 32, 20])[0]
            precio, costo = PRODUCTOS[categoria]
            unidades = rng.choices([1, 2, 3], [79, 16, 5])[0]
            pct = rng.choice([85, 90, 100, 100, 100])
            riesgo = .035 + .04*(categoria == "Cascos") + .022*(canal == "Marketplace")
            yield (identificador, d.isoformat(), rng.randint(1, 12000), canal,
                   categoria, unidades, precio * unidades * pct,
                   costo * unidades * 100, int(rng.random() < riesgo))


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript((BASE / "tienda.sql").read_text(encoding="utf-8"))
        db.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?,?,?,?,?)", pedidos())
        for tabla in ("diario", "detalle", "mensual", "ranking"):
            cur = db.execute(f"SELECT * FROM {tabla}" + (" ORDER BY mes,canal,categoria" if tabla=="detalle" else ""))
            with (BASE / f"{tabla}.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow([col[0] for col in cur.description])
                w.writerows(cur)
        print(db.execute("SELECT COUNT(*), SUM(neto_ct)/100., SUM(devuelto) FROM operaciones").fetchone())
    finally:
        db.close()


if __name__ == "__main__":
    main()
