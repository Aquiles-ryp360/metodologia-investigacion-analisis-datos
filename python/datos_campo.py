"""
datos_campo.py — Lee los archivos Excel de campo y los ordena.

Archivos (carpeta datos/excel):
  7_dias_oficial.xlsx   fase Basal  (sistema apagado), 10–16 ago 2026
  3_dias_oficial.xlsx   fase Basal  (sistema apagado), 24–26 ago 2026
  14_dias_oficial.xlsx  fase Activo (sistema encendido), 11–24 set 2026

Protocolo que se ve en los datos:
  * 3 sesiones por día: mañana 05:00, tarde 12:30, noche 20:00.
  * Una lectura cada 5 min durante ~2 h (25 lecturas en Basal, 27 en Activo).
  * Un solo equipo recorre las zonas en orden: P1 (≈40 min) → P2 (≈35 min)
    → P3 (resto de la sesión).

Variables calculadas que traen los archivos (se verifican en verificar_formulas):
  T_radc_int = temperatura radiante media, ISO 7726, convección natural:
      Tr = [ (Tg + 273.15)⁴ + (0.25·10⁸/ε)·(|Tg − Ta|/D)^(1/4)·(Tg − Ta) ]^(1/4) − 273.15
      con D = 0.04 m (globo de 40 mm) y ε = 0.95
  T_op_int   = temperatura operativa = (Ta + Tr)/2
"""
import numpy as np
import pandas as pd
from estilo import DATOS

EXCEL = DATOS / "excel"
VARS = ["T_aire_int", "T_glob_int", "T_radc_int", "T_op_int", "H_rel_int",
        "T_piso_A", "T_piso_B", "T_aire_ext", "T_glob_ext", "H_rel_ext",
        "T_cald_int", "T_tub_sal", "T_tub_ing", "T_piso_AB"]


def temperatura_radiante_media(ta, tg, D=0.04, eps=0.95):
    """ISO 7726, convección natural.
    Tr = [(Tg+273.15)⁴ + (0.25e8/ε)·(|Tg−Ta|/D)^0.25·(Tg−Ta)]^0.25 − 273.15
    """
    ta, tg = np.asarray(ta, float), np.asarray(tg, float)
    dT = tg - ta
    return ((tg + 273.15)**4 + 0.25e8/eps*(np.abs(dT)/D)**0.25*dT)**0.25 - 273.15


def temperatura_operativa(ta, tr):
    """To = (Ta + Tr)/2 (válida con velocidad del aire baja, < 0.2 m/s)."""
    return (np.asarray(ta, float) + np.asarray(tr, float))/2


def lecturas():
    """Todas las lecturas cada 5 min en una sola tabla, con columnas de apoyo."""
    b7 = pd.read_excel(EXCEL / "7_dias_oficial.xlsx").assign(Periodo="Basal 7 d")
    b3 = pd.read_excel(EXCEL / "3_dias_oficial.xlsx").assign(Periodo="Basal 3 d")
    a14 = (pd.read_excel(EXCEL / "14_dias_oficial.xlsx")
           .rename(columns={"FECHAS": "Fecha"}).assign(Periodo="Activo 14 d"))
    d = pd.concat([b7, b3, a14], ignore_index=True)
    # Unificar escritura: "Mañana", "tarde", "noche" -> Mañana / Tarde / Noche
    d["Horario"] = d["Horario"].str.strip().str.lower().map(
        {"mañana": "Mañana", "tarde": "Tarde", "noche": "Noche"})
    d["Fase"] = d["Fase"].str.strip().str.capitalize()
    d["Fecha"] = pd.to_datetime(d["Fecha"]).dt.date
    # Minutos desde el inicio de la sesión (0, 5, 10, ...)
    minutos = d["Hora"].apply(lambda t: t.hour*60 + t.minute)
    d["t_min"] = minutos - minutos.groupby([d["Fecha"], d["Horario"]]).transform("min")
    return d


def bloques(d=None):
    """Promedio por día × horario × zona: la unidad de análisis (ver documento)."""
    d = lecturas() if d is None else d
    cols = [c for c in VARS if c in d.columns]
    g = (d.groupby(["Periodo", "Fase", "Fecha", "Horario", "ZONA"], as_index=False)[cols]
         .mean())
    g["Activo"] = (g["Fase"] == "Activo").astype(int)      # variable indicadora z
    g["Horario"] = pd.Categorical(g["Horario"], ["Mañana", "Tarde", "Noche"])
    return g.sort_values(["Fecha", "Horario", "ZONA"]).reset_index(drop=True)


def verificar_formulas(d=None):
    """Comprueba que T_radc_int y T_op_int salen de las fórmulas de arriba."""
    d = lecturas() if d is None else d
    tr = temperatura_radiante_media(d.T_aire_int, d.T_glob_int)
    to = temperatura_operativa(d.T_aire_int, d.T_radc_int)
    return dict(err_tr=float(np.abs(tr - d.T_radc_int).max()),
                err_to=float(np.abs(to - d.T_op_int).max()))


if __name__ == "__main__":
    d = lecturas()
    print(d.shape)
    print(verificar_formulas(d))
    b = bloques(d)
    print(b.shape, b.groupby("Fase").size().to_dict())
    b.to_csv(DATOS / "piso_radiante_bloques.csv", index=False, float_format="%.4f")
