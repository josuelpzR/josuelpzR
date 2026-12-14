"""Construye proyectos PBIP portátiles desde los CSV de demostración."""
import csv
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
DEF = "item/report/definition/"
DEC = "#,0.00"
NUM = "#,0"
PCT = "0.00%"
CASOS = {
    "conciliacion": ("Pagos", "resultado", ["referencia","estado"], [],
        [("Referencias","COUNTROWS(Pagos)",NUM),
         ("Pendientes",'COALESCE(CALCULATE([Referencias], KEEPFILTERS(Pagos[estado] <> "Conciliada")),0)',NUM),
         ("Tasa conciliada","DIVIDE([Referencias]-[Pendientes],[Referencias])",PCT),
         ("Diferencia absoluta MXN","SUMX(Pagos, ABS(Pagos[diferencia_ct]))/100",DEC),
         ("Saldo MXN","SUM(Pagos[diferencia_ct])/100",DEC)],
        [("barChart","estado","Referencias"),("barChart","estado","Diferencia absoluta MXN")],
        ["referencia","estado","depositos","registros","Saldo MXN","Diferencia absoluta MXN"]),
    "ventas": ("Tienda", "detalle", ["mes","canal","categoria"], [],
        [("Ventas MXN","SUM(Tienda[neto_ct])/100",DEC),("Ordenes","SUM(Tienda[pedidos])",NUM),
         ("Tasa de devolucion","DIVIDE(SUM(Tienda[devoluciones]),[Ordenes])",PCT),
         ("Ticket MXN","DIVIDE([Ventas MXN],[Ordenes]-SUM(Tienda[devoluciones]))",DEC),
         ("Margen","DIVIDE(SUM(Tienda[margen_ct]),SUM(Tienda[neto_ct]))",PCT)],
        [("lineChart","mes","Ventas MXN"),("barChart","categoria","Ventas MXN")],
        ["canal","categoria","Ventas MXN","Ordenes","Tasa de devolucion","Ticket MXN","Margen"]),
    "ciclismo": ("Rodadas", "rodadas", ["fecha","semana"], ["km","kmh","ascenso_m"],
        [("Distancia km","SUM(Rodadas[km])",DEC),
         ("Velocidad km por h","DIVIDE(3600*SUM(Rodadas[km]),SUM(Rodadas[segundos]))",DEC),
         ("Desnivel m","SUM(Rodadas[ascenso_m])",NUM),
         ("Horas","SUM(Rodadas[segundos])/3600",DEC),
         ("Salidas","COUNTROWS(Rodadas)",NUM)],
        [("clusteredColumnChart","semana","Distancia km"),("lineChart","semana","Velocidad km por h")],
        ["semana","Salidas","Distancia km","Horas","Desnivel m","Velocidad km por h"])
}


def write(p, obj, schema=None):
    if schema:
        obj = {"$schema": SCHEMA + schema + "/schema.json", **obj}
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def ident(key):
    return hashlib.sha256(key.encode()).hexdigest()[:20]


def build(folder, name, source, texts, decimals, measures, plots, fields):
    root = BASE/folder/"powerbi"
    rpt = root/(name+".Report")
    sm = root/(name+".SemanticModel")
    write(root/(name+".pbip"), dict(version="1.0",artifacts=[{"report":{"path":rpt.name}}],
          settings={"enableAutoRecovery":True}), "pbip/pbipProperties/1.0.0")
    write(sm/"definition.pbism", dict(version="1.0"), "item/semanticModel/definitionProperties/1.0.0")
    write(rpt/"definition.pbir", dict(version="4.0",datasetReference={"byPath":{"path":"../"+sm.name}}),
          "item/report/definitionProperties/2.0.0")
    with (BASE/folder/(source+".csv")).open(encoding="utf-8-sig",newline="") as f:
        reader = csv.reader(f)
        cols = next(reader)
        rows = list(reader)
    def tipo(c):
        return "string" if c in texts else "double" if c in decimals else "int64"
    def literal(c, value):
        if not value:
            return "null"
        if c in texts:
            return '"' + value.replace('#', '#(#)').replace('"','""') + '"'
        return str(float(value) if c in decimals else int(value))
    # El proyecto se puede abrir sin rutas absolutas. Los valores son de demostración.
    headers = ", ".join('"'+c+'"' for c in cols)
    m_types = {"string":"type text","int64":"Int64.Type","double":"type number"}
    casts = ", ".join('{"'+c+'", '+m_types[tipo(c)]+'}' for c in cols)
    values = ["        {"+", ".join(literal(c,v) for c,v in zip(cols,row))+"}" for row in rows]
    expr = ["let", "    Base = #table({"+headers+"}, {"] + [
        line+("," if i<len(values)-1 else "") for i,line in enumerate(values)
    ] + ["    }),","    Tipos = Table.TransformColumnTypes(Base, {"+casts+'}, "en-US")',"in","    Tipos"]
    table = dict(name=name, columns=[dict(name=c,dataType=tipo(c),sourceColumn=c,summarizeBy="none")
                                    for c in cols],
                 partitions=[dict(name=name,mode="import",source=dict(type="m",expression=expr))],
                 measures=[dict(name=k,expression=e,formatString=fmt) for k,e,fmt in measures])
    write(sm/"model.bim",dict(name=name,compatibilityLevel=1600,
          model=dict(culture="es-MX",defaultPowerBIDataSourceVersion="powerBI_V3",
                     sourceQueryCulture="en-US",tables=[table])))
    definition = rpt/"definition"
    write(definition/"version.json",dict(version="2.0.0"),DEF+"versionMetadata/1.0.0")
    write(definition/"report.json",dict(themeCollection={"baseTheme":{
        "name":"CY24SU06","reportVersionAtImport":"5.55","type":"SharedResources"}}),
        DEF+"report/2.1.0")
    page = ident(name)
    path = definition/"pages"/page
    write(path.parent/"pages.json",dict(pageOrder=[page],activePageName=page),DEF+"pagesMetadata/1.0.0")
    write(path/"page.json",dict(name=page,displayName=name+" · Datos simulados",
          displayOption="FitToPage",width=1280,height=720),DEF+"page/2.0.0")

    def field(c):
        k = "Column" if c in cols else "Measure"
        assert c in cols or c in [x[0] for x in measures]
        return {k:dict(Expression={"SourceRef":{"Entity":name}},Property=c)}

    def visual(i,kind,xywh,roles,sort=None):
        uid = ident(name+str(i))
        x,y,w,h=xywh
        query = {"queryState":{role:{"projections":[dict(field=field(c),queryRef=name+"."+c,
                  nativeQueryRef=c) for c in cs]} for role,cs in roles.items()}}
        if sort:
            query["sortDefinition"]={"sort":[dict(field=field(sort),direction="Ascending")]}
        obj = dict(name=uid,position=dict(x=x,y=y,width=w,height=h,z=100*i,tabOrder=i),
                   visual=dict(visualType=kind,query=query,drillFilterOtherVisuals=True))
        write(path/"visuals"/uid/"visual.json", obj,DEF+"visualContainer/2.4.0")
    for i,(k,_,_) in enumerate(measures[:3]):
        visual(i,"card",(16+420*i,12,406,132),{"Values":[k]})
    for i,(kind,c,m) in enumerate(plots):
        visual(i+3,kind,(16+630*i,154,616,300),{"Category":[c],"Y":[m]},c)
    visual(5,"tableEx",(16,464,1246,244),{"Values":fields},fields[0])


if __name__ == "__main__":
    for folder, specs in CASOS.items():
        build(folder,*specs)
