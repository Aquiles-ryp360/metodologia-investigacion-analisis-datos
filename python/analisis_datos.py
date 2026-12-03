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
def recoleccion(d, b, ctx):
    # ---- conteos
    ctx["nLect"] = len(d)
    for per, k in [("Basal 7 d", "B7"), ("Basal 3 d", "B3"), ("Activo 14 d", "A14")]:
        x = d[d.Periodo == per]
        ctx[f"n{k}"] = len(x)
        ctx[f"dias{k}"] = x.Fecha.nunique()
        ctx[f"ses{k}"] = x.groupby(["Fecha", "Horario"]).ngroups
    for fase in ["Basal", "Activo"]:
        x = d[d.Fase == fase]
        k = fase[0]
        ses = x.groupby(["Fecha", "Horario"])
        ctx[f"ses{k}"] = ses.ngroups
        ctx[f"lps{k}"] = int(ses.size().iloc[0])
        z = x.groupby(["Fecha", "Horario", "ZONA"]).size().groupby("ZONA").first()
        ctx[f"z1{k}"], ctx[f"z2{k}"], ctx[f"z3{k}"] = int(z["P1"]), int(z["P2"]), int(z["P3"])
        ctx[f"bl{k}"] = int((b.Fase == fase).sum())
        ctx[f"dias{k}"] = x.Fecha.nunique()
    ctx["nBloq"] = len(b)
    ctx["nSes"] = ctx["sesB"] + ctx["sesA"]

    # ---- verificación de fórmulas con el primer registro
    r0 = d.iloc[0]
    ta, tg = r0.T_aire_int, r0.T_glob_int
    dT = tg - ta
    T4 = (tg + 273.15)**4
    raiz = (abs(dT)/0.04)**0.25
    K = 0.25e8/0.95
    termino = K*raiz*dT
    tr = (T4 + termino)**0.25 - 273.15
    ctx.update(eTa=f(ta, 1), eTg=f(tg, 1), edT=f(dT, 1), eTgK=f(tg + 273.15, 2), eT4=f(T4, 0),
               eRaiz=f(raiz, 4), eQ=f(abs(dT)/0.04, 2), eK=f(K, 0), eTerm=f(termino, 0),
               eSuma=f(T4 + termino, 0), eTrK=f(tr + 273.15, 3), eTr=f(tr, 3),
               eTrArch=f(r0.T_radc_int, 3), eTo=f((ta + tr)/2, 3), eToArch=f(r0.T_op_int, 3),
               eFecha=str(r0.Fecha), eHora=str(r0.Hora)[:5])
    v = verificar_formulas(d)
    ctx["errTr"] = f"{v['err_tr']:.0e}".replace("e-", r"\times10^{-") + "}"
    ctx["errTo"] = f(v["err_to"], 1)

    # ---- datos faltantes y anomalías
    a = d[d.Fase == "Activo"]
    falt = a[a.T_cald_int.isna()]
    ctx["nFaltCald"] = len(falt)
    ctx["nFaltSes"] = int(falt.groupby(["Fecha", "Horario"]).size().iloc[0])
    hm = falt[falt.Horario == "Mañana"].Hora
    ctx["faltDesde"] = str(hm.min())[:5]; ctx["faltHasta"] = str(hm.max())[:5]
    sp = d[(d.Periodo == "Basal 3 d")].sort_values("T_tub_ing").iloc[-1]
    ctx.update(spikeVal=f(sp.T_tub_ing, 1), spikeFecha=str(sp.Fecha), spikeHora=str(sp.Hora)[:5],
               spikeMed=f(d[d.Periodo == "Basal 3 d"].T_tub_ing.median(), 1))
    b3c = d[d.Periodo == "Basal 3 d"]
    ctx["b3Cald"] = f(b3c.T_cald_int.mean(), 1)
    ctx["b3Tub"] = f(b3c.T_tub_sal.mean(), 1)

    # ---- figura: calendario de campañas
    fig, ax = plt.subplots(figsize=(9.4, 1.9))
    for per, c, y0 in [("Basal 7 d", GRIS, 0), ("Basal 3 d", GRIS, 0), ("Activo 14 d", ROJO, 0)]:
        fechas = pd.to_datetime(sorted(d[d.Periodo == per].Fecha.unique()))
        ax.barh(0, (fechas.max() - fechas.min()).days + 1, left=fechas.min(), color=c, alpha=0.75, height=0.5)
        ax.text(fechas.min() + (fechas.max() - fechas.min())/2 + pd.Timedelta(hours=12), 0.42,
                f"{per}\n{fechas.min():%d/%m}–{fechas.max():%d/%m}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(-0.5, 1.3); ax.set_yticks([])
    ax.set_xlim(pd.Timestamp("2026-08-08"), pd.Timestamp("2026-09-26"))
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%d/%m"))
    ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
    ax.legend(handles=[mpatches.Patch(color=GRIS, alpha=.75, label="Basal (sistema apagado)"),
                       mpatches.Patch(color=ROJO, alpha=.75, label="Activo (sistema encendido)")],
              fontsize=8, frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.25))
    guardar(fig, "rec_calendario.png")

    # ---- figura: protocolo de un día (sesiones y zonas)
    fig, ax = plt.subplots(figsize=(9.4, 2.3))
    zonas = d[d.Fase == "Activo"].groupby(["Horario", "ZONA"]).Hora.agg(["min", "max"])
    for i, h in enumerate(HOR):
        for z in ["P1", "P2", "P3"]:
            t0, t1 = zonas.loc[(h, z)]
            m0 = t0.hour*60 + t0.minute; m1 = t1.hour*60 + t1.minute + 5
            ax.barh(0, (m1 - m0)/60, left=m0/60, color=ZCOL[z], edgecolor="black", lw=0.6, height=0.6)
            ax.text((m0 + m1)/120, 0, z, ha="center", va="center", fontsize=8)
        t0 = zonas.loc[(h, "P1"), "min"]
        ax.text((t0.hour*60 + t0.minute + 65)/60, 0.45, f"Sesión {h.lower()}", ha="center", fontsize=9, color=AZUL)
    ax.set_xlim(4, 23); ax.set_ylim(-0.6, 0.8); ax.set_yticks([])
    ax.set_xticks(range(4, 24, 2)); ax.set_xticklabels([f"{h:02d}:00" for h in range(4, 24, 2)], fontsize=8)
    ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Hora del día (una lectura cada 5 min dentro de cada sesión)")
    guardar(fig, "rec_protocolo.png")


