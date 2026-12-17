"""Análisis complementario del piso radiante (capítulo nuevo del informe).

Responde a las observaciones del ingeniero: qué agrega este estudio,
radiación (interior y solar), calor guardado en el piso durante la noche,
qué haría falta para 18 °C en la madrugada y la puerta/infiltración.
Llena documento/plantillas/inf_complementario.tex -> documento/generado/.
Se ejecuta solo:  python3 python/analisis_complementario.py
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
DAT = RAIZ / "datos"
FIG = RAIZ / "documento" / "figuras"
PLANT = RAIZ / "documento" / "plantillas"
GEN = RAIZ / "documento" / "generado"
AZUL, NARANJA, GRIS, VERDE, ROJO = "#1f4e79", "#d9822b", "#6b6b6b", "#2e8b57", "#b03a2e"
SIGMA = 5.670374e-8


def f(x, d=2):
    s = f"{float(x):,.{d}f}".replace(",", r"\,")
    return s.replace("-", r"\ensuremath{-}")


def p(x):
    return r"<0.0001" if x < 1e-4 else f"{x:.4f}"


def ic(m, v, d=2):
    a, b = m.conf_int().loc[v]
    return rf"[{f(a, d)};\ {f(b, d)}]"


ctx = {}
# ---------------------------------------------------------------- bloques
b = pd.read_csv(DAT / "piso_radiante_bloques.csv")
b["Horario"] = pd.Categorical(b.Horario, ["Mañana", "Tarde", "Noche"])
b["dG"] = b.T_glob_ext - b.T_aire_ext          # globo - aire exterior: índice de sol
b["I_int"] = SIGMA * (b.T_radc_int + 273.15) ** 4
base = smf.ols("T_op_int~Aislante+Piso+T_aire_ext+C(Horario)", b).fit()
sol = smf.ols("T_op_int~Aislante+Piso+T_aire_ext+dG+C(Horario)", b).fit()
ctx.update(
    K_n=len(b), K_bP=f(base.params.Piso), K_icP=ic(base, "Piso"),
    K_bPs=f(sol.params.Piso), K_icPs=ic(sol, "Piso"),
    K_bdG=f(sol.params.dG, 3), K_icdG=ic(sol, "dG", 3), K_pdG=p(sol.pvalues.dG),
    K_r2=f(base.rsquared_adj, 3), K_r2s=f(sol.rsquared_adj, 3),
    K_corr=f(b[["dG", "T_aire_ext"]].corr().iloc[0, 1], 2),
    K_tar=f(base.params["C(Horario)[T.Tarde]"]), K_tars=f(sol.params["C(Horario)[T.Tarde]"]),
)
for clave, y in [("I", "I_int"), ("R", "T_radc_int"), ("A", "T_aire_int"), ("H", "H_rel_int")]:
    m = smf.ols(f"{y}~Aislante+Piso+T_aire_ext+C(Horario)", b).fit()
    ctx[f"V_b{clave}"] = f(m.params.Piso)
    ctx[f"V_ic{clave}"] = ic(m, "Piso")
    ctx[f"V_p{clave}"] = p(m.pvalues.Piso)
mT = b.groupby("Etapa")[["T_op_int", "T_aire_ext"]].mean()
ctx.update(D_E1=f(mT.T_op_int.E1), D_E2=f(mT.T_op_int.E2), D_E3=f(mT.T_op_int.E3),
           D_x1=f(mT.T_aire_ext.E1), D_x2=f(mT.T_aire_ext.E2), D_x3=f(mT.T_aire_ext.E3),
           D_d32=f(mT.T_op_int.E3 - mT.T_op_int.E2), D_d21=f(mT.T_op_int.E2 - mT.T_op_int.E1),
           D_bA=f(base.params.Aislante), D_pA=p(base.pvalues.Aislante))
mI = b.groupby("Etapa").I_int.mean()
ctx.update(V_I1=f(mI.E1, 1), V_I2=f(mI.E2, 1), V_I3=f(mI.E3, 1))

# sol de la tarde -> noche
day = b.groupby(["Etapa", "Fecha", "Horario"], observed=True).agg(
    Top=("T_op_int", "mean"), Text=("T_aire_ext", "mean"), dG=("dG", "mean")).reset_index()
pv = day.pivot_table(index=["Etapa", "Fecha"], columns="Horario", values=["Top", "Text", "dG"],
                     observed=True).reset_index()
pv.columns = ["_".join(str(c) for c in col if c) for col in pv.columns]
pv["Piso"] = (pv.Etapa == "E3").astype(int)
m3 = smf.ols("Top_Noche~Piso+Text_Noche+dG_Tarde", pv).fit()
ctx.update(S_b=f(m3.params.dG_Tarde), S_p=p(m3.pvalues.dG_Tarde), S_n=int(m3.nobs))

# ---------------------------------------------------------------- lecturas crudas
X = DAT / "excel"
d = pd.concat([
    pd.read_excel(X / "7_dias_oficial.xlsx").assign(Etapa="E1"),
    pd.read_excel(X / "3_dias_oficial.xlsx").assign(Etapa="E2"),
    pd.read_excel(X / "14_dias_oficial.xlsx").rename(columns={"FECHAS": "Fecha"}).assign(Etapa="E3"),
], ignore_index=True)
d["Horario"] = d.Horario.str.strip().str.lower().map({"mañana": "Mañana", "tarde": "Tarde", "noche": "Noche"})
d["Fecha"] = pd.to_datetime(d.Fecha)
d["ts"] = [r.Fecha + pd.Timedelta(hours=r.Hora.hour, minutes=r.Hora.minute) for r in d.itertuples()]
d = d.sort_values("ts").reset_index(drop=True)
ctx["L_n"] = len(d)

# noche: última lectura de la noche -> primera de la mañana siguiente
filas = []
for et in ["E1", "E2", "E3"]:
    x = d[d.Etapa == et]
    for fe in sorted(x.Fecha.unique()):
        n = x[(x.Fecha == fe) & (x.Horario == "Noche")]
        mm = x[(x.Fecha == fe + pd.Timedelta(days=1)) & (x.Horario == "Mañana")]
        if len(n) and len(mm):
            a, c = n.iloc[-1], mm.iloc[0]
            filas.append(dict(Etapa=et, t0=a.ts, t1=c.ts, h=(c.ts - a.ts).total_seconds() / 3600,
                              PA0=a.T_piso_A, PA1=c.T_piso_A, T0=a.T_op_int, T1=c.T_op_int,
                              E0=a.T_aire_ext, E1=c.T_aire_ext))
o = pd.DataFrame(filas)
o["dPA"], o["dT"] = o.PA1 - o.PA0, o.T1 - o.T0
g = o.groupby("Etapa")
for et in ["E1", "E2", "E3"]:
    s = g.get_group(et)
    ctx[f"N_n{et}"] = len(s)
    ctx[f"N_h{et}"] = f(s.h.mean(), 1)
    ctx[f"N_T0{et}"] = f(s.T0.mean())
    ctx[f"N_T1{et}"] = f(s.T1.mean())
    ctx[f"N_dT{et}"] = f(s.dT.mean())
    ctx[f"N_PA0{et}"] = f(s.PA0.mean())
    ctx[f"N_PA1{et}"] = f(s.PA1.mean())
    ctx[f"N_dPA{et}"] = f(s.dPA.mean())
    ctx[f"N_E1{et}"] = f(s.E1.mean())
ref = g.get_group("E1").PA1.mean()             # piso sin calefacción, al amanecer
e3 = g.get_group("E3")
tau = -(e3.h / np.log((e3.PA1 - ref) / (e3.PA0 - ref)))
ctx.update(N_ref=f(ref), N_tau=f(tau.median(), 1), N_taumin=f(tau.min(), 1), N_taumax=f(tau.max(), 1))

# calentamiento dentro de cada sesión de E3
ses = d[d.Etapa == "E3"].groupby(["Fecha", "Horario"])
hs = ses.apply(lambda s: pd.Series({
    "PA0": s.T_piso_A.iloc[0], "PA1": s.T_piso_A.iloc[-1],
    "dur": (s.ts.iloc[-1] - s.ts.iloc[0]).total_seconds() / 3600,
    "Ting": s.T_tub_ing.mean(), "Tcal": s.T_cald_int.mean()}), include_groups=False)
hs["v"] = (hs.PA1 - hs.PA0) / hs.dur
hm = hs.groupby("Horario").mean()
for k, h in [("M", "Mañana"), ("T", "Tarde"), ("N", "Noche")]:
    ctx[f"C_PA0{k}"] = f(hm.loc[h, "PA0"], 1)
    ctx[f"C_PA1{k}"] = f(hm.loc[h, "PA1"], 1)
    ctx[f"C_v{k}"] = f(hm.loc[h, "v"], 1)
    ctx[f"C_ing{k}"] = f(hm.loc[h, "Ting"], 1)
    ctx[f"C_cal{k}"] = f(hm.loc[h, "Tcal"], 1)
v_med = hs.v.median()
objetivo = e3.PA0.mean()                          # nivel del piso al apagar
t_pre = (objetivo - e3.PA1.mean()) / v_med
t_preM = (objetivo - e3.PA1.mean()) / hm.loc["Mañana", "v"]
ctx.update(C_v=f(v_med, 1), C_obj=f(objetivo, 1), C_tpre=f(t_pre, 1), C_tpreM=f(t_preM, 1),
           N_ntau=int(tau.notna().sum()))
iM = 5 - t_preM
hM, mM = int(np.floor(iM)), int(round((iM % 1) * 60 / 5) * 5)
if mM == 60:
    hM, mM = hM + 1, 0
ctx["C_inicioM"] = f"{hM % 24:02d}:{mM:02d}"
inicio = 5 - t_pre
hh, mi = int(np.floor(inicio)), int(round((inicio % 1) * 60 / 5) * 5)
if mi == 60:
    hh, mi = hh + 1, 0
ctx["C_inicio"] = f"{hh % 24:02d}:{mi:02d}"

# relaciones de E3: agua -> piso -> ambiente
e = b[b.Etapa == "E3"].dropna(subset=["T_tub_ing"])
mp = smf.ols("T_piso_A~T_tub_ing+T_aire_ext", e).fit()
w3 = d[d.Etapa == "E3"].T_tub_ing.dropna()          # lecturas crudas, como en el cap. 7
mt = smf.ols("T_op_int~T_piso_A+T_aire_ext+C(Horario)", b[b.Etapa == "E3"]).fit()
ctx.update(R_a0=f(mp.params.Intercept), R_aW=f(mp.params.T_tub_ing, 3), R_aE=f(mp.params.T_aire_ext, 3),
           R_ar2=f(mp.rsquared, 3), R_b0=f(mt.params.Intercept), R_bP=f(mt.params.T_piso_A, 3),
           R_bE=f(mt.params.T_aire_ext, 3), R_br2=f(mt.rsquared, 3),
           R_wmin=f(w3.min(), 1), R_wmax=f(w3.max(), 1), R_wmed=f(w3.mean(), 1))
# madrugada (Mañana, 0 °C afuera) con el piso como se operó
PA_man = b[(b.Etapa == "E3") & (b.Horario == "Mañana")].T_piso_A.mean()
T_hoy = mt.predict(pd.DataFrame({"T_piso_A": [PA_man], "T_aire_ext": [0.0], "Horario": ["Mañana"]}))[0]
falta = 18 - T_hoy
dPA = falta / mt.params.T_piso_A
PA_nec = PA_man + dPA
dW = dPA / mp.params.T_tub_ing
ctx.update(Q_PAman=f(PA_man, 1), Q_Thoy=f(T_hoy, 1), Q_falta=f(falta, 1), Q_dPA=f(dPA, 1),
           Q_PAnec=f(PA_nec, 1), Q_dW=f(dW, 0))

# humedad absoluta (g/m3): fuentes de vapor y renovación de aire
def AH(T, RH):
    return 6.112 * np.exp(17.67 * T / (T + 243.5)) * RH * 2.1674 / (273.15 + T)
d["dAH"] = AH(d.T_aire_int, d.H_rel_int) - AH(d.T_aire_ext, d.H_rel_ext)
ah = d.groupby("Etapa").dAH.mean()
ctx.update(H_E1=f(ah.E1), H_E2=f(ah.E2), H_E3=f(ah.E3),
           H_min=f(d.groupby(["Etapa", "Horario"]).dAH.mean().min(), 1),
           H_max=f(d.groupby(["Etapa", "Horario"]).dAH.mean().max(), 1))

# caídas bruscas del aire interior (firma posible de puerta abierta)
nuevo = (d.ZONA != d.ZONA.shift()) | (d.Horario != d.Horario.shift()) | (d.Fecha != d.Fecha.shift())
d["gid"] = nuevo.cumsum()
d["dTa"] = d.groupby("gid").T_aire_int.diff()
d["dt"] = d.groupby("gid").ts.diff().dt.total_seconds() / 60
cnt = d.groupby("Etapa").dTa.count()
c1 = d[d.dTa <= -1.0]
c05 = d[d.dTa <= -0.5].groupby("Etapa").size().reindex(["E1", "E2", "E3"], fill_value=0)
ctx.update(P_n1=len(c1), P_n05=int(c05.sum()), P_dt=f(d.dt.median(), 0),
           P_pE1=f(100 * c05.E1 / cnt.E1, 2), P_pE2=f(100 * c05.E2 / cnt.E2, 2), P_pE3=f(100 * c05.E3 / cnt.E3, 2))
filas_p = []
for r in c1.itertuples():
    filas_p.append(rf"{r.Etapa} & {r.ts:%d/%m %H:%M} & {r.ZONA} & {f(r.T_aire_int + (-r.dTa), 1)} $\to$ {f(r.T_aire_int, 1)} & {f(r.dTa, 1)}\\")
ctx["P_tabla"] = "\n".join(filas_p)
# sin esas lecturas, ¿cambia el efecto? (bloques que contienen alguna caída)
c1k = set(zip(c1.Etapa, c1.Fecha.dt.strftime("%Y-%m-%d"), c1.Horario, c1.ZONA))
b["evento"] = [(r.Etapa, str(r.Fecha)[:10], r.Horario, r.ZONA) in c1k for r in b.itertuples()]
mb = smf.ols("T_op_int~Aislante+Piso+T_aire_ext+C(Horario)", b[~b.evento]).fit()
ctx.update(P_nb=int(b.evento.sum()), P_bP=f(mb.params.Piso), P_icP=ic(mb, "Piso"))

# ---------------------------------------------------------------- figura
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for r in e3.itertuples():
    x0 = r.t0.hour + r.t0.minute / 60
    x1 = 24 + r.t1.hour + r.t1.minute / 60
    ax.plot([x0, x1], [r.PA0, r.PA1], color=GRIS, lw=0.8, alpha=0.6, marker="o", ms=3)
xx = np.linspace(e3.t0.dt.hour.mean() + e3.t0.dt.minute.mean() / 60, 29, 100)
ax.plot(xx, ref + (e3.PA0.mean() - ref) * np.exp(-(xx - xx[0]) / tau.median()), color=AZUL, lw=2,
        label=rf"piso apagado: curva media ($\tau\approx${tau.median():.1f} h)")
xs = np.array([29 - t_pre, 29])
ax.plot(xs, [e3.PA1.mean(), e3.PA1.mean() + v_med * t_pre], color=NARANJA, lw=2, ls="--",
        label=rf"precalentado a {v_med:.1f} °C/h")
ax.axhline(ref, color=VERDE, lw=1, ls=":", label="piso sin calefacción (E1, amanecer)")
ax.set_xticks([20, 22, 24, 26, 28, 30], ["20:00", "22:00", "00:00", "02:00", "04:00", "06:00"])
ax.set_xlabel("Hora (noche de E3)")
ax.set_ylabel("Temperatura del piso A (°C)")
ax.legend(fontsize=8, loc="upper right")
FIG.mkdir(parents=True, exist_ok=True)
fig.savefig(FIG / "comp_noche_piso.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- llenar plantilla
txt = (PLANT / "inf_complementario.tex").read_text(encoding="utf-8")
faltan = sorted(set(re.findall(r"@@([A-Za-z0-9_]+)@@", txt)) - set(ctx))
if faltan:
    raise KeyError(f"faltan claves: {faltan}")
out = re.sub(r"@@([A-Za-z0-9_]+)@@", lambda m: str(ctx[m.group(1)]), txt)
out = re.sub(r"=\s*<0\.0001", "<0.0001", out)
GEN.mkdir(parents=True, exist_ok=True)
(GEN / "inf_complementario.tex").write_text(out, encoding="utf-8")
for k in sorted(ctx):
    if k != "P_tabla":
        print(k, ctx[k])
