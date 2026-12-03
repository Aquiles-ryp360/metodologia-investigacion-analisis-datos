"""Caso de estudio: efecto del piso radiante en la temperatura operativa interior.

Pregunta: ¿cuánto sube la temperatura operativa interior (T_op_int) cuando el
sistema está activo, a igual temperatura exterior?

Método principal: regresión lineal múltiple con variable indicadora
(Montgomery, cap. 10). Métodos de respaldo: regresión simple, ANOVA de uno y
dos factores (cap. 3 y 5) y diagnóstico de residuos (sec. 10-7).
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.multicomp import pairwise_tukeyhsd

from estilo import AZUL, NARANJA, GRIS, VERDE, ROJO, guardar
from regresion import Regresion, suma_cuadrados_extra
from datos_campo import lecturas, bloques
from tex import f, p, matriz, vector, tabla_anova_reg, tabla_coef, render

COL = {"Basal": GRIS, "Activo": ROJO}


def tabla_anova_sm(tab, nombres):
    filas = []
    for idx, row in tab.iterrows():
        nom = nombres.get(idx, idx)
        F = "" if pd.isna(row.get("F", np.nan)) else f(row["F"], 2)
        P = "" if pd.isna(row.get("PR(>F)", np.nan)) else p(row["PR(>F)"])
        ms = row["sum_sq"] / row["df"]
        filas.append(rf"{nom} & {f(row['sum_sq'], 3)} & {int(row['df'])} & {f(ms, 3)} & {F} & {P}\\")
    tot = tab["sum_sq"].sum(), int(tab["df"].sum())
    filas.append(r"\midrule" + "\n" + rf"Total & {f(tot[0], 3)} & {tot[1]} & & & \\")
    return (r"""\begin{tabular}{lrrrrr}
