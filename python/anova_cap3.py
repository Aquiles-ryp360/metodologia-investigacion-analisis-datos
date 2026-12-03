"""ANOVA de un factor y su modelo de regresión: Ejemplo 3-1 de Montgomery
(resistencia a la tensión contra el peso porcentual de algodón) y sec. 3-5.1.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

from estilo import DATOS, AZUL, GRIS, ROJO, NARANJA, guardar
from regresion import Regresion
from tex import f, p, render


def main():
    g = pd.read_csv(DATOS / "algodon_resistencia.csv")
    niv = sorted(g.algodon_pct.unique())
    a = len(niv)
    grupos = [g[g.algodon_pct == v].resistencia_psi.to_numpy(float) for v in niv]
    n = len(grupos[0]); N = a*n
    yi = np.array([s.sum() for s in grupos]); ytot = yi.sum()
    SST = sum((s**2).sum() for s in grupos) - ytot**2/N
    SStr = (yi**2).sum()/n - ytot**2/N
    SSE = SST - SStr
    MStr, MSE = SStr/(a-1), SSE/(N-a)
    F0 = MStr/MSE
    ctx = dict(N=N, a=a, n=n, ytot=f(ytot, 0), ybar=f(ytot/N, 2),
               sumy2=f(sum((s**2).sum() for s in grupos), 0), sumyi2=f((yi**2).sum(), 0),
               SST=f(SST, 2), SStr=f(SStr, 2), SSE=f(SSE, 2), MStr=f(MStr, 2), MSE=f(MSE, 2),
               F0=f(F0, 2), Fc=f(stats.f.ppf(0.95, a-1, N-a), 2), pF=p(stats.f.sf(F0, a-1, N-a)),
               R2=f(SStr/SST, 4))
    filas = [rf"{v:g} & " + " & ".join(f"{int(t)}" for t in s) + rf" & {int(s.sum())} & {f(s.mean(), 1)}\\"
             for v, s in zip(niv, grupos)]
    ctx["tabla"] = "\n".join(filas)
    # LSD y Tukey
    tc = stats.t.ppf(0.975, N-a)
    ctx["LSD"] = f(tc*np.sqrt(2*MSE/n), 2); ctx["tc"] = f(tc, 3)
    q = stats.studentized_range.ppf(0.95, a, N-a)
    ctx["q"] = f(q, 2); ctx["Tal"] = f(q*np.sqrt(MSE/n), 2)
    tk = pairwise_tukeyhsd(g.resistencia_psi, g.algodon_pct)
    filas = []
    for r in tk.summary().data[1:]:
        g1, g2, md, padj, lo, hi, rej = r
        filas.append(rf"{g1} -- {g2} & {f(md, 1)} & {p(padj)} & {'Sí' if rej else 'No'}\\")
    ctx["tukey"] = "\n".join(filas)
    # supuestos
    res = np.concatenate([s - s.mean() for s in grupos])
    ctx["sw"] = f(stats.shapiro(res).statistic, 4); ctx["swp"] = f(stats.shapiro(res).pvalue, 4)
    bt = stats.bartlett(*grupos); ctx["bart"] = f(bt.statistic, 3); ctx["bartp"] = f(bt.pvalue, 4)
    # regresión polinomial (sec. 3-5.1) y partición de SS_trat
    x = g.algodon_pct.to_numpy(float); y = g.resistencia_psi.to_numpy(float)
    filas = []; prev = 0
    Rs = {}
    for deg in (1, 2, 3, 4):
        Xp = np.column_stack([x**j for j in range(deg+1)])
        R = Regresion(Xp, y, list(range(deg+1)))
        Rs[deg] = R
        inc = R["SSR"] - prev; prev = R["SSR"]
        Fi = inc/MSE
        coefs = ", ".join(f(b, 4) for b in R["b"])
        filas.append(rf"{deg} & {f(R['SSR'], 2)} & {f(inc, 2)} & {f(Fi, 2)} & {p(stats.f.sf(Fi, 1, N-a))} & {f(R['R2'], 4)}\\")
    ctx["poli"] = "\n".join(filas)
    ctx["c2"] = ", ".join(f(b, 4) for b in Rs[2]["b"])
    ctx["b2_0"], ctx["b2_1"], ctx["b2_2"] = (f(b, 4) for b in Rs[2]["b"])
    ctx["b3_0"], ctx["b3_1"], ctx["b3_2"], ctx["b3_3"] = (f(b, 4) for b in Rs[3]["b"])
    lof3 = Rs[3].falta_de_ajuste(x)
    ctx.update(L3SSLOF=f(lof3["SSLOF"], 2), L3F=f(lof3["F0"], 2), L3Fc=f(lof3["Fcrit"], 2), L3p=p(lof3["pF"]),
               L3gl=lof3["gl_LOF"], L3SSPE=f(lof3["SSPE"], 2))
    xm = np.linspace(15, 35, 2001)
    y3 = sum(Rs[3]["b"][j]*xm**j for j in range(4))
    ctx["xopt"] = f(xm[y3.argmax()], 1); ctx["yopt"] = f(y3.max(), 2)
    render("anova_cap3.tex", ctx)

    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    ax.plot(x + np.tile(np.linspace(-0.3, 0.3, n), a), y, "o", color=GRIS, ms=4, alpha=0.8, label="Observaciones")
    ax.plot(niv, [s.mean() for s in grupos], "D", color="black", ms=5, label="Medias")
    for deg, col, ls in [(2, AZUL, "--"), (3, ROJO, "-")]:
        yy = sum(Rs[deg]["b"][j]*xm**j for j in range(deg+1))
        ax.plot(xm, yy, color=col, ls=ls, lw=1.8, label=f"Ajuste {'cuadrático' if deg == 2 else 'cúbico'}")
    ax.set_xlabel("Peso porcentual del algodón (%)"); ax.set_ylabel("Resistencia (lb/pulg²)")
    ax.legend(fontsize=8, frameon=False)
    guardar(fig, "anova_algodon.png")
    return ctx


if __name__ == "__main__":
    c = main()
    print({k: v for k, v in c.items() if "\\\\" not in str(v)})
