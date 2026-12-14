"""Genera las vistas previas para GitHub a partir de resultados de demostración."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
INK, TEAL, RUST, GREY, PALE = "#132f42", "#008475", "#c64a27", "#4d6272", "#e0e8eb"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":11, "text.color":INK,
                     "axes.spines.top":False, "axes.spines.right":False, "axes.spines.left":False,
                     "axes.spines.bottom":False, "axes.axisbelow":True, "xtick.color":GREY,
                     "ytick.color":GREY, "xtick.major.size":0, "ytick.major.size":0})


def frame(num, title, subtitle, metrics):
    fig = plt.figure(figsize=(12,6.4), facecolor="white")
    fig.text(.05,.922,f"JOSUÉ LÓPEZ    /    {num:02d}",weight="bold",size=11,color=TEAL)
    fig.text(.95,.922,"DATOS SIMULADOS",ha="right",size=10,color=GREY)
    fig.text(.05,.82,title,weight="bold",size=23)
    fig.text(.05,.755,subtitle,size=12,color=GREY)
    for i,(k,v) in enumerate(metrics):
        x=.05+.312*i
        fig.text(x,.65,k,size=11,color=GREY)
        fig.text(x,.566,v,size=21,weight="bold")
    return fig


def save(fig, name, note):
    fig.text(.05,.042,note,size=10.5,color=GREY)
    fig.savefig(ROOT/name/"vista.png",dpi=130,metadata={"Software":"Matplotlib"})
    plt.close(fig)


def pagos():
    df=pd.read_csv(ROOT/"conciliacion/resultado.csv")
    d=df[df.estado!="Conciliada"]
    fig=frame(1,"¿Qué cobros requieren revisión?",
              "Dos referencias repetidas cuadran en importe. Revisarlas evita aceptar coincidencias falsas.",
              [("Referencias",str(len(df))),("Por revisar",str(len(d))),
               ("Diferencia absoluta",f"${d.diferencia_ct.abs().sum()/100:,.2f} MXN")])
    ax=fig.add_axes([.09,.157,.86,.305])
    val=d.diferencia_ct/100
    ax.axhline(0,color=GREY,lw=1)
    ax.bar(d.referencia,val,color=[TEAL if y>0 else RUST for y in val],width=.59)
    ax.scatter(d.referencia[val==0],[0]*sum(val==0),s=60,c=INK,zorder=3)
    ax.set_ylim(-450,450)
    ax.set_yticks([-400,-200,0,200,400])
    ax.grid(axis="y",color=PALE)
    ax.set_title("Diferencia por referencia  ·  Banco menos registro interno (MXN)",loc="left",size=12)
    save(fig,"conciliacion","P091–P094  Importe distinto      P095–P096  Solo interno      P097–P098  Solo banco      P099–P100  Repetida")


def tienda():
    a=pd.read_csv(ROOT/"ventas/detalle.csv")
    m=pd.read_csv(ROOT/"ventas/mensual.csv")
    c=a.groupby("categoria").neto_ct.sum().sort_values()/1e8
    fig=frame(2,"Los cascos lideran las ventas en los tres canales",
              "Tienda de ciclismo  ·  Enero de 2024 a diciembre de 2025  ·  Importes después de devoluciones",
              [("Ventas netas",f"${m.neto_mxn.sum()/1e6:.2f} M MXN"),
               ("Pedidos",f"{m.pedidos.sum():,}"),("Tasa de devolución",f"{100*m.devueltos.sum()/m.pedidos.sum():.2f} %")])
    ax=fig.add_axes([.082,.16,.43,.30])
    ax.plot(range(len(m)),m.neto_mxn/1e6,color=TEAL,lw=2.6)
    ax.fill_between(range(len(m)),m.neto_mxn/1e6,alpha=.08,color=TEAL)
    ax.set_ylim(.45,1.85)
    ax.set_xticks([0,6,12,18,23],["Ene 24","Jul","Ene 25","Jul","Dic"])
    ax.grid(axis="y",color=PALE)
    ax.set_title("Ventas al mes  ·  Millones de MXN",loc="left",size=12)
    ax=fig.add_axes([.65,.16,.29,.30])
    ax.barh(c.index,c,color=[INK,INK,INK,TEAL],height=.54)
    ax.set_xticks([])
    for i,v in enumerate(c):
        ax.text(v-.2,i,f"{v:.2f}",color="white",va="center",ha="right",weight="bold")
    ax.set_title("Por categoría  ·  Millones de MXN",loc="left",size=12)
    save(fig,"ventas","La mayor tasa de devolución corresponde a los cascos de Marketplace (8.99 %). Conviene revisar tallaje y descripción.")


def bici():
    d=pd.read_csv(ROOT/"ciclismo/semanas.csv")
    fig=frame(3,"Volumen y velocidad en 16 semanas",
              "Tres salidas semanales con una semana de menor carga en cada bloque de cuatro.",
              [("Distancia",f"{d.km.sum():,.1f} km"),("Velocidad en movimiento",f"{3600*d.km.sum()/d.segundos.sum():.2f} km/h"),
               ("Desnivel positivo",f"{d.ascenso_m.sum():,} m")])
    ax=fig.add_axes([.09,.16,.43,.30])
    ax.bar(np.arange(1,17),d.km,color=[TEAL if i%4!=0 else "#9bcfc5" for i in range(1,17)])
    ax.set_xticks([1,4,8,12,16])
    ax.grid(axis="y",color=PALE)
    ax.set_title("Kilómetros por semana",loc="left",size=12)
    ax=fig.add_axes([.62,.16,.32,.30])
    ax.scatter(d.ascenso_m/d.km,d.kmh,color=INK,s=42)
    ax.grid(color=PALE)
    ax.set_title("Velocidad (km/h) y ascenso (m/km)",loc="left",size=12)
    ax.set_xlabel("Metros de ascenso por kilómetro",size=10)
    save(fig,"ciclismo","Cada punto representa una semana. La velocidad se pondera por tiempo en movimiento y depende también del perfil de la ruta.")


def pronostico():
    d=pd.read_csv(ROOT/"pronostico/validacion.csv")
    a=pd.read_csv(ROOT/"pronostico/metricas.csv")
    na,ml=a.mae_mxn
    fig=frame(4,"Ventas del día siguiente",
              "Cuatro ventanas de 30 días. La referencia semanal utiliza el valor de siete días antes.",
              [("Error medio absoluto · base",f"${na:,.0f} MXN"),("Error medio absoluto · modelo",f"${ml:,.0f} MXN"),
               ("Reducción del error",f"{100*(1-ml/na):.1f} %")])
    ax=fig.add_axes([.092,.16,.86,.30])
    for c,color,label in [("observado",INK,"Ventas simuladas"),("modelo",RUST,"Pronóstico")]:
        ax.plot(d[c]/1000,label=label,lw=1.8,color=color)
    ax.grid(axis="y",color=PALE)
    ax.set_xticks([0,30,60,90,119],["3 sep","3 oct","2 nov","2 dic","31 dic"])
    ax.set_title("Miles de MXN   /   2025",loc="left",size=12)
    ax.legend(loc="lower right",bbox_to_anchor=(1,.974),ncol=2,frameon=False,fontsize=10)
    save(fig,"pronostico","La menor magnitud del error convive con un sesgo a la baja. Los picos de campaña siguen siendo difíciles de anticipar.")


if __name__ == "__main__":
    pagos()
    tienda()
    bici()
    pronostico()