\toprule
Fuente de variación & Suma de cuadrados & g.l. & Cuadrado medio & $F_0$ & Valor $P$\\
\midrule
""" + "\n".join(filas) + "\n" + r"""\bottomrule
\end{tabular}""")


def main():
    d = lecturas()
    b = bloques(d)
    ctx = {}

    # ------------------------------------------------------------- datos
    ctx["nLect"] = len(d)
    ctx["nBloq"] = len(b)
    ctx["nBasal"] = int((b.Fase == "Basal").sum())
    ctx["nActivo"] = int((b.Fase == "Activo").sum())
    ctx["nLectBasal"] = int((d.Fase == "Basal").sum())
    ctx["nLectActivo"] = int((d.Fase == "Activo").sum())
    ctx["nSinCaldero"] = int(d.T_cald_int.isna().sum() - (d.Fase == "Basal").sum() * 0)
    ctx["nSinCalderoActivo"] = int(d.loc[d.Fase == "Activo", "T_cald_int"].isna().sum())

    # verificación de la definición de T_op
    dif = (d.T_op_int - (d.T_aire_int + d.T_radc_int) / 2).abs().max()
    ctx["difTop"] = f(dif, 6)

    # descriptivos por fase y horario
    v = ["T_aire_ext", "T_aire_int", "T_op_int", "H_rel_int", "T_piso_A", "T_piso_B"]
    desc = b.groupby(["Fase", "Horario"], observed=True)[v].mean()
    filas = []
    for fase in ["Basal", "Activo"]:
        for hor in ["Mañana", "Tarde", "Noche"]:
            r = desc.loc[(fase, hor)]
            filas.append(f"{fase} & {hor} & " + " & ".join(f(r[c], 2) for c in v) + r"\\")
        r = b[b.Fase == fase][v].mean()
        filas.append(rf"\textbf{{{fase}}} & \textbf{{Todo}} & " +
                     " & ".join(rf"\textbf{{{f(r[c], 2)}}}" for c in v) + r"\\ \midrule")
    filas[-1] = filas[-1].replace(r"\\ \midrule", r"\\")
    ctx["tablaDesc"] = "\n".join(filas)

    # ------------------------------------------------------------- autocorrelación
    dd = d.assign(Activo=(d.Fase == "Activo").astype(int))
    m_raw = smf.ols("T_op_int ~ T_aire_ext + Activo", dd).fit()
    ctx["DWraw"] = f(durbin_watson(m_raw.resid), 3)
    rho = np.corrcoef(m_raw.resid[:-1], m_raw.resid[1:])[0, 1]
    ctx["rhoRaw"] = f(rho, 3)

    # ------------------------------------------------------------- M1 regresión simple
    x = b.T_aire_ext.to_numpy(); y = b.T_op_int.to_numpy(); n = len(y)
    Sx, Sy, Sxx_r, Sxy_r, Syy_r = x.sum(), y.sum(), (x**2).sum(), (x*y).sum(), (y**2).sum()
    Sxx = Sxx_r - Sx**2 / n; Sxy = Sxy_r - Sx*Sy / n; Syy = Syy_r - Sy**2 / n
    R1 = Regresion(np.column_stack([np.ones(n), x]), y, ["b0", "b1"])
    assert np.isclose(R1["b"][1], Sxy / Sxx)
    ctx.update(M1n=n, M1Sx=f(Sx, 3), M1Sy=f(Sy, 3), M1Sxx_r=f(Sxx_r, 3), M1Sxy_r=f(Sxy_r, 3),
               M1Syy_r=f(Syy_r, 3), M1xb=f(Sx/n, 4), M1yb=f(Sy/n, 4), M1Sxx=f(Sxx, 4),
               M1Sxy=f(Sxy, 4), M1Syy=f(Syy, 4), M1bcero=f(R1["b"][0], 4), M1buno=f(R1["b"][1], 4),
               M1R=f(R1["R2"], 4), M1Ra=f(R1["R2a"], 4), M1s=f(R1["sigma"], 3),
               M1anova=tabla_anova_reg(R1), M1coef=tabla_coef(R1, [r"$\beta_0$", r"$\beta_1$ ($T_{ext}$)"]),
               M1SSR=f(R1["SSR"], 4), M1SSE=f(R1["SSE"], 4), M1MSE=f(R1["MSE"], 4),
               M1F=f(R1["F0"], 2), M1Fc=f(R1["Fcrit"], 3), M1t=f(R1["t0"][1], 3),
               M1seb=f(R1["se"][1], 4), M1tc=f(R1["tcrit"], 4),
               M1icA=f(R1["ic"][1, 0], 4), M1icB=f(R1["ic"][1, 1], 4),
               M1DW=f(durbin_watson(R1["e"]), 3))

    # ------------------------------------------------------------- M2 regresión múltiple con indicadora
    z = b.Activo.to_numpy()
    X2 = np.column_stack([np.ones(n), x, z])
    R2 = Regresion(X2, y, ["b0", "b1", "b2"])
    X2i = np.column_stack([X2, x*z])
    R2i = Regresion(X2i, y, ["b0", "b1", "b2", "b3"])
    ex_inter = suma_cuadrados_extra(R2i, R2)
    ex_activo = suma_cuadrados_extra(R2, R1)
    nom2 = [r"$\beta_0$", r"$\beta_1$ ($T_{ext}$)", r"$\beta_2$ (Activo)"]
    ctx.update(M2XtX=matriz(R2["XtX"], 3), M2Xty=vector(R2["Xty"], 3), M2C=matriz(R2["C"], 6),
               M2b=vector(R2["b"], 4), M2bcero=f(R2["b"][0], 4), M2buno=f(R2["b"][1], 4),
               M2bdos=f(R2["b"][2], 4), M2yty=f(R2["yty"], 3),
               M2anova=tabla_anova_reg(R2), M2coef=tabla_coef(R2, nom2),
               M2SST=f(R2["SST"], 4), M2SSR=f(R2["SSR"], 4), M2SSE=f(R2["SSE"], 4),
               M2MSE=f(R2["MSE"], 4), M2F=f(R2["F0"], 2), M2Fc=f(R2["Fcrit"], 3),
               M2R=f(R2["R2"], 4), M2Ra=f(R2["R2a"], 4), M2s=f(R2["sigma"], 3),
               M2tdos=f(R2["t0"][2], 3), M2tuno=f(R2["t0"][1], 3), M2tc=f(R2["tcrit"], 4),
               M2sedos=f(R2["se"][2], 4), M2Cdd=f(R2["C"][2, 2], 6),
               M2icA=f(R2["ic"][2, 0], 3), M2icB=f(R2["ic"][2, 1], 3),
               M2PRESS=f(R2["PRESS"], 3), M2Rpred=f(R2["R2pred"], 4),
               M2DW=f(durbin_watson(R2["e"]), 3),
               M2sw=f(R2["shapiro"].statistic, 4), M2swp=f(R2["shapiro"].pvalue, 4),
               M2maxr=f(np.abs(R2["rstud"]).max(), 3), M2maxD=f(R2["D"].max(), 3),
               M2nr2=int((np.abs(R2["rstud"]) > 2).sum()), M2nr3=int((np.abs(R2["rstud"]) > 3).sum()),
               M2hlim=f(2*R2["p"]/n, 4), M2nh=int((R2["h"] > 2*R2["p"]/n).sum()),
               M2ib=f(R2i["b"][3], 4), M2ise=f(R2i["se"][3], 4), M2it=f(R2i["t0"][3], 3),
               M2ip=p(R2i["pt"][3]), M2iSSR=f(R2i["SSR"], 4), M2iMSE=f(R2i["MSE"], 4),
               M2iSSx=f(ex_inter["SSextra"], 4), M2iF=f(ex_inter["F0"], 3),
               M2iFc=f(ex_inter["Fcrit"], 3), M2iFp=p(ex_inter["pF"]),
               M2aSSx=f(ex_activo["SSextra"], 4), M2aF=f(ex_activo["F0"], 2),
               M2tdos2=f(R2["t0"][2]**2, 2))
    # interpretación: dos rectas paralelas
    ctx["M2bcB"] = f(R2["b"][0], 3); ctx["M2bcA"] = f(R2["b"][0] + R2["b"][2], 3)
    # predicción a T_ext = 0 °C y 12 °C
    for tag, t in [("cero", 0.0), ("doce", 12.0)]:
        for fase, zz in [("B", 0), ("A", 1)]:
            r = R2.en_punto([1, t, zz])
            ctx[f"M2y{tag}{fase}"] = f(r["y0"], 2)
            ctx[f"M2m{tag}{fase}"] = f"[{f(r['ic_media'][0], 2)};\\ {f(r['ic_media'][1], 2)}]"
            ctx[f"M2p{tag}{fase}"] = f"[{f(r['ic_pred'][0], 2)};\\ {f(r['ic_pred'][1], 2)}]"

    rh = pd.Series(R2["e"]).groupby(b.Horario.to_numpy()).mean()
    ctx.update(RhMan=f(rh["Mañana"], 2), RhTar=f(rh["Tarde"], 2), RhNoc=f(rh["Noche"], 2))
    # modelo con horario (sensibilidad)
    mh = smf.ols("T_op_int ~ T_aire_ext + Activo + C(Horario)", b).fit()
    ctx["MHb"] = f(mh.params["Activo"], 3); ctx["MHR"] = f(mh.rsquared, 4)
    ctx["MHic"] = f"[{f(mh.conf_int().loc['Activo', 0], 3)};\\ {f(mh.conf_int().loc['Activo', 1], 3)}]"
    ctx["MHbt"] = f(mh.params["T_aire_ext"], 3)
    # errores estándar robustos a autocorrelación (Newey-West), sensibilidad
    mnw = smf.ols("T_op_int ~ T_aire_ext + Activo", b).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    ctx["NWse"] = f(mnw.bse["Activo"], 4)
    ctx["NWic"] = f"[{f(mnw.conf_int().loc['Activo', 0], 3)};\\ {f(mnw.conf_int().loc['Activo', 1], 3)}]"

    # ------------------------------------------------------------- M3 mecanismo (fase activa)
    a = b[b.Fase == "Activo"].reset_index(drop=True)
    X3 = np.column_stack([np.ones(len(a)), a.T_piso_A, a.T_aire_ext])
    R3 = Regresion(X3, a.T_op_int, ["b0", "b1", "b2"])
    R3s = Regresion(X3[:, [0, 2]], a.T_op_int, ["b0", "b2"])
    ex_piso = suma_cuadrados_extra(R3, R3s)
    ctx.update(M3n=len(a), M3anova=tabla_anova_reg(R3),
               M3coef=tabla_coef(R3, [r"$\beta_0$", r"$\beta_1$ ($T_{piso,A}$)", r"$\beta_2$ ($T_{ext}$)"]),
               M3bcero=f(R3["b"][0], 4), M3buno=f(R3["b"][1], 4), M3bdos=f(R3["b"][2], 4),
               M3R=f(R3["R2"], 4), M3Ra=f(R3["R2a"], 4), M3s=f(R3["sigma"], 3),
               M3F=f(R3["F0"], 2), M3RsoloExt=f(R3s["R2"], 4),
               M3xSS=f(ex_piso["SSextra"], 3), M3xF=f(ex_piso["F0"], 2),
               M3DW=f(durbin_watson(R3["e"]), 3), M3maxD=f(R3["D"].max(), 3),
               M3r=f(np.corrcoef(a.T_piso_A, a.T_aire_ext)[0, 1], 3))
    # piso vs tubería
    at = a.dropna(subset=["T_tub_ing"])
    R4 = Regresion(np.column_stack([np.ones(len(at)), at.T_tub_ing, at.T_aire_ext]), at.T_piso_A, "abc")
    ctx.update(M4n=len(at), M4bcero=f(R4["b"][0], 3), M4buno=f(R4["b"][1], 3), M4bdos=f(R4["b"][2], 3),
               M4R=f(R4["R2"], 4), M4tuno=f(R4["t0"][1], 2), M4tdos=f(R4["t0"][2], 2))

    # ------------------------------------------------------------- ANOVA
    m1f = smf.ols("T_op_int ~ C(Fase)", b).fit()
    t1 = sm.stats.anova_lm(m1f)
    ctx["A1tabla"] = tabla_anova_sm(t1, {"C(Fase)": "Fase (Basal / Activo)", "Residual": "Error"})
    medias = b.groupby("Fase").T_op_int.agg(["mean", "std", "count"])
    ctx.update(A1mB=f(medias.loc["Basal", "mean"], 3), A1mA=f(medias.loc["Activo", "mean"], 3),
               A1sB=f(medias.loc["Basal", "std"], 3), A1sA=f(medias.loc["Activo", "std"], 3),
               A1dif=f(medias.loc["Activo", "mean"] - medias.loc["Basal", "mean"], 3),
               A1F=f(t1.loc["C(Fase)", "F"], 2), A1Fc=f(stats.f.ppf(0.95, 1, len(b)-2), 3))
    tt = stats.ttest_ind(b[b.Fase == "Activo"].T_op_int, b[b.Fase == "Basal"].T_op_int)
    ctx["A1t"] = f(tt.statistic, 3); ctx["A1t2"] = f(tt.statistic**2, 2)
    # regresión con solo la indicadora = ANOVA de un factor
    Rz = Regresion(np.column_stack([np.ones(n), z]), y, "ab")
    ctx["A1RzF"] = f(Rz["F0"], 2); ctx["A1Rzb"] = f(Rz["b"][1], 3); ctx["A1Rzcero"] = f(Rz["b"][0], 3)

    m2f = smf.ols("T_op_int ~ C(Fase) * C(Horario)", b).fit()
    t2 = sm.stats.anova_lm(m2f, typ=2)
    ctx["A2tabla"] = tabla_anova_sm(t2, {"C(Fase)": "Fase (A)", "C(Horario)": "Horario (B)",
                                         "C(Fase):C(Horario)": "Interacción AB", "Residual": "Error"})
    ctx["A2pAB"] = p(t2.loc["C(Fase):C(Horario)", "PR(>F)"])
    ctx["A2FA"] = f(t2.loc["C(Fase)", "F"], 2); ctx["A2FB"] = f(t2.loc["C(Horario)", "F"], 2)
    ctx["A2FAB"] = f(t2.loc["C(Fase):C(Horario)", "F"], 2)
    ctx["A2nota"] = "desbalanceado" if b.groupby(["Fase", "Horario"], observed=True).size().nunique() > 1 else "balanceado"
    cel = b.groupby(["Fase", "Horario"], observed=True).T_op_int.mean().unstack()
    for hor, k in [("Mañana", "Man"), ("Tarde", "Tar"), ("Noche", "Noc")]:
        ctx[f"A2d{k}"] = f(cel.loc["Activo", hor] - cel.loc["Basal", hor], 2)

    m3f = smf.ols("T_op_int ~ C(ZONA)", a).fit()
    t3 = sm.stats.anova_lm(m3f)
    ctx["A3tabla"] = tabla_anova_sm(t3, {"C(ZONA)": "Zona", "Residual": "Error"})
    ctx["A3p"] = p(t3.loc["C(ZONA)", "PR(>F)"]); ctx["A3F"] = f(t3.loc["C(ZONA)", "F"], 2)
    tk = pairwise_tukeyhsd(a.T_op_int, a.ZONA)
    filas = []
    for row in tk.summary().data[1:]:
        g1, g2, md, padj, lo, hi, rej = row
        filas.append(rf"{g1} -- {g2} & {f(md, 3)} & [{f(lo, 3)};\ {f(hi, 3)}] & {p(padj)} & {'Sí' if rej else 'No'}\\")
    ctx["A3tukey"] = "\n".join(filas)
    mz = a.groupby("ZONA").T_op_int.mean()
    ctx.update(A3mP1=f(mz["P1"], 2), A3mP2=f(mz["P2"], 2), A3mP3=f(mz["P3"], 2))
    mzp = a.groupby("ZONA").T_piso_A.mean()
    ctx.update(A3pP1=f(mzp["P1"], 2), A3pP2=f(mzp["P2"], 2), A3pP3=f(mzp["P3"], 2))
    # zona controlando por T_ext (ANCOVA, suma de cuadrados extra)
    mzc = smf.ols("T_op_int ~ T_aire_ext + C(ZONA)", a).fit()
    mzr = smf.ols("T_op_int ~ T_aire_ext", a).fit()
    cmp = sm.stats.anova_lm(mzr, mzc)
    ctx["A3cF"] = f(cmp["F"].iloc[1], 2); ctx["A3cp"] = p(cmp["Pr(>F)"].iloc[1])

    ctx.update(M1Rpct=f(100*R1["R2"], 1), M2Rpct=f(100*R2["R2"], 1), M3Rpct=f(100*R3["R2"], 1))
    render("caso_piso_radiante.tex", ctx)

    # ------------------------------------------------------------- figuras
    # 1. Serie por bloque
    fig, ax = plt.subplots(figsize=(9.5, 3.4))
    bb = b.groupby(["Fecha", "Horario", "Fase"], observed=True)[["T_op_int", "T_aire_ext"]].mean().reset_index()
    bb["et"] = pd.to_datetime(bb.Fecha.astype(str)) + pd.to_timedelta(bb.Horario.map({"Mañana": 6, "Tarde": 13.5, "Noche": 21}).astype(float), unit="h")
    for fase, g in bb.groupby("Fase"):
        for _, gg in g.groupby(pd.to_datetime(g.Fecha.astype(str)).dt.isocalendar().week):
            pass
    tramos = [("Basal 7 d", "10–16 ago"), ("Basal 3 d", "24–26 ago"), ("Activo 14 d", "11–24 set")]
    bb2 = b.groupby(["Periodo", "Fecha", "Horario", "Fase"], observed=True)[["T_op_int", "T_aire_ext"]].mean().reset_index()
    off = 0
    xt, xl = [], []
    for per, lab in tramos:
        g = bb2[bb2.Periodo == per].sort_values(["Fecha", "Horario"])
        idx = np.arange(len(g)) + off
        c = COL[g.Fase.iloc[0]]
        ax.plot(idx, g.T_op_int, "o-", color=c, ms=3, lw=1, label=f"$T_{{op}}$ interior – {g.Fase.iloc[0]}" if per != "Basal 3 d" else None)
        ax.plot(idx, g.T_aire_ext, "s--", color=AZUL, ms=2.5, lw=0.8, alpha=0.7, label="$T$ aire exterior" if off == 0 else None)
        xt.append(idx.mean()); xl.append(f"{per}\n{lab}")
        off += len(g) + 3
        ax.axvline(off - 2, color="#cccccc", lw=0.8)
    ax.set_xticks(xt); ax.set_xticklabels(xl, fontsize=8)
    ax.set_ylabel("Temperatura (°C)")
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    guardar(fig, "caso_serie.png")

    # 2. Dispersión con dos rectas (M2) y recta única (M1)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    xs = np.linspace(b.T_aire_ext.min() - 0.5, b.T_aire_ext.max() + 0.5, 100)
    for fase, zz in [("Basal", 0), ("Activo", 1)]:
        g = b[b.Fase == fase]
        ax.plot(g.T_aire_ext, g.T_op_int, "o", color=COL[fase], ms=4, alpha=0.6, label=f"{fase} (n = {len(g)})")
        ax.plot(xs, R2["b"][0] + R2["b"][1]*xs + R2["b"][2]*zz, color=COL[fase], lw=2)
    ax.plot(xs, R1["b"][0] + R1["b"][1]*xs, "--", color=AZUL, lw=1.3, label="Recta única (modelo 1)")
    ax.annotate("", xy=(0, R2["b"][0] + R2["b"][2]), xytext=(0, R2["b"][0]),
                arrowprops=dict(arrowstyle="<->", color="black", lw=1))
    ax.text(0.3, R2["b"][0] + R2["b"][2]/2, fr"$\hat\beta_2 = {R2['b'][2]:.2f}$ °C", fontsize=9, va="center")
    ax.set_xlabel("Temperatura del aire exterior, $T_{ext}$ (°C)")
    ax.set_ylabel("Temperatura operativa interior, $T_{op}$ (°C)")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    guardar(fig, "caso_rectas.png")

    # 3. Residuos M2
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.0))
    stats.probplot(R2["rstud"], dist="norm", plot=ax[0])
    ax[0].get_lines()[0].set(color=AZUL, marker="o", ms=3); ax[0].get_lines()[1].set(color=GRIS)
    ax[0].set_title("Probabilidad normal", fontsize=10); ax[0].set_xlabel("Cuantil teórico"); ax[0].set_ylabel("Residuo studentizado")
    for fase in ["Basal", "Activo"]:
        mk = b.Fase.to_numpy() == fase
        ax[1].plot(R2["yhat"][mk], R2["rstud"][mk], "o", color=COL[fase], ms=3, alpha=0.7, label=fase)
    ax[1].axhline(0, color=GRIS); ax[1].axhline(2, color=GRIS, ls=":"); ax[1].axhline(-2, color=GRIS, ls=":")
    ax[1].set_title(r"Residuo vs. $\hat y$", fontsize=10); ax[1].set_xlabel(r"$\hat y$ (°C)"); ax[1].legend(fontsize=7, frameon=False)
    hor_col = {"Mañana": AZUL, "Tarde": NARANJA, "Noche": VERDE}
    for hor in ["Mañana", "Tarde", "Noche"]:
        mk = (b.Horario == hor).to_numpy()
        ax[2].plot(np.where(mk)[0], R2["rstud"][mk], "o", color=hor_col[hor], ms=3, label=hor)
    ax[2].axhline(0, color=GRIS)
    ax[2].set_title("Residuo vs. orden (bloque)", fontsize=10); ax[2].set_xlabel("Bloque"); ax[2].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    guardar(fig, "caso_residuos.png")

    # 4. Mecanismo: T_op vs T_piso_A (activo)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    sc = ax[0].scatter(a.T_piso_A, a.T_op_int, c=a.T_aire_ext, cmap="coolwarm", s=16)
    fig.colorbar(sc, ax=ax[0], label="$T_{ext}$ (°C)")
    ax[0].set_xlabel("Temperatura del piso radiante, $T_{piso,A}$ (°C)"); ax[0].set_ylabel("$T_{op}$ interior (°C)")
    ax[0].set_title("Fase activa", fontsize=10)
    ax[1].plot(R3["yhat"], a.T_op_int, "o", color=ROJO, ms=3, alpha=0.7)
    lim = [a.T_op_int.min() - 0.5, a.T_op_int.max() + 0.5]
    ax[1].plot(lim, lim, color=GRIS); ax[1].set_xlim(lim); ax[1].set_ylim(lim)
    ax[1].set_xlabel(r"$\hat y$ del modelo 3 (°C)"); ax[1].set_ylabel("$T_{op}$ observada (°C)")
    ax[1].set_title(fr"$R^2 = {R3['R2']:.3f}$", fontsize=10)
    fig.tight_layout()
    guardar(fig, "caso_mecanismo.png")

    # 5. ANOVA: interacción Fase x Horario y cajas
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    for fase in ["Basal", "Activo"]:
        ax[0].plot(["Mañana", "Tarde", "Noche"], cel.loc[fase, ["Mañana", "Tarde", "Noche"]], "o-", color=COL[fase], label=fase)
    ax[0].set_ylabel("Media de $T_{op}$ (°C)"); ax[0].set_title("Gráfica de interacción", fontsize=10); ax[0].legend(frameon=False, fontsize=8)
    datos_box = [b[(b.Fase == fz) & (b.Horario == h)].T_op_int for fz in ["Basal", "Activo"] for h in ["Mañana", "Tarde", "Noche"]]
    bp = ax[1].boxplot(datos_box, patch_artist=True, widths=0.6,
                       tick_labels=["B-M", "B-T", "B-N", "A-M", "A-T", "A-N"], medianprops=dict(color="black"))
    for i, box in enumerate(bp["boxes"]):
        box.set(facecolor=(COL["Basal"] if i < 3 else COL["Activo"]), alpha=0.45)
    ax[1].set_title("Distribución por fase y horario", fontsize=10); ax[1].set_ylabel("$T_{op}$ (°C)")
    fig.tight_layout()
    guardar(fig, "caso_anova.png")
    return ctx


if __name__ == "__main__":
    c = main()
    print({k: v for k, v in c.items() if "tabla" not in k and "anova" not in k and "coef" not in k
           and not str(v).startswith(r"\begin")})
