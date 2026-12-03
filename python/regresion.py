"""
regresion.py — Regresión lineal por mínimos cuadrados, escrita paso a paso.

Cada línea de cálculo indica la FÓRMULA que usa y su número de ecuación en
Montgomery, D. C. (2004). Diseño y análisis de experimentos, 2.ª ed., cap. 10.

Hay dos formas de hacer la misma regresión:

1. regresion_simple_a_mano(x, y)
   Para UN regresor. Usa las sumatorias que se calculan con calculadora:
   Σx, Σy, Σx², Σxy, Sxx, Sxy, β1 = Sxy/Sxx, β0 = ȳ − β1·x_media.

2. Regresion(X, y)
   Para uno o VARIOS regresores. Usa matrices:
   β = (X'X)⁻¹ X'y.
   Con un solo regresor da exactamente lo mismo que la forma 1.

Notación:
   n  = número de observaciones
   k  = número de regresores (sin contar el intercepto)
   p  = k + 1 = número de parámetros β
   X  = matriz n × p (primera columna de unos, una columna por regresor)
   y  = vector de respuestas (n)
"""
from dataclasses import dataclass, field
import numpy as np
from scipy import stats


# ============================================================================
# 1. REGRESIÓN SIMPLE CON SUMATORIAS (como se hace a mano)
# ============================================================================
def regresion_simple_a_mano(x, y, alfa=0.05):
    """Ajusta y = β0 + β1·x con las fórmulas de sumatorias."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)

    # Sumatorias básicas
    Sx, Sy = x.sum(), y.sum()                 # Σx, Σy
    Sx2, Sy2 = (x**2).sum(), (y**2).sum()     # Σx², Σy²
    Sxy_ = (x*y).sum()                        # Σxy
    xb, yb = Sx/n, Sy/n                       # x_media = Σx/n,  ȳ = Σy/n

    # Sumas corregidas
    Sxx = Sx2 - Sx**2/n                       # Sxx = Σx² − (Σx)²/n
    Sxy = Sxy_ - Sx*Sy/n                      # Sxy = Σxy − (Σx)(Σy)/n
    Syy = Sy2 - Sy**2/n                       # Syy = Σy² − (Σy)²/n = SS_T

    # Estimadores de mínimos cuadrados
    b1 = Sxy/Sxx                              # β1 = Sxy / Sxx
    b0 = yb - b1*xb                           # β0 = ȳ − β1·x_media

    # Valores ajustados y residuos
    yhat = b0 + b1*x                          # ŷi = β0 + β1·xi
    e = y - yhat                              # ei = yi − ŷi

    # Análisis de varianza
    SST = Syy                                 # SS_T = Syy
    SSR = b1*Sxy                              # SS_R = β1·Sxy
    SSE = SST - SSR                           # SS_E = SS_T − SS_R  (= Σei²)
    MSR = SSR/1                               # MS_R = SS_R / 1
    MSE = SSE/(n - 2)                         # MS_E = σ² = SS_E / (n − 2)
    F0 = MSR/MSE                              # F0 = MS_R / MS_E
    R2 = SSR/SST                              # R² = SS_R / SS_T

    # Inferencia sobre la pendiente
    se_b1 = np.sqrt(MSE/Sxx)                  # se(β1) = √(MS_E / Sxx)
    se_b0 = np.sqrt(MSE*(1/n + xb**2/Sxx))    # se(β0) = √(MS_E·(1/n + x_media²/Sxx))
    t0 = b1/se_b1                             # t0 = β1 / se(β1)
    tc = stats.t.ppf(1 - alfa/2, n - 2)       # t crítico, n − 2 g.l.
    Fc = stats.f.ppf(1 - alfa, 1, n - 2)      # F crítico, (1, n − 2) g.l.
    return dict(n=n, Sx=Sx, Sy=Sy, Sx2=Sx2, Sy2=Sy2, Sxy_=Sxy_, xb=xb, yb=yb,
                Sxx=Sxx, Sxy=Sxy, Syy=Syy, b0=b0, b1=b1, yhat=yhat, e=e,
                SST=SST, SSR=SSR, SSE=SSE, MSR=MSR, MSE=MSE, F0=F0, R2=R2,
                se_b1=se_b1, se_b0=se_b0, t0=t0, tc=tc, Fc=Fc,
                pF=stats.f.sf(F0, 1, n - 2), pt=2*stats.t.sf(abs(t0), n - 2),
                ic_b1=(b1 - tc*se_b1, b1 + tc*se_b1))


# ============================================================================
# 2. REGRESIÓN MÚLTIPLE CON MATRICES
# ============================================================================
@dataclass
class Regresion:
    X: np.ndarray                 # matriz del modelo (n x p), con columna de unos
    y: np.ndarray                 # respuesta (n)
    nombres: list                 # nombres de los p parámetros
    alfa: float = 0.05            # nivel de significación
    r: dict = field(default_factory=dict, init=False)

    def __post_init__(self):
        X, y, a = np.asarray(self.X, float), np.asarray(self.y, float), self.alfa
        n, p = X.shape
        k = p - 1

        # --- Estimación (sec. 10-3) ---------------------------------------
        XtX = X.T @ X                         # X'X                       (10-12)
        Xty = X.T @ y                         # X'y
        C = np.linalg.inv(XtX)                # C = (X'X)⁻¹
        b = C @ Xty                           # β = (X'X)⁻¹ X'y           (10-13)
        yhat = X @ b                          # ŷ = X β                   (10-14)
        e = y - yhat                          # e = y − ŷ                 (10-15)

        # --- Sumas de cuadrados (sec. 10-4.1) -----------------------------
        yty = y @ y                           # y'y = Σ yi²
        SSE = yty - b @ Xty                   # SS_E = y'y − β'X'y        (10-16)
        sigma2 = SSE/(n - p)                  # σ² = MS_E = SS_E/(n − p)  (10-17)
        SST = yty - y.sum()**2/n              # SS_T = y'y − (Σy)²/n      (10-25)
        SSR = b @ Xty - y.sum()**2/n          # SS_R = β'X'y − (Σy)²/n    (10-23)
        MSR, MSE = SSR/k, sigma2
        F0 = MSR/MSE                          # F0 = MS_R/MS_E            (10-22)
        R2 = SSR/SST                          # R² = SS_R/SS_T            (10-26)
        R2a = 1 - (n - 1)/(n - p)*(1 - R2)    # R²aj                      (10-27)

        # --- Pruebas t e intervalos (sec. 10-4.2 y 10-5) ------------------
        se = np.sqrt(sigma2*np.diag(C))       # se(βj) = √(σ²·Cjj)        (10-29)
        t0 = b/se                             # t0 = βj / se(βj)          (10-30)
        tcrit = stats.t.ppf(1 - a/2, n - p)   # t(α/2, n − p)
        ic = np.column_stack([b - tcrit*se,   # βj ± t·se(βj)             (10-38)
                              b + tcrit*se])

        # --- Diagnóstico de residuos (sec. 10-7) --------------------------
        H = X @ C @ X.T                       # H = X(X'X)⁻¹X'            (10-44)
        h = np.diag(H)                        # hii: palanca de la obs. i
        d = e/np.sqrt(sigma2)                 # di = ei/√MS_E             (10-43)
        rstud = e/np.sqrt(sigma2*(1 - h))     # ri = ei/√(MS_E(1 − hii))  (10-47)
        S2i = ((n - p)*sigma2 - e**2/(1 - h))/(n - p - 1)
        tR = e/np.sqrt(S2i*(1 - h))           # R-student
        D = rstud**2/p*h/(1 - h)              # Di = (ri²/p)·hii/(1 − hii)  (Cook)
        PRESS = np.sum((e/(1 - h))**2)        # PRESS = Σ[ei/(1 − hii)]²  (10-48)

        self.r = dict(
            n=n, p=p, k=k, XtX=XtX, Xty=Xty, C=C, b=b, yhat=yhat, e=e,
            yty=yty, SSE=SSE, sigma2=sigma2, sigma=np.sqrt(sigma2), SST=SST,
            SSR=SSR, MSR=MSR, MSE=MSE, F0=F0,
            Fcrit=stats.f.ppf(1 - a, k, n - p), pF=stats.f.sf(F0, k, n - p),
            R2=R2, R2a=R2a, se=se, t0=t0, tcrit=tcrit,
            pt=2*stats.t.sf(np.abs(t0), n - p), ic=ic,
            h=h, d=d, rstud=rstud, tR=tR, D=D, PRESS=PRESS,
            R2pred=1 - PRESS/SST,                        # R²pred = 1 − PRESS/SS_T
            shapiro=stats.shapiro(e) if n >= 3 else None,
        )

    def __getitem__(self, k):
        return self.r[k]

    def en_punto(self, x0):
        """Respuesta media e intervalo de predicción en x0 (sec. 10-5.2 y 10-6).
        ŷ(x0) ± t·√(σ²·x0'(X'X)⁻¹x0)          IC de la media
        ŷ(x0) ± t·√(σ²·(1 + x0'(X'X)⁻¹x0))    intervalo de predicción (10-42)
        """
        x0 = np.asarray(x0, float)
        C, s2, tc = self.r["C"], self.r["sigma2"], self.r["tcrit"]
        y0 = x0 @ self.r["b"]
        v = x0 @ C @ x0
        sm, sp = np.sqrt(s2*v), np.sqrt(s2*(1 + v))
        return dict(y0=y0, v=v, ic_media=(y0 - tc*sm, y0 + tc*sm),
                    ic_pred=(y0 - tc*sp, y0 + tc*sp))

    def falta_de_ajuste(self, grupos):
        """Prueba de falta de ajuste (sec. 10-8). Requiere réplicas.
        SS_PE  = Σi Σj (yij − ȳi)²         error puro, n − m g.l.   (10-58)
        SS_LOF = SS_E − SS_PE              falta de ajuste, m − p g.l.
        F0 = [SS_LOF/(m − p)] / [SS_PE/(n − m)]                     (10-61)
        """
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
        F0 = (SSLOF/gl_LOF)/(SSPE/gl_PE)
        return dict(m=m, SSPE=SSPE, SSLOF=SSLOF, gl_PE=gl_PE, gl_LOF=gl_LOF,
                    MSPE=SSPE/gl_PE, MSLOF=SSLOF/gl_LOF, F0=F0,
                    Fcrit=stats.f.ppf(1 - self.alfa, gl_LOF, gl_PE),
                    pF=stats.f.sf(F0, gl_LOF, gl_PE))


def suma_cuadrados_extra(completo: Regresion, reducido: Regresion):
    """Método de la suma de cuadrados extra (ec. 10-34 a 10-36).
    SS_R(β1|β2) = SS_R(completo) − SS_R(reducido),  r = p_completo − p_reducido
    F0 = [SS_R(β1|β2)/r] / MS_E(completo)
    """
    r = completo["p"] - reducido["p"]
    SSextra = completo["SSR"] - reducido["SSR"]
    F0 = (SSextra/r)/completo["MSE"]
    gl2 = completo["n"] - completo["p"]
    return dict(r=r, SSextra=SSextra, F0=F0,
                Fcrit=stats.f.ppf(1 - completo.alfa, r, gl2),
                pF=stats.f.sf(F0, r, gl2))


# ============================================================================
# 3. ANOVA DE UN FACTOR (cap. 3)
# ============================================================================
def anova_un_factor(grupos, alfa=0.05):
    """grupos: lista de arreglos, uno por tratamiento.
    SS_T    = ΣΣ yij² − y..²/N
    SS_Trat = Σ yi.²/ni − y..²/N
    SS_E    = SS_T − SS_Trat
    F0 = [SS_Trat/(a − 1)] / [SS_E/(N − a)]
    """
    grupos = [np.asarray(g, float) for g in grupos]
    a = len(grupos)
    N = sum(len(g) for g in grupos)
    ytot = sum(g.sum() for g in grupos)                       # y..
    SST = sum((g**2).sum() for g in grupos) - ytot**2/N
    SStr = sum(g.sum()**2/len(g) for g in grupos) - ytot**2/N
    SSE = SST - SStr
    MStr, MSE = SStr/(a - 1), SSE/(N - a)
    F0 = MStr/MSE
    return dict(a=a, N=N, ytot=ytot, SST=SST, SStr=SStr, SSE=SSE, MStr=MStr,
                MSE=MSE, F0=F0, Fc=stats.f.ppf(1 - alfa, a - 1, N - a),
                pF=stats.f.sf(F0, a - 1, N - a),
                totales=[g.sum() for g in grupos], medias=[g.mean() for g in grupos])