# ============================================================================
def comportamiento(d, b, ctx):
    a = d[d.Fase == "Activo"]
    # ---- promedios por fase y horario
    v = ["T_aire_ext", "H_rel_ext", "T_aire_int", "T_op_int", "H_rel_int", "T_piso_A", "T_piso_B"]
    desc = b.groupby(["Fase", "Horario"], observed=True)[v].mean()
    filas = []
    for fase in ["Basal", "Activo"]:
        for h in HOR:
            r = desc.loc[(fase, h)]
            filas.append(f"{fase} & {h} & " + " & ".join(f(r[c], 1) for c in v) + r"\\")
        r = b[b.Fase == fase][v].mean()
        filas.append(rf"\textbf{{{fase}}} & \textbf{{Todo}} & " + " & ".join(rf"\textbf{{{f(r[c], 1)}}}" for c in v) + r"\\ \midrule")
    filas[-1] = filas[-1].replace(r"\\ \midrule", r"\\")
    ctx["tablaDesc"] = "\n".join(filas)
    for fase in ["Basal", "Activo"]:
        k = fase[0]
        x = b[b.Fase == fase]
        for c, nom in [("T_aire_ext", "Ext"), ("T_op_int", "Op"), ("H_rel_int", "Hr"), ("T_piso_A", "PA"),
                       ("T_piso_B", "PB"), ("T_aire_int", "Ai"), ("H_rel_ext", "Hre")]:
            ctx[f"m{nom}{k}"] = f(x[c].mean(), 2)
            ctx[f"s{nom}{k}"] = f(x[c].std(), 2)
    ctx["difOp"] = f(b[b.Fase == "Activo"].T_op_int.mean() - b[b.Fase == "Basal"].T_op_int.mean(), 2)
    ctx["difExt"] = f(b[b.Fase == "Activo"].T_aire_ext.mean() - b[b.Fase == "Basal"].T_aire_ext.mean(), 2)
    ctx["difPA"] = f(b[b.Fase == "Activo"].T_piso_A.mean() - b[b.Fase == "Basal"].T_piso_A.mean(), 1)
    ctx["difPB"] = f(b[b.Fase == "Activo"].T_piso_B.mean() - b[b.Fase == "Basal"].T_piso_B.mean(), 1)
    ctx["minExt"] = f(d.T_aire_ext.min(), 1); ctx["maxExt"] = f(d.T_aire_ext.max(), 1)

    # ---- inicio de sesión (t = 0)
    t0 = d[d.t_min == 0].groupby(["Fase", "Horario"])[["T_op_int", "T_aire_ext", "T_piso_A"]].mean()
    filas = []
    for h in HOR:
        rb, ra = t0.loc[("Basal", h)], t0.loc[("Activo", h)]
        filas.append(rf"{h} & {f(rb.T_aire_ext, 1)} & {f(ra.T_aire_ext, 1)} & {f(rb.T_op_int, 1)} & {f(ra.T_op_int, 1)} & "
                     rf"{f(ra.T_op_int - rb.T_op_int, 1)} & {f(rb.T_piso_A, 1)} & {f(ra.T_piso_A, 1)}\\")
    ctx["tablaInicio"] = "\n".join(filas)
    ctx["ini0Man"] = f(t0.loc[("Activo", "Mañana")].T_op_int - t0.loc[("Basal", "Mañana")].T_op_int, 1)

    # ---- tasas de cambio dentro de la sesión (regresión simple y = β0 + β1·t)
    filas = []
    tasas = {}
    for fase in ["Basal", "Activo"]:
        for h in HOR:
            g = d[(d.Fase == fase) & (d.Horario == h)]
            r1 = regresion_simple_a_mano(g.t_min/60, g.T_op_int)
            r2 = regresion_simple_a_mano(g.t_min/60, g.T_piso_A)
            r3 = regresion_simple_a_mano(g.t_min/60, g.T_aire_ext)
            tasas[(fase, h)] = (r1["b1"], r2["b1"], r3["b1"])
            filas.append(rf"{fase} & {h} & {f(r1['b1'], 2)} & {f(r2['b1'], 2)} & {f(r3['b1'], 2)}\\")
    ctx["tablaTasas"] = "\n".join(filas)
    ctx["tasaOpAMan"] = f(tasas[("Activo", "Mañana")][0], 2)
    ctx["tasaPAAMan"] = f(tasas[("Activo", "Mañana")][1], 2)
    ctx["tasaOpBMan"] = f(tasas[("Basal", "Mañana")][0], 2)

    # ---- sistema de calefacción
    ctx.update(caldMed=f(a.T_cald_int.mean(), 1), caldMax=f(a.T_cald_int.max(), 1),
               tingMed=f(a.T_tub_ing.mean(), 1), tsalMed=f(a.T_tub_sal.mean(), 1),
               dTub=f((a.T_tub_ing - a.T_tub_sal).median(), 1))
    prof = a.groupby(["Horario", "t_min"])[["T_cald_int", "T_tub_ing", "T_tub_sal"]].mean()
    m = prof.loc["Mañana"]
    ctx["cald0"] = f(m.T_cald_int.iloc[0], 1)
    salto = m.T_tub_ing.diff().idxmax()
    ctx["tBomba"] = int(salto)
    ctx["tubAntes"] = f(m.T_tub_ing.loc[salto - 5], 1); ctx["tubDesp"] = f(m.T_tub_ing.loc[salto], 1)

    # ---- zonas: desviación respecto de la media de su sesión
    b = b.copy()
    for c in ["T_op_int", "T_aire_ext", "T_piso_A"]:
        b["dev_" + c] = b[c] - b.groupby(["Fecha", "Horario"], observed=True)[c].transform("mean")
    dz = b.groupby(["Fase", "ZONA"])[["dev_T_op_int", "dev_T_aire_ext", "dev_T_piso_A"]].mean()
    filas = []
    for fase in ["Basal", "Activo"]:
        for z in ["P1", "P2", "P3"]:
            r = dz.loc[(fase, z)]
            filas.append(rf"{fase} & {z} & {f(r.dev_T_op_int, 2)} & {f(r.dev_T_piso_A, 2)} & {f(r.dev_T_aire_ext, 2)}\\")
        if fase == "Basal":
            filas[-1] += r" \midrule"
    ctx["tablaZonas"] = "\n".join(filas)
    ctx["zAP1"] = f(dz.loc[("Activo", "P1")].dev_T_op_int, 2); ctx["zAP3"] = f(dz.loc[("Activo", "P3")].dev_T_op_int, 2)
    ctx["zBP1"] = f(dz.loc[("Basal", "P1")].dev_T_op_int, 2); ctx["zBP3"] = f(dz.loc[("Basal", "P3")].dev_T_op_int, 2)
    ctx["zArango"] = f(dz.loc[("Activo", "P3")].dev_T_op_int - dz.loc[("Activo", "P1")].dev_T_op_int, 1)
    zm = b[b.Fase == "Activo"].groupby("ZONA").T_op_int.mean()
    ctx.update(zmP1=f(zm.P1, 2), zmP2=f(zm.P2, 2), zmP3=f(zm.P3, 2))

    # ---- correlaciones (bloques)
    for fase in ["Basal", "Activo"]:
        x = b[b.Fase == fase]
        ctx["r" + fase[0]] = f(np.corrcoef(x.T_aire_ext, x.T_op_int)[0, 1], 3)
    ctx["rPisoOpA"] = f(np.corrcoef(b[b.Fase == "Activo"].T_piso_A, b[b.Fase == "Activo"].T_op_int)[0, 1], 3)

    # ---- figura: perfiles dentro de la sesión
    fig, ax = plt.subplots(2, 3, figsize=(10, 5.6), sharex=True)
    for j, h in enumerate(HOR):
        for fase in ["Basal", "Activo"]:
            g = d[(d.Fase == fase) & (d.Horario == h)].groupby("t_min")[["T_op_int", "T_piso_A", "T_aire_ext"]].mean()
            ax[0, j].plot(g.index, g.T_op_int, "-o", ms=2.5, color=COL[fase], label=f"$T_{{op}}$ {fase}")
            ax[0, j].plot(g.index, g.T_aire_ext, "--", lw=1, color=COL[fase], alpha=0.8, label=f"$T_{{ext}}$ {fase}")
            ax[1, j].plot(g.index, g.T_piso_A, "-o", ms=2.5, color=COL[fase], label=f"Piso A {fase}")
        for k in range(2):
            ax[k, j].axvspan(0, 42, color=ZCOL["P1"], alpha=0.6, lw=0)
            ax[k, j].axvspan(42, 82, color=ZCOL["P2"], alpha=0.6, lw=0)
            ax[k, j].axvspan(82, 132, color=ZCOL["P3"], alpha=0.6, lw=0)
        for z, xm in [("P1", 20), ("P2", 62), ("P3", 105)]:
            ax[0, j].text(xm, 0.97, z, transform=ax[0, j].get_xaxis_transform(), ha="center", va="top", fontsize=8)
        ax[0, j].set_title(f"Sesión {h.lower()}", fontsize=10)
        ax[1, j].set_xlabel("Minutos desde el inicio")
    ax[0, 0].set_ylabel("Temperatura (°C)"); ax[1, 0].set_ylabel("Temperatura del piso A (°C)")
    ax[0, 0].legend(fontsize=7, frameon=False, loc="center left")
    ax[1, 0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    guardar(fig, "comp_perfiles.png")

    # ---- figura: sistema de calefacción (fase activa)
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.0), sharey=True)
    for j, h in enumerate(HOR):
        g = a[a.Horario == h].groupby("t_min")[["T_cald_int", "T_tub_ing", "T_tub_sal", "T_piso_A"]].mean()
        ax[j].plot(g.index, g.T_cald_int, "-", color=ROJO, label="Caldero")
        ax[j].plot(g.index, g.T_tub_ing, "-", color=NARANJA, label="Tubería ingreso")
        ax[j].plot(g.index, g.T_tub_sal, "--", color=AZUL, label="Tubería salida")
        ax[j].plot(g.index, g.T_piso_A, "-", color=VERDE, label="Piso A")
        ax[j].set_title(f"Sesión {h.lower()} (promedio de 14 días)", fontsize=9)
        ax[j].set_xlabel("Minutos desde el inicio")
    ax[0].set_ylabel("Temperatura (°C)"); ax[0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    guardar(fig, "comp_sistema.png")

    # ---- figura: un día completo de cada fase (lecturas)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.0), sharey=True)
    for j, (per, fecha) in enumerate([("Basal 7 d", sorted(d[d.Periodo == "Basal 7 d"].Fecha.unique())[2]),
                                      ("Activo 14 d", sorted(a.Fecha.unique())[2])]):
        g = d[(d.Periodo == per) & (d.Fecha == fecha)]
        for h in HOR:
            gh = g[g.Horario == h]
            hrs = gh.Hora.apply(lambda t: t.hour + t.minute/60)
            ax[j].plot(hrs, gh.T_op_int, "-", color=COL[gh.Fase.iloc[0]], lw=1.5, label="$T_{op}$ interior" if h == "Mañana" else None)
            ax[j].plot(hrs, gh.T_aire_ext, "-", color=AZUL, lw=1, label="$T$ exterior" if h == "Mañana" else None)
            ax[j].plot(hrs, gh.T_piso_A, ":", color=VERDE, lw=1.5, label="Piso A" if h == "Mañana" else None)
        ax[j].set_title(f"{gh.Fase.iloc[0]}: {pd.Timestamp(fecha):%d/%m/%Y}", fontsize=10)
        ax[j].set_xlabel("Hora del día"); ax[j].set_xticks(range(4, 24, 2))
    ax[0].set_ylabel("Temperatura (°C)"); ax[0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    guardar(fig, "comp_un_dia.png")

    # ---- figura: dispersión interior vs exterior (bloques)
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    for fase in ["Basal", "Activo"]:
        x = b[b.Fase == fase]
        ax.plot(x.T_aire_ext, x.T_op_int, "o", color=COL[fase], ms=4, alpha=0.65, label=f"{fase} ({len(x)} bloques)")
    ax.set_xlabel("Temperatura exterior, $T_{ext}$ (°C)"); ax.set_ylabel("Temperatura operativa interior, $T_{op}$ (°C)")
    ax.legend(fontsize=8, frameon=False)
    guardar(fig, "comp_dispersion.png")
    return b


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


def main():
    d = lecturas(); b = bloques(d)
    ctx = {}
    recoleccion(d, b, ctx)
    comportamiento(d, b, ctx)
    regresion_cap(d, b, ctx)
    anova_cap(d, b, ctx)
    for nombre in ["recoleccion.tex", "comportamiento.tex", "regresion.tex", "anova.tex", "conclusiones.tex", "anexo_software.tex"]:
        render(nombre, ctx)
    return ctx


if __name__ == "__main__":
    c = main()
    print({k: v for k, v in c.items() if "\\\\" not in str(v) and not str(v).startswith("\\begin")})
