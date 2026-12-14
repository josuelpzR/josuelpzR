"""Conciliación local. Todos los importes se procesan en centavos de MXN."""
import csv
import sqlite3
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def cargar(db, fuente):
    db.execute(f"CREATE TABLE {fuente} (referencia TEXT, centavos INTEGER)")
    with (BASE / f"{fuente}.csv").open(encoding="utf-8-sig", newline="") as archivo:
        for n, fila in enumerate(csv.DictReader(archivo), 2):
            ref = fila["referencia"].strip().upper()
            importe = int(fila["centavos"])
            if not ref or importe <= 0:
                raise ValueError(f"{fuente}, línea {n}: referencia vacía o importe inválido")
            db.execute(f"INSERT INTO {fuente} VALUES (?, ?)", (ref, importe))


def ejecutar():
    db = sqlite3.connect(":memory:")
    try:
        for fuente in ("banco", "interno"):
            cargar(db, fuente)
        cursor = db.execute((BASE / "conciliar.sql").read_text(encoding="utf-8"))
        filas = cursor.fetchall()
        with (BASE / "resultado.csv").open("w", encoding="utf-8", newline="") as salida:
            writer = csv.writer(salida)
            writer.writerow([campo[0] for campo in cursor.description])
            writer.writerows(filas)
        print(dict(Counter(fila[-1] for fila in filas)))
    finally:
        db.close()


if __name__ == "__main__":
    ejecutar()
