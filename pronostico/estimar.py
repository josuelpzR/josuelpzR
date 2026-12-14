"""Pronóstico a un día con validación temporal y una referencia semanal."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

BASE = Path(__file__).resolve().parent


def atributos(y):
    if y.empty or y.isna().any() or y.index.has_duplicates:
        raise ValueError("Se necesita una observación por día sin nulos.")
    if not y.index.equals(pd.date_range(y.index.min(), y.index.max(), freq="D")):
        raise ValueError("Faltan fechas o los datos no están en orden.")
    x = pd.DataFrame(index=y.index)
    x["dia_semana"] = y.index.dayofweek
    x["mes"] = y.index.month
    x["campana"] = ((y.index.month == 11) & (y.index.day >= 15) & (y.index.day <= 21)).astype(int)
    for k in (1, 7, 14, 21, 28):
        x[f"rezago_{k}"] = y.shift(k)
    x["media_28"] = y.shift(1).rolling(28).mean()
    x["mismo_dia"] = x[["rezago_7", "rezago_14", "rezago_21", "rezago_28"]].mean(axis=1)
    return x


def modelo():
    return HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=9,
                                         learning_rate=.065, l2_regularization=1,
                                         early_stopping=False, random_state=19)


def evaluar(y):
    x = atributos(y).dropna()
    if len(x) < 365 + 120:
        raise ValueError("Historial insuficiente para el esquema de validación.")
    ventanas = []
    # Cuatro cortes móviles. Se observan las ventas al acabar cada día.
    for start in range(len(x)-120, len(x), 30):
        train, test = x.iloc[:start], x.iloc[start:start+30]
        m = modelo().fit(train, y.loc[train.index])
        ventanas.append(pd.DataFrame({
            "observado": y.loc[test.index], "semanal": test.rezago_7,
            "modelo": np.maximum(m.predict(test), 0), "corte": train.index.max().date()
        }))
    return pd.concat(ventanas)


def main():
    y = pd.read_csv(BASE.parent/"ventas/diario.csv", parse_dates=["fecha"], index_col="fecha").neto_mxn
    resultados = evaluar(y)
    resultados.to_csv(BASE/"validacion.csv", float_format="%.2f")
    metricas = []
    for nombre in ("semanal", "modelo"):
        error = resultados[nombre] - resultados.observado
        metricas.append(dict(metodo=nombre, mae_mxn=mean_absolute_error(resultados.observado, resultados[nombre]),
                             wape_pct=100*error.abs().sum()/resultados.observado.sum(),
                             sesgo_mxn=error.mean()))
    tabla = pd.DataFrame(metricas).round(2)
    tabla.to_csv(BASE/"metricas.csv", index=False)
    print(tabla)
    # El marcador de mañana solo sirve para construir atributos desplazados.
    manana = y.index[-1] + pd.Timedelta(days=1)
    x = atributos(pd.concat([y, pd.Series([0.], index=[manana])])).dropna()
    model = modelo().fit(x.iloc[:-1], y.loc[x.index[:-1]])
    pred = max(0, model.predict(x.iloc[[-1]])[0])
    pd.DataFrame([{"fecha":manana.date(), "modelo_mxn":round(pred,2),
                   "semanal_mxn":x.rezago_7.iloc[-1]}]).to_csv(BASE/"siguiente_dia.csv",index=False)


if __name__ == "__main__":
    main()
