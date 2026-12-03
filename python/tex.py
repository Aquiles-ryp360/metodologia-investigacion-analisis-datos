"""Utilidades para pasar resultados de Python al documento LaTeX.

Las plantillas (documento/plantillas/*.tex) llevan marcadores @@clave@@.
`render` los reemplaza por los valores calculados y guarda el resultado en
documento/generado/. Así ningún número del documento se escribe a mano.
"""
import re
import numpy as np
from estilo import RAIZ

PLANT = RAIZ / "documento" / "plantillas"
GEN = RAIZ / "documento" / "generado"
GEN.mkdir(parents=True, exist_ok=True)


def f(x, d=4):
    """Número con d decimales y signo menos tipográfico."""
    if x is None:
        return "--"
    if isinstance(x, (int, np.integer)):
        return f"{x}"
    x = float(x)
    if x != 0 and (abs(x) < 10**(-d) or abs(x) >= 1e7):
        m, e = f"{x:.{max(d-1, 2)}e}".split("e")
        return rf"\ensuremath{{{m}\times10^{{{int(e)}}}}}"
    s = f"{x:,.{d}f}".replace(",", r"\,")
    return s.replace("-", r"\ensuremath{-}")


def p(x):
    """Valor P legible."""
    return r"<0.0001" if x < 1e-4 else f"{x:.4f}"


def matriz(M, d=4):
    M = np.atleast_2d(M)
    filas = [" & ".join(f(v, d) for v in fila) for fila in M]
    return r"\begin{bmatrix}" + r"\\ ".join(filas) + r"\end{bmatrix}"


def vector(v, d=4):
    return matriz(np.asarray(v).reshape(-1, 1), d)


def tabla_anova_reg(R, d=4, titulo=None):
    """Tabla 10-6 de Montgomery con los valores de R (objeto Regresion)."""
    k, n, p_ = R["k"], R["n"], R["p"]
    return rf"""\begin{{tabular}}{{lrrrrr}}
\toprule
Fuente de variación & Suma de cuadrados & g.l. & Cuadrado medio & $F_0$ & Valor $P$\\
\midrule
Regresión & {f(R['SSR'], d)} & {k} & {f(R['MSR'], d)} & {f(R['F0'], 2)} & {p(R['pF'])}\\
Error o residual & {f(R['SSE'], d)} & {n-p_} & {f(R['MSE'], d)} & & \\
Total & {f(R['SST'], d)} & {n-1} & & & \\
\bottomrule
\end{{tabular}}"""


def tabla_coef(R, nombres, d=4):
    filas = []
    for j, nom in enumerate(nombres):
        filas.append(rf"{nom} & {f(R['b'][j], d)} & {f(R['se'][j], d)} & {f(R['t0'][j], 3)} & "
                     rf"{p(R['pt'][j])} & [{f(R['ic'][j, 0], d)};\ {f(R['ic'][j, 1], d)}]\\")
    return (r"""\begin{tabular}{lrrrrc}
\toprule
Parámetro & $\hat\beta_j$ & $se(\hat\beta_j)$ & $t_0$ & Valor $P$ & IC 95\,\%\\
\midrule
""" + "\n".join(filas) + "\n" + r"""\bottomrule
\end{tabular}""")


def tabla_residuos(R, d=3, max_filas=None):
    n = R["n"]
    y = np.asarray(R.y, float)
    idx = range(n) if max_filas is None else range(min(n, max_filas))
    filas = [rf"{i+1} & {f(y[i], 2)} & {f(R['yhat'][i], d)} & "
             rf"{f(R['e'][i], d)} & {f(R['h'][i], 3)} & {f(R['rstud'][i], 3)} & {R['D'][i]:.4f} & {f(R['tR'][i], 3)}\\"
             for i in idx]
    return (r"""\begin{tabular}{rrrrrrrr}
\toprule
$i$ & $y_i$ & $\hat y_i$ & $e_i$ & $h_{ii}$ & $r_i$ & $D_i$ & $t_i$ (R-student)\\
\midrule
""" + "\n".join(filas) + "\n" + r"""\bottomrule
\end{tabular}""")


def render(nombre, ctx):
    texto = (PLANT / nombre).read_text(encoding="utf-8")
    def sub(m):
        clave = m.group(1)
        if clave not in ctx:
            raise KeyError(f"{nombre}: falta @@{clave}@@")
        return str(ctx[clave])
    salida = re.sub(r"@@([A-Za-z0-9_]+)@@", sub, texto)
    # "P=<0.0001" -> "P<0.0001"
    salida = re.sub(r"=\s*<0\.0001", "<0.0001", salida)
    (GEN / nombre).write_text(salida, encoding="utf-8")
    return salida
