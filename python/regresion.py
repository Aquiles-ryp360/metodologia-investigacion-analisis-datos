"""Regresión lineal por mínimos cuadrados con la notación del capítulo 10 de
Montgomery, *Diseño y análisis de experimentos* (2.ª ed., Limusa, 2004).

Todo se calcula con álgebra matricial (ecuaciones 10-12 a 10-48) para que cada
número del solucionario se pueda seguir a mano. statsmodels solo se usa en las
pruebas para comprobar los resultados.
"""
from dataclasses import dataclass, field
import numpy as np
from scipy import stats


@dataclass
class Regresion:
    X: np.ndarray                 # matriz del modelo (n x p), con columna de unos
    y: np.ndarray                 # respuesta (n)
    nombres: list                 # nombres de los p parámetros
    alfa: float = 0.05
    r: dict = field(default_factory=dict, init=False)

    def __post_init__(self):
        X, y, a = np.asarray(self.X, float), np.asarray(self.y, float), self.alfa
        n, p = X.shape
        k = p - 1
        XtX = X.T @ X                                    # ec. 10-12
        Xty = X.T @ y
        C = np.linalg.inv(XtX)
        b = C @ Xty                                      # ec. 10-13
        yhat = X @ b                                     # ec. 10-14
        e = y - yhat                                     # ec. 10-15
        yty = y @ y
        SSE = yty - b @ Xty                              # ec. 10-16 / 10-24
        sigma2 = SSE / (n - p)                           # ec. 10-17
        SST = yty - y.sum()**2 / n                       # ec. 10-25
        SSR = b @ Xty - y.sum()**2 / n                   # ec. 10-23
        MSR, MSE = SSR / k, sigma2
        F0 = MSR / MSE                                   # ec. 10-22
        R2 = SSR / SST                                   # ec. 10-26
        R2a = 1 - (n - 1) / (n - p) * (1 - R2)           # ec. 10-27
        se = np.sqrt(sigma2 * np.diag(C))                # ec. 10-29
        t0 = b / se                                      # ec. 10-30
        tcrit = stats.t.ppf(1 - a/2, n - p)
        H = X @ C @ X.T                                  # ec. 10-44
        h = np.diag(H)
        d = e / np.sqrt(sigma2)                          # ec. 10-43
        rstud = e / np.sqrt(sigma2 * (1 - h))            # ec. 10-47
        S2i = ((n - p) * sigma2 - e**2 / (1 - h)) / (n - p - 1)
        tR = e / np.sqrt(S2i * (1 - h))                  # R-student
        D = rstud**2 / p * h / (1 - h)                   # distancia de Cook
        PRESS = np.sum((e / (1 - h))**2)                 # ec. 10-48
        self.r = dict(
            n=n, p=p, k=k, XtX=XtX, Xty=Xty, C=C, b=b, yhat=yhat, e=e,
            yty=yty, SSE=SSE, sigma2=sigma2, sigma=np.sqrt(sigma2), SST=SST,
            SSR=SSR, MSR=MSR, MSE=MSE, F0=F0,
            Fcrit=stats.f.ppf(1 - a, k, n - p), pF=stats.f.sf(F0, k, n - p),
            R2=R2, R2a=R2a, se=se, t0=t0, tcrit=tcrit,
            pt=2 * stats.t.sf(np.abs(t0), n - p),
            ic=np.column_stack([b - tcrit * se, b + tcrit * se]),   # ec. 10-38
            h=h, d=d, rstud=rstud, tR=tR, D=D, PRESS=PRESS,
            R2pred=1 - PRESS / SST,
            shapiro=stats.shapiro(e) if n >= 3 else None,
        )

    def __getitem__(self, k):
        return self.r[k]

    # --- IC de la respuesta media e intervalo de predicción (10-41, 10-42)
    def en_punto(self, x0):
        x0 = np.asarray(x0, float)
        C, s2, tc = self.r["C"], self.r["sigma2"], self.r["tcrit"]
        y0 = x0 @ self.r["b"]
        v = x0 @ C @ x0
        sm, sp = np.sqrt(s2 * v), np.sqrt(s2 * (1 + v))
        return dict(y0=y0, v=v, ic_media=(y0 - tc*sm, y0 + tc*sm),
                    ic_pred=(y0 - tc*sp, y0 + tc*sp))

    # --- Falta de ajuste (sección 10-8, ec. 10-57 a 10-61)
    def falta_de_ajuste(self, grupos):
        y = np.asarray(self.y, float)
        g = np.asarray(grupos, float).reshape(len(y), -1)
        grupos = [tuple(np.round(fila, 10)) for fila in g]
        niveles = {}
        for gi, yi in zip(grupos, y):
            niveles.setdefault(gi, []).append(yi)
        m = len(niveles)
        SSPE = sum(((np.array(v) - np.mean(v))**2).sum() for v in niveles.values())
        n, p = self.r["n"], self.r["p"]
        gl_PE, gl_LOF = n - m, m - p
        SSLOF = self.r["SSE"] - SSPE
        if gl_PE <= 0 or gl_LOF <= 0:
            return dict(m=m, SSPE=SSPE, SSLOF=SSLOF, gl_PE=gl_PE, gl_LOF=gl_LOF, F0=None)
        F0 = (SSLOF / gl_LOF) / (SSPE / gl_PE)
        return dict(m=m, SSPE=SSPE, SSLOF=SSLOF, gl_PE=gl_PE, gl_LOF=gl_LOF,
                    MSPE=SSPE/gl_PE, MSLOF=SSLOF/gl_LOF, F0=F0,
                    Fcrit=stats.f.ppf(1 - self.alfa, gl_LOF, gl_PE),
                    pF=stats.f.sf(F0, gl_LOF, gl_PE))


def suma_cuadrados_extra(completo: Regresion, reducido: Regresion):
    """Método de la suma de cuadrados extra (ec. 10-34 a 10-36)."""
    r = completo["p"] - reducido["p"]
    SSextra = completo["SSR"] - reducido["SSR"]
    F0 = (SSextra / r) / completo["MSE"]
    gl2 = completo["n"] - completo["p"]
    return dict(r=r, SSextra=SSextra, F0=F0,
                Fcrit=stats.f.ppf(1 - completo.alfa, r, gl2),
                pF=stats.f.sf(F0, r, gl2))
