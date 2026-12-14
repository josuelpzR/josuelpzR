"""Prueba de regresión para los dos CSV de ejemplo."""
import csv
from collections import Counter
from conciliar import BASE, ejecutar

ejecutar()
with (BASE / "resultado.csv").open(encoding="utf-8") as archivo:
    filas = list(csv.DictReader(archivo))
assert len(filas) == len({f["referencia"] for f in filas}) == 100
assert Counter(f["estado"] for f in filas) == {
    "Conciliada": 90, "Importe distinto": 4, "Repetida": 2,
    "Solo banco": 2, "Solo interno": 2}
assert all(int(f["diferencia_ct"]) == 0 for f in filas[-2:])
assert sum(abs(int(f["diferencia_ct"])) for f in filas[90:94]) == 10000
print("Prueba superada")
