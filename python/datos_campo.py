"""Carga y prepara los datos de campo del piso radiante (archivos Excel).

Archivos (carpeta datos/excel):
  * 7_dias_oficial.xlsx   fase Basal, 10-16 ago 2026 (sin calefacción)
  * 3_dias_oficial.xlsx   fase Basal, 24-26 ago 2026 (sin calefacción)
  * 14_dias_oficial.xlsx  fase Activo, 11-24 set 2026 (caldero encendido)

Cada día se midió en tres horarios (mañana 05:00-07:10, tarde 12:30-14:40,
noche 20:00-22:10), cada 5 min, recorriendo las zonas P1, P2 y P3.

Las lecturas cada 5 min están autocorrelacionadas (una lectura se parece mucho
a la anterior). Por eso la unidad de análisis es el BLOQUE: el promedio de una
zona en un horario de un día. Así cada observación es aproximadamente
independiente, que es lo que suponen la regresión y el ANOVA (Montgomery,
sec. 3-4 y 10-7).
"""
import pandas as pd
from estilo import DATOS

EXCEL = DATOS / "excel"
VARS = ["T_aire_int", "T_glob_int", "T_radc_int", "T_op_int", "H_rel_int",
        "T_piso_A", "T_piso_B", "T_aire_ext", "T_glob_ext", "H_rel_ext",
        "T_cald_int", "T_tub_sal", "T_tub_ing", "T_piso_AB"]


def lecturas():
    """Todas las lecturas cada 5 min, unidas en una sola tabla."""
    b7 = pd.read_excel(EXCEL / "7_dias_oficial.xlsx").assign(Periodo="Basal 7 d")
    b3 = pd.read_excel(EXCEL / "3_dias_oficial.xlsx").assign(Periodo="Basal 3 d")
    a14 = (pd.read_excel(EXCEL / "14_dias_oficial.xlsx")
           .rename(columns={"FECHAS": "Fecha"}).assign(Periodo="Activo 14 d"))
    d = pd.concat([b7, b3, a14], ignore_index=True)
    d["Horario"] = d["Horario"].str.strip().str.lower().map(
        {"mañana": "Mañana", "tarde": "Tarde", "noche": "Noche"})
    d["Fase"] = d["Fase"].str.strip().str.capitalize()
    d["Fecha"] = pd.to_datetime(d["Fecha"]).dt.date
    return d


def bloques(d=None):
    """Promedio por día x horario x zona (unidad de análisis)."""
    d = lecturas() if d is None else d
    cols = [c for c in VARS if c in d.columns]
    g = (d.groupby(["Periodo", "Fase", "Fecha", "Horario", "ZONA"], as_index=False)[cols]
         .mean())
    g["Activo"] = (g["Fase"] == "Activo").astype(int)
    g["Horario"] = pd.Categorical(g["Horario"], ["Mañana", "Tarde", "Noche"])
    return g.sort_values(["Fecha", "Horario", "ZONA"]).reset_index(drop=True)


if __name__ == "__main__":
    d = lecturas()
    print(d.shape)
    print(d.groupby(["Periodo", "Horario", "ZONA"]).size().unstack())
    b = bloques(d)
    print(b.shape)
    print(b.groupby(["Fase"]).size())
    b.to_csv(DATOS / "piso_radiante_bloques.csv", index=False, float_format="%.4f")
