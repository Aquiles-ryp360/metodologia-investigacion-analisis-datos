"""
analisis_datos.py — Genera los capítulos 2 a 6 del documento (datos de campo).

  cap. 2  Planteamiento: cómo se recolectaron los datos      -> plantillas/recoleccion.tex
  cap. 3  Comportamiento de los datos                         -> plantillas/comportamiento.tex
  cap. 4  Regresión lineal paso a paso (a mano y con software)-> plantillas/regresion.tex
  cap. 5  ANOVA paso a paso                                   -> plantillas/anova.tex
  cap. 6  Conclusiones                                        -> plantillas/conclusiones.tex

Los números se guardan en un diccionario `ctx` y se insertan en las plantillas
(marcadores @@clave@@). Así el texto y los cálculos nunca se contradicen.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.stattools import durbin_watson

from estilo import AZUL, NARANJA, GRIS, VERDE, ROJO, guardar
from regresion import Regresion, regresion_simple_a_mano, suma_cuadrados_extra, anova_un_factor
from datos_campo import lecturas, bloques, temperatura_radiante_media, verificar_formulas
from tex import f, p, matriz, vector, tabla_anova_reg, tabla_coef, render

COL = {"Basal": GRIS, "Activo": ROJO}
HOR = ["Mañana", "Tarde", "Noche"]
ZCOL = {"P1": "#cfe0f1", "P2": "#f6dcc0", "P3": "#d4ecd9"}


def tabla_anova_sm(tab, nombres, d=3):
    """Convierte una tabla anova_lm de statsmodels en tabla LaTeX."""
    filas = []
    for idx, row in tab.iterrows():
        F = "" if pd.isna(row.get("F", np.nan)) else f(row["F"], 2)
        P = "" if pd.isna(row.get("PR(>F)", np.nan)) else p(row["PR(>F)"])
        filas.append(rf"{nombres.get(idx, idx)} & {f(row['sum_sq'], d)} & {int(row['df'])} & "
                     rf"{f(row['sum_sq']/row['df'], d)} & {F} & {P}\\")
    filas.append(r"\midrule" + "\n" + rf"Total & {f(tab['sum_sq'].sum(), d)} & {int(tab['df'].sum())} & & & \\")
    return (r"\begin{tabular}{lrrrrr}\toprule" + "\n"
            r"Fuente de variación & Suma de cuadrados & g.l. & Cuadrado medio & $F_0$ & Valor $P$\\ \midrule" + "\n"
            + "\n".join(filas) + "\n" + r"\bottomrule\end{tabular}")


def ic(a, b, d=2):
    return f"[{f(a, d)};\\ {f(b, d)}]"


# ============================================================================
ETC = {"E1": GRIS, "E2": AZUL, "E3": ROJO}
ETN = {"E1": "E1: sin aislante ni piso", "E2": "E2: con aislante, sin piso", "E3": "E3: con aislante y piso"}
ETAPAS = ["E1", "E2", "E3"]


def recoleccion(d, b, ctx):
    d0 = lecturas(misma_ventana=False)            # archivos completos
    ctx["nLectOrig"] = len(d0)
    ctx["nLect"] = len(d)
    ctx["nQuitadas"] = len(d0) - len(d)
    for e in ETAPAS:
        x, x0 = d[d.Etapa == e], d0[d0.Etapa == e]
        ses = x.groupby(["Fecha", "Horario"])
        ctx[f"n{e}"] = len(x); ctx[f"n0{e}"] = len(x0)
        ctx[f"dias{e}"] = x.Fecha.nunique(); ctx[f"ses{e}"] = ses.ngroups
        ctx[f"bl{e}"] = int((b.Etapa == e).sum())
        ctx[f"lps{e}"] = int(ses.size().iloc[0]); ctx[f"lps0{e}"] = int(x0.groupby(["Fecha", "Horario"]).size().iloc[0])
    z = d.groupby(["Fecha", "Horario", "ZONA"]).size().groupby("ZONA").first()
    ctx["z1"], ctx["z2"], ctx["z3"] = int(z["P1"]), int(z["P2"]), int(z["P3"])
    for fase in ["Basal", "Activo"]:
        k = fase[0]
        ctx[f"bl{k}"] = int((b.Fase == fase).sum()); ctx[f"dias{k}"] = d[d.Fase == fase].Fecha.nunique()
        ctx[f"ses{k}"] = d[d.Fase == fase].groupby(["Fecha", "Horario"]).ngroups
    ctx["nBloq"] = len(b); ctx["nSes"] = ctx["sesB"] + ctx["sesA"]

    # ---- verificación de fórmulas con el primer registro
    r0 = d.iloc[0]
    ta, tg = r0.T_aire_int, r0.T_glob_int
    dT = tg - ta; T4 = (tg + 273.15)**4; raiz = (abs(dT)/0.04)**0.25; K = 0.25e8/0.95
    termino = K*raiz*dT; tr = (T4 + termino)**0.25 - 273.15
    ctx.update(eTa=f(ta, 1), eTg=f(tg, 1), edT=f(dT, 1), eTgK=f(tg + 273.15, 2), eT4=f(T4, 0),
               eRaiz=f(raiz, 4), eQ=f(abs(dT)/0.04, 2), eK=f(K, 0), eTerm=f(termino, 0),
               eSuma=f(T4 + termino, 0), eTrK=f(tr + 273.15, 3), eTr=f(tr, 3),
               eTrArch=f(r0.T_radc_int, 3), eTo=f((ta + tr)/2, 3), eToArch=f(r0.T_op_int, 3),
               eFecha=str(r0.Fecha), eHora=str(r0.Hora)[:5])
    v = verificar_formulas(d0)
    ctx["errTr"] = f"{v['err_tr']:.0e}".replace("e-", r"\times10^{-") + "}"
    ctx["errTo"] = f(v["err_to"], 1)

    # ---- instrumento TM-288: cómo se obtiene la radiación, supuestos, rangos e incertidumbre
    # El TM-288 (Tenmars) mide T_a, T_g (globo negro de plástico de 40 mm) y HR; no mide radiación ni viento.
    D, eps = 0.04, 0.95
    def tr_forzada(ta, tg, vel):            # ISO 7726, convección forzada
        return ((tg + 273.15)**4 + 1.1e8*vel**0.6/(eps*D**0.4)*(tg - ta))**0.25 - 273.15
    def tr_natural(ta, tg):                 # ISO 7726, convección natural (la que usan los archivos)
        dT_ = tg - ta
        return ((tg + 273.15)**4 + 0.25e8/eps*(np.abs(dT_)/D)**0.25*dT_)**0.25 - 273.15
    ta_, tg_ = d.T_aire_int, d.T_glob_int
    dTg = (tg_ - ta_).abs()
    hn = 1.4*(dTg.median()/D)**0.25                         # coef. de convección natural (mediana)
    ctx["iVlim"] = f((hn*D**0.4/6.3)**(1/0.6), 2)            # velocidad a la que la forzada iguala a la natural
    ctx["iTrNat"] = f(d.T_radc_int.mean(), 1)
    ctx["iTr10"] = f(tr_forzada(ta_, tg_, 0.10).mean(), 1)
    ctx["iTr20"] = f(tr_forzada(ta_, tg_, 0.20).mean(), 1)
    ctx["iTo10"] = f(((ta_ + tr_forzada(ta_, tg_, 0.10))/2).mean(), 1)
    ctx["iTo20"] = f(((ta_ + tr_forzada(ta_, tg_, 0.20))/2).mean(), 1)
    ctx["iToNat"] = f(d.T_op_int.mean(), 1)
    # propagación de las tolerancias del manual (T_g ±0.6 °C, T_a ±0.8 °C) en el punto mediano
    tam, tgm, h_ = ta_.median(), tg_.median(), 1e-4
    dg = (tr_natural(tam, tgm + h_) - tr_natural(tam, tgm))/h_
    da = (tr_natural(tam + h_, tgm) - tr_natural(tam, tgm))/h_
    ctx.update(iDg=f(dg, 1), iDa=f(da, 1), iUtr=f(np.hypot(dg*0.6, da*0.8), 1),
               iUto=f(np.hypot((1 + da)/2*0.8, dg/2*0.6), 1), iTam=f(tam, 1), iTgm=f(tgm, 1))
    # rangos del manual: T_a 0–50 °C, T_g 0–80 °C, tolerancia válida solo entre 15 y 40 °C; HR 20–80 % (±5 %)
    pct = lambda m_: f(100*m_.mean(), 1)
    ctx.update(iExtNeg=pct(d.T_aire_ext < 0), iExtMin=f(d.T_aire_ext.min(), 1),
               iGexNeg=pct(d.T_glob_ext < 0), iGexMin=f(d.T_glob_ext.min(), 1),
               iIntTol=pct(d.T_aire_int.between(15, 40)), iExtTol=pct(d.T_aire_ext.between(15, 40)),
               iGloTol=pct(d.T_glob_int.between(15, 40)),
               iHRfuera=pct((d.H_rel_ext < 20) | (d.H_rel_ext > 80)),
               iHRmin=f(d.H_rel_ext.min(), 1), iHRmax=f(d.H_rel_ext.max(), 1),
               iPisoBmin=f(d.T_piso_B.min(), 1))
    # "irradiancia" radiante media: sigma·T_r^4 (misma información que T_r, en W/m²)
    E_ = 5.670374e-8*(d.T_radc_int + 273.15)**4
    ctx.update(iEbas=f(E_[d.Fase == "Basal"].mean(), 0), iEact=f(E_[d.Fase == "Activo"].mean(), 0))
    # globo exterior: diferencia con el aire en la tarde (con sol directo sería mucho mayor)
    tar = d[d.Horario == "Tarde"]
    ctx["iGexTar"] = f((tar.T_glob_ext - tar.T_aire_ext).mean(), 1)

    # ---- datos faltantes y anomalías
    a0 = d0[d0.Etapa == "E3"]
    falt = a0[a0.T_cald_int.isna()]
    ctx["nFaltCald"] = len(falt)
    ctx["nFaltSes"] = int(falt.groupby(["Fecha", "Horario"]).size().iloc[0])
    hm = falt[falt.Horario == "Mañana"].Hora
    ctx["faltDesde"] = str(hm.min())[:5]; ctx["faltHasta"] = str(hm.max())[:5]
    ctx["nFaltVent"] = int(d[d.Etapa == "E3"].T_cald_int.isna().sum())
    e2 = d[d.Etapa == "E2"]
    sp = e2.sort_values("T_tub_ing").iloc[-1]
    ctx.update(spikeVal=f(sp.T_tub_ing, 1), spikeFecha=str(sp.Fecha), spikeHora=str(sp.Hora)[:5],
               spikeMed=f(e2.T_tub_ing.median(), 1), b3Cald=f(e2.T_cald_int.mean(), 1), b3Tub=f(e2.T_tub_sal.mean(), 1))
    pa = d[d.Etapa == "E1"].groupby("Fecha").T_piso_A.mean()
    ctx["pisoRaroFecha"] = pd.Timestamp(pa.idxmax()).strftime("%d/%m"); ctx["pisoRaroVal"] = f(pa.max(), 1)
    otros = pa.drop(pa.idxmax())
    ctx["pisoOtrosMin"] = f(otros.min(), 1); ctx["pisoOtrosMax"] = f(otros.max(), 1)

    # ---- figura: calendario de etapas
    fig, ax = plt.subplots(figsize=(9.4, 1.9))
    for e in ETAPAS:
        fechas = pd.to_datetime(sorted(d[d.Etapa == e].Fecha.unique()))
        ax.barh(0, (fechas.max() - fechas.min()).days + 1, left=fechas.min(), color=ETC[e], alpha=0.75, height=0.5)
        ax.text(fechas.min() + (fechas.max() - fechas.min())/2 + pd.Timedelta(hours=12), 0.42,
                f"{e}\n{fechas.min():%d/%m}–{fechas.max():%d/%m}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(-0.5, 1.3); ax.set_yticks([])
    ax.set_xlim(pd.Timestamp("2026-08-08"), pd.Timestamp("2026-09-26"))
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%d/%m"))
    ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
    ax.legend(handles=[mpatches.Patch(color=ETC[e], alpha=.75, label=ETN[e]) for e in ETAPAS],
              fontsize=8, frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.25))
    guardar(fig, "rec_calendario.png")

    # ---- figura: protocolo de un día
    fig, ax = plt.subplots(figsize=(9.4, 2.3))
    zonas = d.groupby(["Horario", "ZONA"]).Hora.agg(["min", "max"])
    for h in HOR:
        for zn in ["P1", "P2", "P3"]:
            t0, t1 = zonas.loc[(h, zn)]
            m0 = t0.hour*60 + t0.minute; m1 = t1.hour*60 + t1.minute + 5
            ax.barh(0, (m1 - m0)/60, left=m0/60, color=ZCOL[zn], edgecolor="black", lw=0.6, height=0.6)
            ax.text((m0 + m1)/120, 0, zn, ha="center", va="center", fontsize=8)
        t0 = zonas.loc[(h, "P1"), "min"]
        ax.text((t0.hour*60 + t0.minute + 62)/60, 0.45, f"Sesión {h.lower()}", ha="center", fontsize=9, color=AZUL)
    ax.set_xlim(4, 23); ax.set_ylim(-0.6, 0.8); ax.set_yticks([])
    ax.set_xticks(range(4, 24, 2)); ax.set_xticklabels([f"{h:02d}:00" for h in range(4, 24, 2)], fontsize=8)
    ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Hora del día (una lectura cada 5 min dentro de cada sesión)")
    guardar(fig, "rec_protocolo.png")


# ============================================================================
def comportamiento(d, b, ctx):
    e3 = d[d.Etapa == "E3"]
    # ---- promedios por etapa y horario (bloques)
    v = ["T_aire_ext", "H_rel_ext", "T_aire_int", "T_op_int", "H_rel_int", "T_piso_A", "T_piso_B"]
    desc = b.groupby(["Etapa", "Horario"], observed=True)[v].mean()
    filas = []
    for e in ETAPAS:
        for h in HOR:
            r = desc.loc[(e, h)]
            filas.append(f"{e} & {h} & " + " & ".join(f(r[c], 1) for c in v) + r"\\")
        r = b[b.Etapa == e][v].mean()
        filas.append(rf"\textbf{{{e}}} & \textbf{{Todo}} & " + " & ".join(rf"\textbf{{{f(r[c], 1)}}}" for c in v) + r"\\ \midrule")
    filas[-1] = filas[-1].replace(r"\\ \midrule", r"\\")
    ctx["tablaDesc"] = "\n".join(filas)
    m = b.groupby("Etapa")[["T_aire_ext", "T_op_int", "H_rel_int", "T_piso_A", "T_piso_B", "T_aire_int"]].mean()
    for e in ETAPAS:
        for c, nom in [("T_aire_ext", "Ext"), ("T_op_int", "Op"), ("H_rel_int", "Hr"), ("T_piso_A", "PA"),
                       ("T_piso_B", "PB"), ("T_aire_int", "Ai")]:
            ctx[f"m{nom}{e}"] = f(m.loc[e, c], 2)
    mf = b.groupby("Fase")[["T_aire_ext", "T_op_int"]].mean()
    ctx.update(mOpB=f(mf.loc["Basal", "T_op_int"], 2), mOpA=f(mf.loc["Activo", "T_op_int"], 2),
               mExtB=f(mf.loc["Basal", "T_aire_ext"], 2), mExtA=f(mf.loc["Activo", "T_aire_ext"], 2),
               difOp=f(mf.loc["Activo", "T_op_int"] - mf.loc["Basal", "T_op_int"], 2),
               difExt=f(mf.loc["Activo", "T_aire_ext"] - mf.loc["Basal", "T_aire_ext"], 2),
               difOp32=f(m.loc["E3", "T_op_int"] - m.loc["E2", "T_op_int"], 2),
               difOp21=f(m.loc["E2", "T_op_int"] - m.loc["E1", "T_op_int"], 2),
               difExt21=f(m.loc["E2", "T_aire_ext"] - m.loc["E1", "T_aire_ext"], 2),
               difExt32=f(m.loc["E3", "T_aire_ext"] - m.loc["E2", "T_aire_ext"], 2),
               difPA32=f(m.loc["E3", "T_piso_A"] - m.loc["E2", "T_piso_A"], 1),
               difPB32=f(m.loc["E3", "T_piso_B"] - m.loc["E2", "T_piso_B"], 1))

    # ---- inicio de sesión (t = 0)
    t0 = d[d.t_min == 0].groupby(["Etapa", "Horario"])[["T_op_int", "T_aire_ext"]].mean()
    filas = []
    for h in HOR:
        filas.append(rf"{h} & " + " & ".join(f(t0.loc[(e, h)].T_aire_ext, 1) for e in ETAPAS) + " & "
                     + " & ".join(f(t0.loc[(e, h)].T_op_int, 1) for e in ETAPAS) + r"\\")
    ctx["tablaInicio"] = "\n".join(filas)
    ctx["ini0E2"] = f(t0.loc[("E2", "Mañana")].T_op_int, 1); ctx["ini0E3"] = f(t0.loc[("E3", "Mañana")].T_op_int, 1)
    ctx["iniNE2"] = f(t0.loc[("E2", "Noche")].T_op_int, 1); ctx["iniNE3"] = f(t0.loc[("E3", "Noche")].T_op_int, 1)

    # ---- tasas de cambio dentro de la sesión
    filas = []; tasas = {}
    for e in ETAPAS:
        for h in HOR:
            g = d[(d.Etapa == e) & (d.Horario == h)]
            r1 = regresion_simple_a_mano(g.t_min/60, g.T_op_int)
            r2 = regresion_simple_a_mano(g.t_min/60, g.T_piso_A)
            r3 = regresion_simple_a_mano(g.t_min/60, g.T_aire_ext)
            tasas[(e, h)] = (r1["b1"], r2["b1"])
            filas.append(rf"{e} & {h} & {f(r1['b1'], 2)} & {f(r2['b1'], 2)} & {f(r3['b1'], 2)}\\")
        if e != "E3":
            filas[-1] += r" \midrule"
    ctx["tablaTasas"] = "\n".join(filas)
    ctx["tasaOpAMan"] = f(tasas[("E3", "Mañana")][0], 2); ctx["tasaPAAMan"] = f(tasas[("E3", "Mañana")][1], 2)
    ctx["tasaOpBMan"] = f(tasas[("E2", "Mañana")][0], 2)

    # ---- sistema de calefacción (archivo completo de E3 para ver todo el ciclo)
    a0 = lecturas(misma_ventana=False); a0 = a0[a0.Etapa == "E3"]
    ctx.update(caldMed=f(a0.T_cald_int.mean(), 1), caldMax=f(a0.T_cald_int.max(), 1),
               tingMed=f(a0.T_tub_ing.mean(), 1), tsalMed=f(a0.T_tub_sal.mean(), 1),
               dTub=f((a0.T_tub_ing - a0.T_tub_sal).mean(), 1))  # media, igual que en el informe
    prof = a0.groupby(["Horario", "t_min"])[["T_cald_int", "T_tub_ing", "T_piso_A", "T_op_int"]].mean()
    pm = prof.loc["Mañana"]
    ctx["cald0"] = f(pm.T_cald_int.iloc[0], 1)
    saltos = [int(t) for t in pm.index[pm.T_tub_ing.diff() > 5]]
    ctx["tBomba"] = saltos[0]
    ctx["horasDesc"] = ", ".join(f"{(300 + t)//60:02d}:{(300 + t) % 60:02d}" for t in saltos)
    ctx["tubAntes"] = f(pm.T_tub_ing.loc[saltos[0] - 5], 1); ctx["tubDesp"] = f(pm.T_tub_ing.loc[saltos[0]], 1)
    filas = []
    for t in [0, saltos[0] - 5] + saltos + [120]:
        r = pm.loc[t]
        hh = f"{(300 + t)//60:02d}:{(300 + t) % 60:02d}"
        et = " (descarga)" if t in saltos else (" (inicio)" if t == 0 else (" (fin)" if t == 120 else ""))
        vals = " & ".join("--" if pd.isna(r[c]) else f(r[c], 1) for c in ["T_cald_int", "T_tub_ing", "T_piso_A", "T_op_int"])
        filas.append(rf"{hh}{et} & {vals}\\")
    ctx["tablaCiclo"] = "\n".join(filas)

    # ---- sensores del piso (E3, archivo completo)
    sens = ["T_piso_A", "T_piso_AB", "T_piso_B"]
    mw = d[d.Etapa == "E3"][sens].mean()
    ini = a0[(a0.t_min == 0) & (a0.Horario == "Mañana")][sens].mean()

    def subida(g):
        g = g.sort_values("t_min")
        ult = g[g.T_cald_int.notna()].t_min.max()
        return g[g.t_min == ult][sens].iloc[0] - g.iloc[0][sens]
    sub = a0.groupby(["Fecha", "Horario"]).apply(subida).groupby("Horario").mean()
    dif = a0.sort_values(["Fecha", "Horario", "t_min"]).groupby(["Fecha", "Horario"])[sens + ["T_tub_ing"]].diff()
    cd = dif.corr().loc["T_tub_ing"]
    sp = a0[sens + ["T_aire_ext"]].corr("spearman")
    def rng(c):
        lo, hi = sub[c].min(), sub[c].max()
        return f"{f(lo, 1)} a {f(hi, 1)}"
    filas = [
        r"Promedio en la ventana común & " + " & ".join(f(mw[c], 1) for c in sens) + r"\\",
        r"Al inicio de la sesión de la mañana & " + " & ".join(f(ini[c], 1) for c in sens) + r"\\",
        r"Cambio hasta que se apaga el caldero (por sesión) & " + " & ".join(rng(c) for c in sens) + r"\\",
        r"Correlación de sus cambios cada 5 min con la tubería de ingreso & " + " & ".join(f(cd[c], 2) for c in sens) + r"\\",
        r"Correlación con el piso A (Spearman) & " + " & ".join(f(sp.loc["T_piso_A", c], 2) for c in sens) + r"\\",
        r"Correlación con $T_{ext}$ (Spearman) & " + " & ".join(f(sp.loc["T_aire_ext", c], 2) for c in sens) + r"\\"]
    ctx["tablaSensores"] = "\n".join(filas)
    ctx["sensFrac"] = f(100*(mw.T_piso_AB - mw.T_piso_B)/(mw.T_piso_A - mw.T_piso_B), 0)
    ctx["rhoABA"] = f(sp.loc["T_piso_A", "T_piso_AB"], 2); ctx["rhoBext"] = f(sp.loc["T_aire_ext", "T_piso_B"], 2)
    pb = a0[a0.Horario == "Mañana"].groupby("t_min").T_piso_B.mean()
    ctx["pbAntes"] = f(pb.loc[saltos[0] - 5], 1); ctx["pbDesp"] = f(pb.loc[saltos[0] + 5], 1)
    ctx["horaBomba"] = f"{(300 + saltos[0])//60:02d}:{(300 + saltos[0]) % 60:02d}"

    # ---- zonas: desviación respecto de la media de su sesión
    b = b.copy()
    for c in ["T_op_int", "T_aire_ext", "T_piso_A"]:
        b["dev_" + c] = b[c] - b.groupby(["Fecha", "Horario"], observed=True)[c].transform("mean")
    dz = b.groupby(["Etapa", "ZONA"])[["dev_T_op_int", "dev_T_aire_ext", "dev_T_piso_A"]].mean()
    filas = []
    for e in ETAPAS:
        for zn in ["P1", "P2", "P3"]:
            r = dz.loc[(e, zn)]
            filas.append(rf"{e} & {zn} & {f(r.dev_T_op_int, 2)} & {f(r.dev_T_piso_A, 2)} & {f(r.dev_T_aire_ext, 2)}\\")
        if e != "E3":
            filas[-1] += r" \midrule"
    ctx["tablaZonas"] = "\n".join(filas)
    ctx["zArango"] = f(dz.loc[("E3", "P3")].dev_T_op_int - dz.loc[("E3", "P1")].dev_T_op_int, 1)
    ctx["zBmax"] = f(max(abs(dz.loc[(e, zn)].dev_T_op_int) for e in ["E1", "E2"] for zn in ["P1", "P2", "P3"]), 2)
    zm = b.groupby(["Etapa", "ZONA"]).T_op_int.mean()
    ctx.update(zmP1=f(zm.loc[("E3", "P1")], 1), zmP2=f(zm.loc[("E3", "P2")], 1), zmP3=f(zm.loc[("E3", "P3")], 1),
               zmBmin=f(zm.loc[["E1", "E2"]].min(), 1), zmBmax=f(zm.loc[["E1", "E2"]].max(), 1))
    for e in ETAPAS:
        x = b[b.Etapa == e]
        ctx["r" + e] = f(np.corrcoef(x.T_aire_ext, x.T_op_int)[0, 1], 3)

    # ---- figuras: perfiles dentro de la sesión (dos figuras separadas, más grandes)
    from matplotlib.lines import Line2D
    def bandas_zona(axk, rotular):
        for zn, (x0, x1) in {"P1": (0, 42), "P2": (42, 82), "P3": (82, 122)}.items():
            axk.axvspan(x0, x1, color=ZCOL[zn], alpha=0.45, lw=0, zorder=0)
            if rotular:
                axk.text((x0 + x1)/2, 1.01, zn, transform=axk.get_xaxis_transform(),
                         ha="center", va="bottom", fontsize=9, color="#555555")
        axk.set_xlim(0, 122); axk.set_xticks(range(0, 121, 20))

    prof = {(e, h): d[(d.Etapa == e) & (d.Horario == h)].groupby("t_min")[["T_op_int", "T_piso_A", "T_aire_ext"]].mean()
            for e in ETAPAS for h in HOR}
    # (a) temperatura operativa interior y exterior
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    for j, h in enumerate(HOR):
        bandas_zona(ax[j], True)
        for e in ETAPAS:
            g = prof[(e, h)]
            ax[j].plot(g.index, g.T_op_int, "-", lw=2.2, color=ETC[e], zorder=3)
            ax[j].plot(g.index, g.T_aire_ext, "--", lw=1.3, color=ETC[e], alpha=0.85, zorder=2)
        ax[j].set_title(f"Sesión {h.lower()}", fontsize=11, pad=16)
        ax[j].set_xlabel("Minutos desde el inicio de la sesión")
    ax[0].set_ylabel("Temperatura (°C)")
    hand = [Line2D([], [], color=ETC[e], lw=2.2, label=ETN[e]) for e in ETAPAS]
    hand += [Line2D([], [], color="black", lw=2.2, label="Línea continua: $T_{op}$ interior"),
             Line2D([], [], color="black", lw=1.3, ls="--", label="Línea discontinua: $T$ exterior")]
    fig.legend(handles=hand, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout(); guardar(fig, "comp_perfiles.png")

    # (b) temperatura del piso A, con las descargas de agua caliente de E3
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.4), sharey=True)
    for j, h in enumerate(HOR):
        bandas_zona(ax[j], True)
        for t_ in saltos:
            ax[j].axvline(t_, color=ETC["E3"], lw=1.1, ls=(0, (2, 2)), alpha=0.9, zorder=2)
        for e in ETAPAS:
            g = prof[(e, h)]
            ax[j].plot(g.index, g.T_piso_A, "-o", ms=3, lw=1.8, color=ETC[e], zorder=3)
        ax[j].set_title(f"Sesión {h.lower()}", fontsize=11, pad=16)
        ax[j].set_xlabel("Minutos desde el inicio de la sesión")
    ax[0].set_ylabel("Temperatura del piso A (°C)")
    hand = [Line2D([], [], color=ETC[e], lw=1.8, marker="o", ms=3, label=ETN[e]) for e in ETAPAS]
    hand += [Line2D([], [], color=ETC["E3"], lw=1.1, ls=(0, (2, 2)), label="Descarga de agua caliente (E3)")]
    fig.legend(handles=hand, loc="lower center", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.09))
    fig.tight_layout(); guardar(fig, "comp_perfiles_piso.png")

    # ---- figura: sistema de calefacción (E3, archivo completo)
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.0), sharey=True)
    for j, h in enumerate(HOR):
        g = a0[a0.Horario == h].groupby("t_min")[["T_cald_int", "T_tub_ing", "T_tub_sal", "T_piso_A"]].mean()
        ax[j].plot(g.index, g.T_cald_int, "-", color=ROJO, label="Caldero")
        ax[j].plot(g.index, g.T_tub_ing, "-", color=NARANJA, label="Tubería ingreso")
        ax[j].plot(g.index, g.T_tub_sal, "--", color=AZUL, label="Tubería salida")
        ax[j].plot(g.index, g.T_piso_A, "-", color=VERDE, label="Piso A")
        ax[j].set_title(f"Sesión {h.lower()} (E3, promedio de 14 días)", fontsize=9); ax[j].set_xlabel("Minutos desde el inicio")
    ax[0].set_ylabel("Temperatura (°C)"); ax[0].legend(fontsize=7, frameon=False)
    fig.tight_layout(); guardar(fig, "comp_sistema.png")

    # ---- figuras: un día de cada etapa (una figura por etapa, con un panel por sesión)
    dias = {e: sorted(d[d.Etapa == e].Fecha.unique())[1] for e in ETAPAS}
    sel = d[d.apply(lambda r: r.Fecha == dias[r.Etapa], axis=1)]
    ylo = np.floor(sel[["T_op_int", "T_aire_ext", "T_piso_A"]].min().min()) - 1
    yhi = np.ceil(sel[["T_op_int", "T_aire_ext", "T_piso_A"]].max().max()) + 1
    from matplotlib.lines import Line2D
    for e in ETAPAS:
        g = sel[sel.Etapa == e]
        fig, ax = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
        for j, h in enumerate(HOR):
            gh = g[g.Horario == h]
            hrs = gh.Hora.apply(lambda t: t.hour + t.minute/60)
            ax[j].plot(hrs, gh.T_op_int, "-", color=ETC[e], lw=2.4)
            ax[j].plot(hrs, gh.T_piso_A, ":", color=VERDE, lw=2.0)
            ax[j].plot(hrs, gh.T_aire_ext, "-", color="black", lw=1.1)
            tks = np.arange(np.ceil(hrs.min()*2)/2, hrs.max() + 0.01, 0.5)
            ax[j].set_xlim(hrs.min() - 0.05, hrs.max() + 0.05)
            ax[j].set_xticks(tks)
            ax[j].set_xticklabels([f"{int(t_)}:{int(round((t_ % 1)*60)):02d}" for t_ in tks])
            ax[j].set_title(f"Sesión {h.lower()}", fontsize=11)
            ax[j].set_xlabel("Hora")
        ax[0].set_ylim(ylo, yhi); ax[0].set_ylabel("Temperatura (°C)")
        hand = [Line2D([], [], color=ETC[e], lw=2.4, label="$T_{op}$ interior"),
                Line2D([], [], color=VERDE, lw=2.0, ls=":", label="Piso A (dentro de la habitación)"),
                Line2D([], [], color="black", lw=1.1, label="Temperatura exterior")]
        fig.legend(handles=hand, loc="lower center", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, -0.1))
        fig.suptitle(f"{ETN[e]} · {pd.Timestamp(dias[e]):%d/%m/%Y}", fontsize=12, fontweight="bold")
        fig.tight_layout(); guardar(fig, f"comp_un_dia_{e}.png")
    for e in ETAPAS:
        ctx[f"diaFig{e}"] = f"{pd.Timestamp(dias[e]):%d/%m/%Y}"

    # ---- figura: dispersión interior vs exterior
    fig, ax = plt.subplots(figsize=(5.8, 3.9))
    for e in ETAPAS:
        x = b[b.Etapa == e]
        ax.plot(x.T_aire_ext, x.T_op_int, "o", color=ETC[e], ms=4, alpha=0.65, label=f"{ETN[e]} ({len(x)})")
    ax.set_xlabel("Temperatura exterior, $T_{ext}$ (°C)"); ax.set_ylabel("Temperatura operativa interior, $T_{op}$ (°C)")
    ax.legend(fontsize=7.5, frameon=False)
    guardar(fig, "comp_dispersion.png")


# ============================================================================
def etapas_cap(d, b, ctx):
    """Análisis secuencial: E2 − E1 (aislante) y E3 − E2 (piso radiante)."""
    b = b.copy()
    b["Horario"] = pd.Categorical(b["Horario"].astype(str), HOR)
    # ---- ANOVA de un factor por etapa (sin controlar nada)
    grupos = [b[b.Etapa == e].T_op_int.to_numpy() for e in ETAPAS]
    r = anova_un_factor(grupos)
    ctx.update(E_SST=f(r["SST"], 2), E_SStr=f(r["SStr"], 2), E_SSE=f(r["SSE"], 2), E_MStr=f(r["MStr"], 3),
               E_MSE=f(r["MSE"], 3), E_F=f(r["F0"], 2), E_Fc=f(r["Fc"], 3), E_pF=p(r["pF"]), E_N=r["N"],
               E_glE=r["N"] - 3)
    for e, tot, med, g in zip(ETAPAS, r["totales"], r["medias"], grupos):
        ctx[f"E_T{e}"] = f(tot, 2); ctx[f"E_m{e}"] = f(med, 3); ctx[f"E_n{e}"] = len(g)
    from statsmodels.stats.multicomp import pairwise_tukeyhsd
    tk = pairwise_tukeyhsd(b.T_op_int, b.Etapa)
    filas = []
    for row in tk.summary().data[1:]:
        g1, g2, md, padj, lo, hi, rej = row
        filas.append(rf"{g2} $-$ {g1} & {f(md, 2)} & {ic(lo, hi, 2)} & {p(padj)} & {'Sí' if rej else 'No'}\\")
    ctx["E_tukey"] = "\n".join(filas)

    # ---- regresión con dos indicadoras
    form = "T_op_int ~ Aislante + Piso + T_aire_ext + C(Horario)"
    m = smf.ols(form, b).fit()
    nw = smf.ols(form, b.sort_values(["Fecha", "Horario", "ZONA"])).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    nom = {"Intercept": r"$\beta_0$ (intercepto: E1, mañana)", "Aislante": r"$\beta_1$ Aislante (E2 $-$ E1)",
           "Piso": r"$\beta_2$ Piso radiante (E3 $-$ E2)", "T_aire_ext": r"$\beta_3$ $T_{ext}$",
           "C(Horario)[T.Tarde]": r"$\beta_4$ Tarde (frente a mañana)", "C(Horario)[T.Noche]": r"$\beta_5$ Noche (frente a mañana)"}
    filas = []
    for k_ in ["Intercept", "Aislante", "Piso", "T_aire_ext", "C(Horario)[T.Tarde]", "C(Horario)[T.Noche]"]:
        ci = m.conf_int().loc[k_]
        filas.append(rf"{nom[k_]} & {f(m.params[k_], 3)} & {f(m.bse[k_], 3)} & {f(m.tvalues[k_], 2)} & {p(m.pvalues[k_])} & {ic(*ci, 2)}\\")
    ctx["E_coef"] = "\n".join(filas)
    ctx.update(E_b0=f(m.params["Intercept"], 2), E_bA=f(m.params["Aislante"], 2), E_bP=f(m.params["Piso"], 2),
               E_bT=f(m.params["T_aire_ext"], 3), E_bTa=f(m.params["C(Horario)[T.Tarde]"], 2),
               E_bNo=f(m.params["C(Horario)[T.Noche]"], 2), E_R2a=f(m.rsquared_adj, 3), E_R2=f(m.rsquared, 3),
               E_Fm=f(m.fvalue, 1), E_DW=f(durbin_watson(m.resid), 2), E_n=int(m.nobs),
               E_pA=p(m.pvalues["Aislante"]), E_pP=p(m.pvalues["Piso"]), E_tA=f(m.tvalues["Aislante"], 2),
               E_tP=f(m.tvalues["Piso"], 2), E_icA=ic(*m.conf_int().loc["Aislante"], 2), E_icP=ic(*m.conf_int().loc["Piso"], 2),
               E_nwA=ic(*nw.conf_int().loc["Aislante"], 2), E_nwP=ic(*nw.conf_int().loc["Piso"], 2),
               E_comb=f(m.params["Aislante"] + m.params["Piso"], 2),
               E_semiA=f((m.conf_int().loc["Aislante", 1] - m.conf_int().loc["Aislante", 0])/2, 2))
    # hipótesis general: el sistema completo (aislante + piso) frente a E1, es decir
    # el contraste beta1 + beta2 = E3 - E1 (prueba t de una combinación lineal, a igual T_ext y horario)
    tc_ = m.t_test("Aislante + Piso = 0")
    ctx.update(E_tComb=f(float(tc_.tvalue.squeeze()), 2), E_pComb=p(float(tc_.pvalue)),
               E_icComb=ic(*np.asarray(tc_.conf_int()).ravel(), 2))
    # capítulo de interpretación: clima medio de cada etapa y ejemplo trabajado con la ecuación
    for e in ETAPAS:
        ctx[f"Z_text{e}"] = f(b.loc[b.Etapa == e, "T_aire_ext"].mean(), 1)
    ctx["Z_dif32"] = f(b.loc[b.Etapa == "E3", "T_op_int"].mean() - b.loc[b.Etapa == "E2", "T_op_int"].mean(), 2)
    # E3 - E2 sin controlar = efecto del piso + beta_Text * (diferencia de T_ext); exacto porque los horarios están balanceados
    ctx["Z_dT32"] = f(b.loc[b.Etapa == "E3", "T_aire_ext"].mean() - b.loc[b.Etapa == "E2", "T_aire_ext"].mean(), 2)
    ctx["Z_clima"] = f(m.params["T_aire_ext"]*(b.loc[b.Etapa == "E3", "T_aire_ext"].mean()
                                               - b.loc[b.Etapa == "E2", "T_aire_ext"].mean()), 2)
    zt = 10.0                                   # tarde con 10 °C afuera
    z1 = m.params["Intercept"] + m.params["T_aire_ext"]*zt + m.params["C(Horario)[T.Tarde]"]
    z2 = z1 + m.params["Aislante"]; z3 = z2 + m.params["Piso"]
    ctx.update(Z_t=f(zt, 0), Z_bTt=f(m.params["T_aire_ext"]*zt, 2), Z_E1=f(z1, 2), Z_E2=f(z2, 2), Z_E3=f(z3, 2),
               Z_bT10=f(m.params["T_aire_ext"]*10, 1), Z_R2pct=f(100*m.rsquared_adj, 1),
               Z_noexp=f(100*(1 - m.rsquared_adj), 1), Z_sd=f(np.sqrt(m.mse_resid), 2))
    # tabla de codificación (las 3 etapas en la ecuación)
    ctx["E_eqE1"] = f(m.params["Intercept"], 2)
    ctx["E_eqE2"] = f(m.params["Intercept"] + m.params["Aislante"], 2)
    ctx["E_eqE3"] = f(m.params["Intercept"] + m.params["Aislante"] + m.params["Piso"], 2)
    # combinado E3 − E1 con su IC
    L = np.zeros(len(m.params)); L[list(m.params.index).index("Aislante")] = 1; L[list(m.params.index).index("Piso")] = 1
    tt = m.t_test(L)
    ctx["E_icComb"] = ic(*tt.conf_int()[0], 2)
    # ANOVA tipo II del modelo con etapa como factor
    a2 = sm.stats.anova_lm(smf.ols("T_op_int ~ C(Etapa) + T_aire_ext + C(Horario)", b).fit(), typ=2)
    a2["eta"] = a2.sum_sq/(a2.sum_sq + a2.loc["Residual", "sum_sq"])
    filas = []
    for k_, n_ in [("C(Etapa)", "Etapa"), ("T_aire_ext", "$T_{ext}$"), ("C(Horario)", "Horario")]:
        filas.append(rf"{n_} & {f(a2.loc[k_, 'sum_sq'], 2)} & {int(a2.loc[k_, 'df'])} & {f(a2.loc[k_, 'F'], 1)} & {p(a2.loc[k_, 'PR(>F)'])} & {f(a2.loc[k_, 'eta'], 2)}\\")
    filas.append(rf"Error & {f(a2.loc['Residual', 'sum_sq'], 2)} & {int(a2.loc['Residual', 'df'])} & & & \\")
    ctx["E_anova2"] = "\n".join(filas)
    # pendientes iguales en las 3 etapas
    full = smf.ols("T_op_int ~ C(Etapa)*T_aire_ext + C(Horario)", b).fit()
    red = smf.ols("T_op_int ~ C(Etapa) + T_aire_ext + C(Horario)", b).fit()
    cmp_ = sm.stats.anova_lm(red, full)
    ctx["E_Fpend"] = f(cmp_["F"].iloc[1], 2); ctx["E_ppend"] = p(cmp_["Pr(>F)"].iloc[1])
    ctx["E_SSpend"] = f(cmp_["ss_diff"].iloc[1], 3)
    # otras variables
    filas = []
    for yv, n_ in [("T_aire_int", r"$T_{aire,int}$ (°C)"), ("T_radc_int", r"$T_r$ (°C)"), ("T_piso_A", r"Piso A (°C)"), ("T_piso_B", r"Piso B (°C)"), ("H_rel_int", r"$HR_{int}$ (\%)")]:
        mm = smf.ols(f"{yv} ~ Aislante + Piso + T_aire_ext + C(Horario)", b).fit()
        ctx["X_ef_" + yv] = f(mm.params["Piso"], 2); ctx["X_p_" + yv] = p(mm.pvalues["Piso"])
        filas.append(rf"{n_} & {f(mm.params['Aislante'], 2)} ($P={p(mm.pvalues['Aislante'])}$) & {f(mm.params['Piso'], 2)} ($P={p(mm.pvalues['Piso'])}$)\\")
    ctx["E_otras"] = "\n".join(filas).replace("=<", "<")
    # circuito hidráulico (E3, lecturas con dato del caldero) para la interpretación y los planos
    e3 = d[d.Etapa == "E3"]
    ctx.update(X_tc=f(e3.T_cald_int.mean(), 1), X_ti=f(e3.T_tub_ing.mean(), 1), X_ts=f(e3.T_tub_sal.mean(), 1),
               X_dts=f((e3.T_tub_ing - e3.T_tub_sal).mean(), 1))

    # ---- interacciones (suma de cuadrados extra)
    def extra(term):
        mf = smf.ols(form + " + " + term, b).fit()
        c = sm.stats.anova_lm(m, mf)
        return mf, c["F"].iloc[1], c["Pr(>F)"].iloc[1], int(c["df_diff"].iloc[1])
    _, F1, p1, g1 = extra("Piso:T_aire_ext")
    mph, F2, p2, g2 = extra("Piso:C(Horario)")
    _, F3, p3, g3 = extra("Aislante:C(Horario)")
    ctx.update(I_F1=f(F1, 2), I_p1=p(p1), I_F2=f(F2, 2), I_p2=p(p2), I_F3=f(F3, 2), I_p3=p(p3), I_g1=g1, I_g2=g2, I_g3=g3)
    pm_ = mph.params
    ctx.update(I_pMan=f(pm_["Piso"], 2), I_pTar=f(pm_["Piso"] + pm_["Piso:C(Horario)[T.Tarde]"], 2),
               I_pNoc=f(pm_["Piso"] + pm_["Piso:C(Horario)[T.Noche]"], 2))
    # aislante por horario: ajuste separado con E1 y E2
    s12 = b[b.Etapa != "E3"]
    filas = []
    for h in HOR:
        vals = []
        for yv in ["T_op_int", "T_radc_int"]:
            mm = smf.ols(f"{yv} ~ Aislante + T_aire_ext", s12[s12.Horario == h]).fit()
            vals.append(rf"{f(mm.params['Aislante'], 2)} ($P={p(mm.pvalues['Aislante'])}$)")
        filas.append(rf"{h} & {vals[0]} & {vals[1]}\\")
    ctx["I_aisHor"] = "\n".join(filas)
    r12 = smf.ols("T_op_int ~ Aislante + C(Horario) + T_aire_ext", s12).fit()
    f12 = smf.ols("T_op_int ~ Aislante * C(Horario) + T_aire_ext", s12).fit()
    ctx["I_p12"] = p(sm.stats.anova_lm(r12, f12)["Pr(>F)"].iloc[1])
    # importancia relativa: beta estandarizado y eta^2 parcial
    Xd = pd.get_dummies(b[["Aislante", "Piso", "T_aire_ext", "Horario"]], columns=["Horario"], drop_first=True).astype(float)
    Z = (Xd - Xd.mean())/Xd.std(); yz = (b.T_op_int - b.T_op_int.mean())/b.T_op_int.std()
    bs = sm.OLS(yz, sm.add_constant(Z)).fit().params
    a3 = sm.stats.anova_lm(m, typ=2)
    eta = a3.sum_sq/(a3.sum_sq + a3.loc["Residual", "sum_sq"])
    ctx.update(B_piso=f(bs["Piso"], 2), B_text=f(bs["T_aire_ext"], 2), B_tar=f(bs["Horario_Tarde"], 2),
               B_noc=f(bs["Horario_Noche"], 2), B_ais=f"{bs['Aislante']:.2f}".replace("-", r"\ensuremath{-}"),
               H_piso=f(eta["Piso"], 2), H_text=f(eta["T_aire_ext"], 2), H_hor=f(eta["C(Horario)"], 2), H_ais=f"{eta['Aislante']:.2f}")
    # supuestos
    from statsmodels.stats.diagnostic import het_breuschpagan
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    sw = stats.shapiro(m.resid)
    ex_ = m.model.exog
    ctx.update(S_W=f(sw.statistic, 3), S_pW=p(sw.pvalue), S_BP=p(het_breuschpagan(m.resid, ex_)[1]),
               S_VIF=f(max(variance_inflation_factor(ex_, i) for i in range(1, ex_.shape[1])), 1),
               # VIF de cada término: el máximo es la indicadora de la tarde (ligada a T_ext), no Aislante ni Piso
               S_VIFais=f(variance_inflation_factor(ex_, m.model.exog_names.index("Aislante")), 1),
               S_VIFpis=f(variance_inflation_factor(ex_, m.model.exog_names.index("Piso")), 1),
               S_VIFtar=f(variance_inflation_factor(ex_, m.model.exog_names.index("C(Horario)[T.Tarde]")), 1),
               S_VIFtex=f(variance_inflation_factor(ex_, m.model.exog_names.index("T_aire_ext")), 1),
               S_Cook=f(m.get_influence().cooks_distance[0].max(), 3))
    # confort y predicción
    conf = (d.T_op_int >= 18).groupby(d.Etapa).mean()*100
    ctx.update(C_E1=f(conf["E1"], 1), C_E2=f(conf["E2"], 1), C_E3=f(conf["E3"], 1))
    nuevo = pd.DataFrame({"Aislante": [1, 1], "Piso": [0, 1], "T_aire_ext": [0.0, 0.0],
                          "Horario": pd.Categorical(["Mañana", "Mañana"], HOR)})
    pr = m.get_prediction(nuevo).summary_frame(alpha=0.05)
    ctx.update(P_E2=f(pr["mean"].iloc[0], 1), P_E2pi=ic(pr.obs_ci_lower.iloc[0], pr.obs_ci_upper.iloc[0], 1),
               P_E3=f(pr["mean"].iloc[1], 1), P_E3pi=ic(pr.obs_ci_lower.iloc[1], pr.obs_ci_upper.iloc[1], 1))

    # ---- figura: medias por etapa y horario + rectas paralelas
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    cel = b.groupby(["Etapa", "Horario"], observed=True).T_op_int.mean().unstack()
    for e in ETAPAS:
        ax[0].plot(HOR, cel.loc[e, HOR], "o-", color=ETC[e], label=ETN[e])
    ax[0].set_ylabel("Media de $T_{op}$ (°C)"); ax[0].set_title("Medias por etapa y horario", fontsize=10)
    ax[0].legend(fontsize=7.5, frameon=False)
    xs = np.linspace(b.T_aire_ext.min(), b.T_aire_ext.max(), 50)
    prom_h = {"Tarde": b.Horario.eq("Tarde").mean(), "Noche": b.Horario.eq("Noche").mean()}
    base = m.params["Intercept"] + m.params["C(Horario)[T.Tarde]"]*prom_h["Tarde"] + m.params["C(Horario)[T.Noche]"]*prom_h["Noche"]
    for e, (ai, pi) in zip(ETAPAS, [(0, 0), (1, 0), (1, 1)]):
        x = b[b.Etapa == e]
        ax[1].plot(x.T_aire_ext, x.T_op_int, "o", color=ETC[e], ms=3.5, alpha=0.5)
        ax[1].plot(xs, base + m.params["Aislante"]*ai + m.params["Piso"]*pi + m.params["T_aire_ext"]*xs, color=ETC[e], lw=2, label=e)
    ax[1].set_xlabel("$T_{ext}$ (°C)"); ax[1].set_ylabel("$T_{op}$ (°C)")
    ax[1].set_title("Modelo con dos indicadoras (horario promedio)", fontsize=10); ax[1].legend(fontsize=8, frameon=False)
    fig.tight_layout(); guardar(fig, "etapas_modelo.png")
    return m


# ============================================================================
def regresion_cap(d, b, ctx):
    # ---------------- Ejemplo a mano 1: regresión simple con 6 bloques
    sel = b[(b.Fase == "Basal") & (b.ZONA == "P1")].head(6)
    x = sel.T_aire_ext.round(1).to_numpy(); y = sel.T_op_int.round(1).to_numpy()
    r = regresion_simple_a_mano(x, y)
    filas = []
    for i, (row, xi, yi) in enumerate(zip(sel.itertuples(), x, y), 1):
        filas.append(rf"{i} & {pd.Timestamp(row.Fecha):%d/%m} {row.Horario} & {f(xi, 1)} & {f(yi, 1)} & "
                     rf"{f(xi**2, 2)} & {f(xi*yi, 2)} & {f(yi**2, 2)}\\")
    ctx["s1tabla"] = "\n".join(filas)
    ctx.update(s1n=r["n"], s1Sx=f(r["Sx"], 1), s1Sy=f(r["Sy"], 1), s1Sx2=f(r["Sx2"], 2), s1Sxy_=f(r["Sxy_"], 2),
               s1Sy2=f(r["Sy2"], 2), s1xb=f(r["xb"], 4), s1yb=f(r["yb"], 4), s1Sxx=f(r["Sxx"], 4),
               s1Sxy=f(r["Sxy"], 4), s1Syy=f(r["Syy"], 4), s1b1=f(r["b1"], 4), s1b0=f(r["b0"], 4),
               s1SSR=f(r["SSR"], 4), s1SSE=f(r["SSE"], 4), s1MSE=f(r["MSE"], 4), s1F=f(r["F0"], 2),
               s1Fc=f(r["Fc"], 3), s1R2=f(r["R2"], 4), s1seb1=f(r["se_b1"], 4), s1t=f(r["t0"], 3),
               s1tc=f(r["tc"], 3), s1icA=f(r["ic_b1"][0], 4), s1icB=f(r["ic_b1"][1], 4),
               s1pF=p(r["pF"]), s1R2pct=f(100*r["R2"], 1), s1sig=f(np.sqrt(r["MSE"]), 3))
    filas = [rf"{i} & {f(xi, 1)} & {f(yi, 1)} & {f(yh, 3)} & {f(ei, 3)} & {f(ei**2, 4)}\\"
             for i, (xi, yi, yh, ei) in enumerate(zip(x, y, r["yhat"], r["e"]), 1)]
    ctx["s1res"] = "\n".join(filas)
    ctx["s1Se2"] = f((r["e"]**2).sum(), 4)
    ctx["s1Se"] = f(0.0 if abs(r["e"].sum()) < 1e-9 else r["e"].sum(), 4)
    # verificación con statsmodels
    ms = sm.OLS(y, sm.add_constant(x)).fit()
    ctx.update(s1smb0=f(ms.params[0], 4), s1smb1=f(ms.params[1], 4), s1smR2=f(ms.rsquared, 4),
               s1smF=f(ms.fvalue, 2), s1smt=f(ms.tvalues[1], 3))
    ex_x, ex_y = x, y

    # ---------------- Ejemplo a mano 2: regresión múltiple con indicadora (6 bloques)
    selA = b[(b.Fase == "Activo") & (b.ZONA == "P1")].head(3)
    sel2 = pd.concat([sel.head(3), selA])
    x2 = sel2.T_aire_ext.round(1).to_numpy(); y2 = sel2.T_op_int.round(1).to_numpy()
    z2 = sel2.Activo.to_numpy().astype(float)
    X = np.column_stack([np.ones(6), x2, z2])
    R = Regresion(X, y2, ["b0", "b1", "b2"])
    filas = [rf"{i} & {pd.Timestamp(rw.Fecha):%d/%m} {rw.Horario} & {rw.Fase} & {f(xi, 1)} & {int(zi)} & {f(yi, 1)}\\"
             for i, (rw, xi, zi, yi) in enumerate(zip(sel2.itertuples(), x2, z2, y2), 1)]
    ctx["m1tabla"] = "\n".join(filas)
    XtX = R["XtX"]; det = np.linalg.det(XtX)
    cof = np.array([[(-1)**(i+j)*np.linalg.det(np.delete(np.delete(XtX, i, 0), j, 1)) for j in range(3)] for i in range(3)])
    adj = cof.T
    ctx.update(m1X=matriz(X, 1), m1XtX=matriz(XtX, 2), m1Xty=vector(R["Xty"], 2), m1det=f(det, 2),
               m1adj=matriz(adj, 2), m1C=matriz(R["C"], 5), m1b=vector(R["b"], 4),
               m1b0=f(R["b"][0], 4), m1b1=f(R["b"][1], 4), m1b2=f(R["b"][2], 4),
               m1yty=f(R["yty"], 2), m1bXty=f(R["b"] @ R["Xty"], 4), m1Sy=f(y2.sum(), 1),
               m1SSE=f(R["SSE"], 4), m1SST=f(R["SST"], 4), m1SSR=f(R["SSR"], 4), m1MSE=f(R["MSE"], 4),
               m1MSR=f(R["MSR"], 4), m1F=f(R["F0"], 2), m1Fc=f(R["Fcrit"], 3), m1R2=f(R["R2"], 4),
               m1C22=f(R["C"][2, 2], 5), m1se2=f(R["se"][2], 4), m1t2=f(R["t0"][2], 3), m1tc=f(R["tcrit"], 3),
               m1p2=p(R["pt"][2]), m1C11=f(R["C"][1, 1], 5), m1se1=f(R["se"][1], 4), m1t1=f(R["t0"][1], 3),
               m1n2=f(len(y2), 0), m1Sy2=f(y2.sum()**2/6, 4),
               m1a11=f(XtX[0, 0], 0), m1a12=f(XtX[0, 1], 1), m1a13=f(XtX[0, 2], 0),
               m1a22=f(XtX[1, 1], 2), m1a23=f(XtX[1, 2], 1), m1a33=f(XtX[2, 2], 0),
               m1icA=f(R["ic"][2, 0], 3), m1icB=f(R["ic"][2, 1], 3))
    ms2 = sm.OLS(y2, X).fit()
    ctx.update(m1smb=", ".join(f(v_, 4) for v_ in ms2.params), m1smt=f(ms2.tvalues[2], 3))
    ctx["m1coef"] = tabla_coef(R, [r"$\beta_0$", r"$\beta_1$ ($T_{ext}$)", r"$\beta_2$ ($z$)"], 4)

    # ---------------- Datos completos: modelo 1 (simple, todos los bloques)
    n = len(b); xx = b.T_aire_ext.to_numpy(); yy = b.T_op_int.to_numpy(); zz = b.Activo.to_numpy()
    r1 = regresion_simple_a_mano(xx, yy)
    ctx.update(M1n=n, M1Sx=f(r1["Sx"], 3), M1Sy=f(r1["Sy"], 3), M1Sx2=f(r1["Sx2"], 3), M1Sxy_=f(r1["Sxy_"], 3),
               M1Sy2=f(r1["Sy2"], 3), M1Sxx=f(r1["Sxx"], 3), M1Sxy=f(r1["Sxy"], 3), M1b1=f(r1["b1"], 4),
               M1b0=f(r1["b0"], 4), M1xb=f(r1["xb"], 4), M1yb=f(r1["yb"], 4), M1R2=f(r1["R2"], 4),
               M1R2pct=f(100*r1["R2"], 1), M1F=f(r1["F0"], 1),
               M1DW=f(durbin_watson(r1["e"]), 3))
    for fase in ["Basal", "Activo"]:
        x = b[b.Fase == fase]
        rr = regresion_simple_a_mano(x.T_aire_ext, x.T_op_int)
        k = fase[0]
        ctx[f"M1b0{k}"] = f(rr["b0"], 3); ctx[f"M1b1{k}"] = f(rr["b1"], 3); ctx[f"M1R2{k}"] = f(rr["R2"], 3)
        ctx[f"M1ic{k}"] = ic(*rr["ic_b1"], 3)

    # ---------------- Datos completos: modelo 2 (con indicadora)
    R1 = Regresion(np.column_stack([np.ones(n), xx]), yy, ["b0", "b1"])
    X2 = np.column_stack([np.ones(n), xx, zz])
    R2 = Regresion(X2, yy, ["b0", "b1", "b2"])
    R2i = Regresion(np.column_stack([X2, xx*zz]), yy, list("abcd"))
    exi = suma_cuadrados_extra(R2i, R2); exa = suma_cuadrados_extra(R2, R1)
    ctx.update(M2XtX=matriz(R2["XtX"], 2), M2Xty=vector(R2["Xty"], 3), M2C=matriz(R2["C"], 6), M2b=vector(R2["b"], 4),
               M2b0=f(R2["b"][0], 4), M2b1=f(R2["b"][1], 4), M2b2=f(R2["b"][2], 4),
               M2anova=tabla_anova_reg(R2), M2coef=tabla_coef(R2, [r"$\beta_0$", r"$\beta_1$ ($T_{ext}$)", r"$\beta_2$ ($z$, Activo)"]),
               M2SST=f(R2["SST"], 3), M2SSR=f(R2["SSR"], 3), M2SSE=f(R2["SSE"], 3), M2MSE=f(R2["MSE"], 4),
               M2F=f(R2["F0"], 1), M2Fc=f(R2["Fcrit"], 3), M2R2=f(R2["R2"], 4), M2R2a=f(R2["R2a"], 4),
               M2R2pct=f(100*R2["R2"], 1), M2s=f(R2["sigma"], 2), M2t2=f(R2["t0"][2], 2), M2se2=f(R2["se"][2], 4),
               M2C22=f(R2["C"][2, 2], 6), M2tc=f(R2["tcrit"], 3), M2icA=f(R2["ic"][2, 0], 2), M2icB=f(R2["ic"][2, 1], 2),
               M2bB=f(R2["b"][0], 2), M2bA=f(R2["b"][0] + R2["b"][2], 2),
               M2ib=f(R2i["b"][3], 4), M2iSSx=f(exi["SSextra"], 3), M2iF=f(exi["F0"], 2), M2iFc=f(exi["Fcrit"], 2),
               M2ip=p(exi["pF"]), M2aSSx=f(exa["SSextra"], 2), M2aF=f(exa["F0"], 1), M2t2sq=f(R2["t0"][2]**2, 1),
               M2DW=f(durbin_watson(R2["e"]), 2), M2sw=f(R2["shapiro"].statistic, 3), M2swp=f(R2["shapiro"].pvalue, 3),
               M2maxD=f(R2["D"].max(), 3), M2nr2=int((np.abs(R2["rstud"]) > 2).sum()),
               M2Rpred=f(R2["R2pred"], 4))
    for tag, t in [("cero", 0.0), ("doce", 12.0)]:
        for fase, zv in [("B", 0), ("A", 1)]:
            rp = R2.en_punto([1, t, zv])
            ctx[f"M2y{tag}{fase}"] = f(rp["y0"], 1)
            ctx[f"M2p{tag}{fase}"] = ic(*rp["ic_pred"], 1)
    # autocorrelación de lecturas crudas
    dd = d.assign(Activo=(d.Fase == "Activo").astype(int))
    mr = smf.ols("T_op_int ~ T_aire_ext + Activo", dd).fit()
    ctx["DWraw"] = f(durbin_watson(mr.resid), 2)
    ctx["rawb2"] = f(mr.params["Activo"], 3); ctx["rawse2"] = f(mr.bse["Activo"], 4)
    ctx["rawn"] = int(mr.nobs)
    # sensibilidad
    mh = smf.ols("T_op_int ~ T_aire_ext + Activo + C(Horario)", b).fit()
    ctx["MHb"] = f(mh.params["Activo"], 2); ctx["MHic"] = ic(*mh.conf_int().loc["Activo"], 2); ctx["MHR2"] = f(mh.rsquared, 3)
    mnw = smf.ols("T_op_int ~ T_aire_ext + Activo", b).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    ctx["NWse"] = f(mnw.bse["Activo"], 4); ctx["NWic"] = ic(*mnw.conf_int().loc["Activo"], 2)
    rh = pd.Series(R2["e"]).groupby(b.Horario.to_numpy()).mean()
    ctx.update(RhMan=f(rh["Mañana"], 2), RhTar=f(rh["Tarde"], 2), RhNoc=f(rh["Noche"], 2))

    # ---------------- Modelo 3: fase activa, piso
    a = b[b.Fase == "Activo"].reset_index(drop=True)
    R3 = Regresion(np.column_stack([np.ones(len(a)), a.T_piso_A, a.T_aire_ext]), a.T_op_int, list("abc"))
    ctx.update(M3n=len(a), M3b0=f(R3["b"][0], 3), M3b1=f(R3["b"][1], 3), M3b2=f(R3["b"][2], 3), M3R2=f(R3["R2"], 3), M3R2pct=f(100*R3["R2"], 1),
               M3coef=tabla_coef(R3, [r"$\beta_0$", r"$\beta_1$ ($T_{piso,A}$)", r"$\beta_2$ ($T_{ext}$)"], 4))

    # ---------------- figuras
    fig, ax = plt.subplots(figsize=(5.0, 3.3))
    xs = np.linspace(0, 13, 50)
    ax.plot(ex_x, ex_y, "o", color=ROJO, ms=6, label="6 bloques del ejemplo")
    ax.plot(xs, r["b0"] + r["b1"]*xs, color=AZUL, lw=2, label=fr"$\hat y={r['b0']:.3f}+{r['b1']:.4f}x$")
    for xi, yi, yh in zip(ex_x, ex_y, r["yhat"]):
        ax.plot([xi, xi], [yi, yh], color=GRIS, lw=1, ls=":")
    ax.set_xlabel("$T_{ext}$ (°C)"); ax.set_ylabel("$T_{op}$ (°C)"); ax.legend(fontsize=8, frameon=False)
    guardar(fig, "reg_ejemplo1.png")

    fig, ax = plt.subplots(figsize=(6.0, 3.9))
    xs = np.linspace(b.T_aire_ext.min() - .5, b.T_aire_ext.max() + .5, 100)
    for fase, zv in [("Basal", 0), ("Activo", 1)]:
        x = b[b.Fase == fase]
        ax.plot(x.T_aire_ext, x.T_op_int, "o", color=COL[fase], ms=4, alpha=0.55, label=fase)
        ax.plot(xs, R2["b"][0] + R2["b"][1]*xs + R2["b"][2]*zv, color=COL[fase], lw=2.2)
    ax.plot(xs, r1["b0"] + r1["b1"]*xs, "--", color=AZUL, lw=1.3, label="Recta única (modelo 1)")
    ax.annotate("", xy=(0, R2["b"][0] + R2["b"][2]), xytext=(0, R2["b"][0]), arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(0.3, R2["b"][0] + R2["b"][2]/2, fr"$\hat\beta_2={R2['b'][2]:.2f}$ °C", fontsize=9, va="center")
    ax.set_xlabel("$T_{ext}$ (°C)"); ax.set_ylabel("$T_{op}$ (°C)"); ax.legend(fontsize=8, frameon=False, loc="upper left")
    guardar(fig, "reg_modelo2.png")

    fig, ax = plt.subplots(1, 3, figsize=(10, 3.0))
    stats.probplot(R2["rstud"], dist="norm", plot=ax[0])
    ax[0].get_lines()[0].set(color=AZUL, marker="o", ms=3); ax[0].get_lines()[1].set(color=GRIS)
    ax[0].set_title("¿Normales?", fontsize=10); ax[0].set_xlabel("Cuantil teórico"); ax[0].set_ylabel("Residuo studentizado")
    for fase in ["Basal", "Activo"]:
        mk = b.Fase.to_numpy() == fase
        ax[1].plot(R2["yhat"][mk], R2["rstud"][mk], "o", color=COL[fase], ms=3, alpha=.7, label=fase)
    ax[1].axhline(0, color=GRIS); ax[1].set_title("¿Varianza constante?", fontsize=10); ax[1].set_xlabel(r"$\hat y$ (°C)")
    ax[1].legend(fontsize=7, frameon=False)
    hc = {"Mañana": AZUL, "Tarde": NARANJA, "Noche": VERDE}
    for h in HOR:
        mk = (b.Horario == h).to_numpy()
        ax[2].plot(np.where(mk)[0], R2["rstud"][mk], "o", color=hc[h], ms=3, label=h)
    ax[2].axhline(0, color=GRIS); ax[2].set_title("¿Independientes? (orden)", fontsize=10); ax[2].set_xlabel("Bloque")
    ax[2].legend(fontsize=7, frameon=False)
    fig.tight_layout(); guardar(fig, "reg_residuos.png")


# ============================================================================
def anova_cap(d, b, ctx):
    # ---------------- ejemplo a mano: los 6 bloques del ejemplo 2
    sel = pd.concat([b[(b.Fase == "Basal") & (b.ZONA == "P1")].head(3), b[(b.Fase == "Activo") & (b.ZONA == "P1")].head(3)])
    yB = sel[sel.Fase == "Basal"].T_op_int.round(1).to_numpy(); yA = sel[sel.Fase == "Activo"].T_op_int.round(1).to_numpy()
    r = anova_un_factor([yB, yA])
    ctx.update(aB=", ".join(f(v, 1) for v in yB), aA=", ".join(f(v, 1) for v in yA),
               aTB=f(r["totales"][0], 1), aTA=f(r["totales"][1], 1), amB=f(r["medias"][0], 4), amA=f(r["medias"][1], 4),
               aT=f(r["ytot"], 1), aSy2=f((yB**2).sum() + (yA**2).sum(), 2), aSST=f(r["SST"], 4), aSStr=f(r["SStr"], 4),
               aSSE=f(r["SSE"], 4), aMStr=f(r["MStr"], 4), aMSE=f(r["MSE"], 4), aF=f(r["F0"], 3), aFc=f(r["Fc"], 3),
               apF=p(r["pF"]), aT2N=f(r["ytot"]**2/6, 4), aSyi2n=f((r["totales"][0]**2 + r["totales"][1]**2)/3, 4))
    # ---------------- datos completos
    t1 = sm.stats.anova_lm(smf.ols("T_op_int ~ C(Fase)", b).fit())
    ctx["A1tabla"] = tabla_anova_sm(t1, {"C(Fase)": "Fase", "Residual": "Error"})
    ctx["A1F"] = f(t1.loc["C(Fase)", "F"], 1); ctx["A1Fc"] = f(stats.f.ppf(.95, 1, len(b) - 2), 2)
    mm = b.groupby("Fase").T_op_int.mean()
    ctx["A1dif"] = f(mm.Activo - mm.Basal, 2)
    t2 = sm.stats.anova_lm(smf.ols("T_op_int ~ C(Fase) * C(Horario)", b).fit(), typ=2)
    ctx["A2tabla"] = tabla_anova_sm(t2, {"C(Fase)": "Fase (A)", "C(Horario)": "Horario (B)", "C(Fase):C(Horario)": "Interacción AB", "Residual": "Error"})
    ctx["A2pAB"] = p(t2.loc["C(Fase):C(Horario)", "PR(>F)"]); ctx["A2FAB"] = f(t2.loc["C(Fase):C(Horario)", "F"], 2)
    ctx["A2FA"] = f(t2.loc["C(Fase)", "F"], 1); ctx["A2FB"] = f(t2.loc["C(Horario)", "F"], 1)
    pct = t2.sum_sq/t2.sum_sq.sum()*100
    ctx["A2pctB"] = f(pct["C(Horario)"], 0); ctx["A2pctA"] = f(pct["C(Fase)"], 0)
    # zonas (desviaciones dentro de la sesión)
    bb = b.copy()
    bb["dev"] = bb.T_op_int - bb.groupby(["Fecha", "Horario"], observed=True).T_op_int.transform("mean")
    t3 = sm.stats.anova_lm(smf.ols("dev ~ C(Fase) * C(ZONA)", bb).fit(), typ=2).drop("C(Fase)")
    ctx["A3tabla"] = tabla_anova_sm(t3, {"C(ZONA)": "Zona", "C(Fase):C(ZONA)": "Interacción fase $\\times$ zona", "Residual": "Error"})
    ctx["A3Fint"] = f(t3.loc["C(Fase):C(ZONA)", "F"], 1); ctx["A3pint"] = p(t3.loc["C(Fase):C(ZONA)", "PR(>F)"])

    fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.2))
    cel = b.groupby(["Fase", "Horario"], observed=True).T_op_int.mean().unstack()
    for fase in ["Basal", "Activo"]:
        ax[0].plot(HOR, cel.loc[fase, HOR], "o-", color=COL[fase], label=fase)
    ax[0].set_ylabel("Media de $T_{op}$ (°C)"); ax[0].set_title("Fase × horario", fontsize=10); ax[0].legend(frameon=False, fontsize=8)
    dz = bb.groupby(["Fase", "ZONA"]).dev.mean().unstack()
    for fase in ["Basal", "Activo"]:
        ax[1].plot(["P1", "P2", "P3"], dz.loc[fase], "o-", color=COL[fase], label=fase)
    ax[1].axhline(0, color=GRIS, lw=.8)
    ax[1].set_ylabel("$T_{op}$ − media de su sesión (°C)"); ax[1].set_title("Fase × zona (orden de medición)", fontsize=10)
    ax[1].legend(frameon=False, fontsize=8)
    fig.tight_layout(); guardar(fig, "anova_interacciones.png")


def conciliacion(b, ctx):
    """Todas las estimaciones del efecto del sistema, para compararlas."""
    filas = []
    est = []
    mb = b.groupby("Fase").T_op_int.mean(); me = b.groupby("Etapa").T_op_int.mean()
    est.append(("Diferencia de medias Activo $-$ Basal", "Ninguno", mb.Activo - mb.Basal, None))
    est.append(("Diferencia de medias E3 $-$ E2", "Ninguno", me.E3 - me.E2, None))
    for form, desc, ctrl, coef in [
        ("T_op_int ~ T_aire_ext + Activo", "Regresión, Basal (E1+E2) contra Activo", "$T_{ext}$", "Activo"),
        ("T_op_int ~ T_aire_ext + Activo + C(Horario)", "Regresión, Basal (E1+E2) contra Activo", "$T_{ext}$ y horario", "Activo"),
        ("T_op_int ~ Aislante + Piso + T_aire_ext + C(Horario)", "Regresión por etapas: E3 $-$ E2", "$T_{ext}$, horario y aislante", "Piso")]:
        m = smf.ols(form, b).fit()
        est.append((desc, ctrl, m.params[coef], m.conf_int().loc[coef]))
    for desc, ctrl, val, ci in est:
        filas.append(rf"{desc} & {ctrl} & {f(val, 2)} & {'--' if ci is None else ic(*ci, 2)}\\")
    ctx["tablaConc"] = "\n".join(filas)
    vals = [e[2] for e in est]
    ctx["concMin"] = f(min(vals), 1); ctx["concMax"] = f(max(vals), 1)


def informe_claves(d, b, ctx):
    """Números que usa el informe de investigación (capítulos I, III y V)."""
    cel = b.groupby(["Etapa", "Horario"], observed=True)[["T_op_int", "T_aire_ext"]].mean()
    for e in ETAPAS:
        for h, k in [("Mañana", "Man"), ("Tarde", "Tar"), ("Noche", "Noc")]:
            ctx[f"W_{e}{k}"] = f(cel.loc[(e, h), "T_op_int"], 1)
            ctx[f"W_{e}{k}ext"] = f(cel.loc[(e, h), "T_aire_ext"], 1)
    ctx["W_extMin"] = f(d.T_aire_ext.min(), 1)
    ctx["W_nDias"] = int(d.Fecha.nunique())
    ctx["W_nLect"] = len(d)
    ctx["W_nSes"] = int(d.groupby(["Fecha", "Horario"]).ngroups)
    mr = smf.ols("T_op_int ~ Aislante + Piso + T_aire_ext + C(Horario)", b).fit()
    ctx["W_R2apct"] = f(100*mr.rsquared_adj, 1)
    ctx["W_E3mean"] = f(b[b.Etapa == "E3"].T_op_int.mean(), 1)


def main():
    d = lecturas(); b = bloques(d)
    ctx = {}
    recoleccion(d, b, ctx)
    comportamiento(d, b, ctx)
    etapas_cap(d, b, ctx)
    regresion_cap(d, b, ctx)
    anova_cap(d, b, ctx)
    conciliacion(b, ctx)
    informe_claves(d, b, ctx)
    for nombre in ["recoleccion.tex", "comportamiento.tex", "etapas.tex", "regresion.tex", "anova.tex",
                   "conclusiones.tex", "interpretacion.tex", "anexo_software.tex", "breve_cuerpo.tex",
                   "ojo.tex", "inf_resumen.tex", "inf_cap1.tex", "inf_cap2.tex", "inf_cap3.tex", "inf_cap4.tex",
                   "inf_cap4h.tex", "inf_cap5.tex", "inf_conclusiones.tex", "inf_matriz.tex"]:
        render(nombre, ctx)
    return ctx


if __name__ == "__main__":
    c = main()
    print({k: v for k, v in c.items() if "\\\\" not in str(v) and not str(v).startswith("\\begin")})
