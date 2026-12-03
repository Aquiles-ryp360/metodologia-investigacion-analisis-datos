"""Solucionario del capítulo 10 de Montgomery, Diseño y análisis de
experimentos, 2.ª ed. (Limusa, 2004): Ejemplo 10-1 y problemas 10-1 a 10-9,
10-12 y 10-13. Los datos están en datos/*.csv, copiados de las tablas del libro.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

from estilo import DATOS, AZUL, GRIS, ROJO, NARANJA, guardar
from regresion import Regresion, suma_cuadrados_extra
from tex import f, p, matriz, vector, tabla_anova_reg, tabla_coef, tabla_residuos, render


def comunes(ctx, pre, R, nombres, d=4):
    """Pone en ctx los resultados estándar de una regresión con prefijo pre."""
    ctx[pre + "anova"] = tabla_anova_reg(R, d)
    ctx[pre + "coef"] = tabla_coef(R, nombres, d)
    ctx[pre + "res"] = tabla_residuos(R)
    for j in range(R["p"]):
        ctx[f"{pre}b{j}"] = f(R["b"][j], d)
        ctx[f"{pre}se{j}"] = f(R["se"][j], d)
        ctx[f"{pre}t{j}"] = f(R["t0"][j], 3)
        ctx[f"{pre}pt{j}"] = p(R["pt"][j])
        ctx[f"{pre}icA{j}"] = f(R["ic"][j, 0], d)
        ctx[f"{pre}icB{j}"] = f(R["ic"][j, 1], d)
        ctx[f"{pre}C{j}"] = f(R["C"][j, j], 6)
    for k in ["SSE", "SST", "SSR", "MSE", "MSR", "sigma", "R2", "R2a", "PRESS", "R2pred", "yty"]:
        ctx[pre + k] = f(R[k], d)
    ctx[pre + "F"] = f(R["F0"], 2)
    ctx[pre + "Fc"] = f(R["Fcrit"], 3)
    ctx[pre + "pF"] = p(R["pF"])
    ctx[pre + "tc"] = f(R["tcrit"], 3)
    ctx[pre + "n"] = R["n"]
    ctx[pre + "gl"] = R["n"] - R["p"]
    ctx[pre + "k"] = R["k"]
    ctx[pre + "XtX"] = matriz(R["XtX"], 2 if np.abs(R["XtX"]).max() < 1e5 else 0)
    ctx[pre + "Xty"] = vector(R["Xty"], 3)
    ctx[pre + "bvec"] = vector(R["b"], 5)
    ctx[pre + "sw"] = f(R["shapiro"].statistic, 4)
    ctx[pre + "swp"] = f(R["shapiro"].pvalue, 4)
    ctx[pre + "maxr"] = f(np.abs(R["rstud"]).max(), 3)
    ctx[pre + "imaxr"] = int(np.abs(R["rstud"]).argmax()) + 1
    ctx[pre + "maxD"] = f(R["D"].max(), 3)
    ctx[pre + "imaxD"] = int(R["D"].argmax()) + 1
    ctx[pre + "maxtR"] = f(np.abs(R["tR"]).max(), 3)
    ctx[pre + "imaxtR"] = int(np.abs(R["tR"]).argmax()) + 1
    ctx[pre + "hlim"] = f(2 * R["p"] / R["n"], 3)


def sumas_simple(ctx, pre, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    dx = 0 if np.all(x == np.round(x)) else 4
    dy = 0 if np.all(y == np.round(y)) else 4
    dxy = 0 if dx == dy == 0 else 4
    Sx, Sy = x.sum(), y.sum()
    Sxx = (x**2).sum() - Sx**2 / n
    Sxy = (x*y).sum() - Sx*Sy / n
    Syy = (y**2).sum() - Sy**2 / n
    ctx.update({pre + "Sx": f(Sx, dx), pre + "Sy": f(Sy, dy), pre + "Sxx_r": f((x**2).sum(), dx),
                pre + "Sxy_r": f((x*y).sum(), dxy), pre + "Syy_r": f((y**2).sum(), dy),
                pre + "xb": f(Sx/n, 4), pre + "yb": f(Sy/n, 4), pre + "Sxx": f(Sxx, 4),
                pre + "Sxy": f(Sxy, 4), pre + "Syy": f(Syy, 4), pre + "b1h": f(Sxy/Sxx, 5),
                pre + "b0h": f(Sy/n - Sxy/Sxx*Sx/n, 4), pre + "SSRh": f(Sxy**2/Sxx, 4)})


def fig_residuos(R, nombre, titulo, xreg=None, xlab=None):
    nc = 3 if xreg is not None else 2
    fig, ax = plt.subplots(1, nc, figsize=(3.3*nc, 2.9))
    stats.probplot(R["e"], dist="norm", plot=ax[0])
    ax[0].get_lines()[0].set(color=AZUL, marker="o", ms=4); ax[0].get_lines()[1].set(color=GRIS)
    ax[0].set_title("Probabilidad normal", fontsize=9); ax[0].set_xlabel("Cuantil teórico"); ax[0].set_ylabel("Residuo $e_i$")
    ax[1].plot(R["yhat"], R["e"], "o", color=AZUL, ms=4); ax[1].axhline(0, color=GRIS)
    ax[1].set_title(r"$e_i$ vs. $\hat y_i$", fontsize=9); ax[1].set_xlabel(r"$\hat y$")
    if xreg is not None:
        ax[2].plot(xreg, R["e"], "o", color=AZUL, ms=4); ax[2].axhline(0, color=GRIS)
        ax[2].set_title(f"$e_i$ vs. {xlab}", fontsize=9); ax[2].set_xlabel(xlab)
    fig.suptitle(titulo, fontsize=10, y=1.02)
    fig.tight_layout()
    guardar(fig, nombre)


def fig_recta(R, x, y, nombre, xlab, ylab):
    x = np.asarray(x, float)
    xs = np.linspace(x.min() - 0.05*np.ptp(x), x.max() + 0.05*np.ptp(x), 100)
    ys = R["b"][0] + R["b"][1]*xs
    C, s2, tc = R["C"], R["sigma2"], R["tcrit"]
    v = C[0, 0] + 2*C[0, 1]*xs + C[1, 1]*xs**2
    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    ax.fill_between(xs, ys - tc*np.sqrt(s2*(1+v)), ys + tc*np.sqrt(s2*(1+v)), color=NARANJA, alpha=0.15, label="Predicción 95 %")
    ax.fill_between(xs, ys - tc*np.sqrt(s2*v), ys + tc*np.sqrt(s2*v), color=AZUL, alpha=0.25, label="IC 95 % de la media")
    ax.plot(xs, ys, color=AZUL, lw=2, label=fr"$\hat y={R['b'][0]:.3f}{R['b'][1]:+.3f}x$")
    ax.plot(x, y, "o", color=ROJO, ms=5, label="Datos")
    ax.set_xlabel(xlab); ax.set_ylabel(ylab); ax.legend(fontsize=7, frameon=False)
    guardar(fig, nombre)


def main():
    ctx = {}

    # ---------------- Ejemplo 10-1: viscosidad
    v = pd.read_csv(DATOS / "viscosidad.csv")
    X = np.column_stack([np.ones(len(v)), v.x1_temperatura, v.x2_alimentacion])
    E = Regresion(X, v.y_viscosidad, ["b0", "b1", "b2"])
    comunes(ctx, "E", E, [r"$\beta_0$", r"$\beta_1$ (temperatura)", r"$\beta_2$ (alimentación)"])
    ctx["EC"] = matriz(E["C"], 6)
    Er = Regresion(X[:, :2], v.y_viscosidad, "ab")
    ex = suma_cuadrados_extra(E, Er)
    ctx.update(ESSx=f(ex["SSextra"], 2), EFx=f(ex["F0"], 2), ESSR1=f(Er["SSR"], 2), EFxc=f(ex["Fcrit"], 3))
    pt = E.en_punto([1, 95, 10])
    ctx.update(Ey0=f(pt["y0"], 2), Ev0=f(pt["v"], 5), Emed=f"[{f(pt['ic_media'][0], 2)};\\ {f(pt['ic_media'][1], 2)}]",
               Epred=f"[{f(pt['ic_pred'][0], 2)};\\ {f(pt['ic_pred'][1], 2)}]")

    # ---------------- 10-1: papel
    d = pd.read_csv(DATOS / "p10_01_papel.csv")
    X = np.column_stack([np.ones(len(d)), d.madera_dura_pct])
    A = Regresion(X, d.resistencia, ["b0", "b1"])
    comunes(ctx, "A", A, [r"$\beta_0$", r"$\beta_1$"])
    sumas_simple(ctx, "A", d.madera_dura_pct, d.resistencia)
    fig_recta(A, d.madera_dura_pct, d.resistencia, "p10_01_recta.png", "Madera dura (%)", "Resistencia a la tensión")
    fig_residuos(A, "p10_03_residuos.png", "Problema 10-3", d.madera_dura_pct, "% madera dura")
    lof = A.falta_de_ajuste(d.madera_dura_pct)
    ctx.update(Lm=lof["m"], LSSPE=f(lof["SSPE"], 4), LSSLOF=f(lof["SSLOF"], 4), LglPE=lof["gl_PE"],
               LglLOF=lof["gl_LOF"], LMSPE=f(lof["MSPE"], 4), LMSLOF=f(lof["MSLOF"], 4),
               LF=f(lof["F0"], 3), LFc=f(lof["Fcrit"], 3), LpF=p(lof["pF"]))
    grupos = d.groupby("madera_dura_pct").resistencia
    filas = []
    for xv, g in grupos:
        dev = ((g - g.mean())**2).sum()
        filas.append(rf"{xv:g} & {', '.join(str(int(t)) for t in g)} & {len(g)} & {f(g.mean(), 3)} & {f(dev, 4)}\\")
    ctx["Ltabla"] = "\n".join(filas)

    # ---------------- 10-2: oxígeno
    o = pd.read_csv(DATOS / "p10_02_oxigeno.csv")
    X = np.column_stack([np.ones(len(o)), o.contaminacion_ppm])
    B = Regresion(X, o.pureza_pct, ["b0", "b1"])
    comunes(ctx, "B", B, [r"$\beta_0$", r"$\beta_1$"])
    sumas_simple(ctx, "B", o.contaminacion_ppm, o.pureza_pct)
    fig_recta(B, o.contaminacion_ppm, o.pureza_pct, "p10_02_recta.png", "Contaminación (ppm)", "Pureza (%)")
    fig_residuos(B, "p10_04_residuos.png", "Problema 10-4", o.contaminacion_ppm, "contaminación (ppm)")
    ctx["Bobs"] = f(o.pureza_pct.iloc[int(np.abs(B["tR"]).argmax())], 1)
    ctx["Bxobs"] = f(o.contaminacion_ppm.iloc[int(np.abs(B["tR"]).argmax())], 2)
    ctx["Btcrit"] = f(stats.t.ppf(1 - 0.05/(2*B["n"]), B["n"] - B["p"] - 1), 3)

    # ---------------- 10-6: cojinete
    c = pd.read_csv(DATOS / "p10_06_cojinete.csv")
    X = np.column_stack([np.ones(len(c)), c.viscosidad, c.carga])
    Cj = Regresion(X, c.desgaste, ["b0", "b1", "b2"])
    comunes(ctx, "C", Cj, [r"$\beta_0$", r"$\beta_1$ (viscosidad)", r"$\beta_2$ (carga)"])
    ctx["CCm"] = matriz(Cj["C"], 7)
    ctx["Cr12"] = f(np.corrcoef(c.viscosidad, c.carga)[0, 1], 3)
    for j, nom in [(1, "visc"), (2, "carga")]:
        Rs = Regresion(np.column_stack([np.ones(len(c)), X[:, j]]), c.desgaste, "ab")
        ctx[f"C{nom}b"] = f(Rs["b"][1], 4); ctx[f"C{nom}t"] = f(Rs["t0"][1], 3)
        ctx[f"C{nom}p"] = p(Rs["pt"][1]); ctx[f"C{nom}R"] = f(Rs["R2"], 4)

    # ---------------- 10-7 y 10-8: motor
    m = pd.read_csv(DATOS / "p10_07_motor.csv")
    X = np.column_stack([np.ones(len(m)), m.rpm, m.octanaje, m.compresion])
    D = Regresion(X, m.potencia, ["b0", "b1", "b2", "b3"])
    comunes(ctx, "D", D, [r"$\beta_0$", r"$\beta_1$ (rpm)", r"$\beta_2$ (octanaje)", r"$\beta_3$ (compresión)"])
    fig_residuos(D, "p10_08_residuos.png", "Problema 10-8")
    fig, ax = plt.subplots(1, 3, figsize=(9.6, 2.8))
    for a_, col, lab in zip(ax, ["rpm", "octanaje", "compresion"], ["rpm", "octanaje", "compresión"]):
        a_.plot(m[col], D["e"], "o", color=AZUL, ms=4); a_.axhline(0, color=GRIS); a_.set_xlabel(lab)
    ax[0].set_ylabel("Residuo $e_i$"); fig.tight_layout(); guardar(fig, "p10_08_regresores.png")
    ctx["Dpotmax"] = int(m.potencia.max())

    # ---------------- 10-9: codificación
    r = pd.read_csv(DATOS / "p10_09_rendimiento.csv")
    c1, c2 = r.concentracion, r.temperatura
    Xa = np.column_stack([np.ones(8), c1, c2])
    Xc = np.column_stack([np.ones(8), (c1 - 1.5)/0.5, (c2 - 165)/15])
    Xd = np.column_stack([np.ones(8), (c1 - 1.0)/1.0, (c2 - 150)/30])
    Ra, Rc, Rd = (Regresion(XX, r.rendimiento, "abc") for XX in (Xa, Xc, Xd))
    ctx.update(GXa=matriz(Xa, 2), GXtXa=matriz(Ra["XtX"], 0), GXtXc=matriz(Rc["XtX"], 0),
               GXtXd=matriz(Rd["XtX"], 0), GXc=matriz(Xc, 0), GXd=matriz(Xd, 0),
               GCa=matriz(Ra["C"], 5), GCc=matriz(Rc["C"], 4), GCd=matriz(Rd["C"], 4),
               Gba=vector(Ra["b"], 4), Gbc=vector(Rc["b"], 4), Gbd=vector(Rd["b"], 4),
               GSSE=f(Rc["SSE"], 3), GR2=f(Rc["R2"], 4))
    comunes(ctx, "G", Rc, [r"$\beta_0$", r"$\beta_1$ (concentración)", r"$\beta_2$ (temperatura)"])
    # coeficientes naturales desde los codificados
    b0c, b1c, b2c = Rc["b"]
    ctx.update(Gnat1=f(b1c/0.5, 4), Gnat2=f(b2c/15, 4), Gnat0=f(b0c - b1c*1.5/0.5 - b2c*165/15, 4))

    # ---------------- 10-12 y 10-13: segundo orden
    q = pd.read_csv(DATOS / "p10_12_cuadratico.csv")
    x1, x2 = q.x1, q.x2
    Xq = np.column_stack([np.ones(len(q)), x1, x2, x1**2, x2**2, x1*x2])
    Q = Regresion(Xq, q.y, list(range(6)))
    noms = [r"$\beta_0$", r"$\beta_1$", r"$\beta_2$", r"$\beta_{11}$", r"$\beta_{22}$", r"$\beta_{12}$"]
    comunes(ctx, "Q", Q, noms)
    Ql = Regresion(Xq[:, :3], q.y, "abc")
    exq = suma_cuadrados_extra(Q, Ql)
    ctx.update(QlSSR=f(Ql["SSR"], 4), QlR2=f(Ql["R2"], 4), QxSS=f(exq["SSextra"], 4),
               QxF=f(exq["F0"], 3), QxFc=f(exq["Fcrit"], 3), QxpF=p(exq["pF"]))
    lofq = Q.falta_de_ajuste(np.column_stack([x1, x2]))
    ctx.update(QLm=lofq["m"], QLSSPE=f(lofq["SSPE"], 3), QLSSLOF=f(lofq["SSLOF"], 3),
               QLF=f(lofq["F0"], 3), QLFc=f(lofq["Fcrit"], 3), QLgl1=lofq["gl_LOF"], QLgl2=lofq["gl_PE"])
    # suma de cuadrados extra de cada término cuadrático por separado
    filas = []
    for j, nom in [(3, r"$x_1^2$"), (4, r"$x_2^2$"), (5, r"$x_1x_2$")]:
        cols = [i for i in range(6) if i != j]
        Rr = Regresion(Xq[:, cols], q.y, cols)
        e1 = suma_cuadrados_extra(Q, Rr)
        filas.append(rf"{nom} & {f(e1['SSextra'], 3)} & {f(e1['F0'], 3)} & {p(e1['pF'])} & {f(Q['t0'][j]**2, 3)}\\")
    ctx["Qxtabla"] = "\n".join(filas)
    Qr = Regresion(Xq[:, [0, 1, 2, 4]], q.y, "abcd")
    ctx.update(QrR2=f(Qr["R2"], 4), QrR2a=f(Qr["R2a"], 4), QrMSE=f(Qr["MSE"], 3),
               Qrb=", ".join(f(b_, 3) for b_ in Qr["b"]), QrPRESS=f(Qr["PRESS"], 1), QPRESS1=f(Q["PRESS"], 1))
    ctx["Qmaxh"] = f(Q["h"].max(), 3); ctx["Qimaxh"] = int(Q["h"].argmax()) + 1

    render("solucionario_cap10.tex", ctx)
    return ctx


if __name__ == "__main__":
    c = main()
    print({k: v for k, v in c.items() if not str(v).startswith(r"\begin")})
