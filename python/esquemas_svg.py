"""Planos vectoriales (SVG) del sistema estudiado.

Genera en documento/figuras/esquemas/:
  01_corte_lateral.svg      vivienda, piso radiante, caldera y sensores (corte)
  02_planta.svg             vista en planta (esquemática)
  03_circuito_hidraulico.svg  caldera -> piso -> bomba, con temperaturas medias de E3
  04_detalle_piso.svg       corte del piso: dónde están los sensores A, AB y B
  05_sesion_tipica.svg      una sesión de la mañana en E3: ciclos, zonas y curvas

Convención: lo confirmado va con línea continua; lo deducido o por confirmar,
con línea punteada (ver la sección "Ojo" del documento). Los valores numéricos
de los planos 03 a 05 se calculan con los datos.
"""
import numpy as np
from estilo import FIG
from datos_campo import lecturas

OUT = FIG / "esquemas"
OUT.mkdir(parents=True, exist_ok=True)

NAVY, ROJO, AZUL, AMAR = "#1b3a5c", "#e0392b", "#1f78d1", "#f5d23c"
GRIS, VERDE, TXT = "#8a8f98", "#2e8b57", "#1d2430"
FONT = "Inter, 'DejaVu Sans', Arial, sans-serif"

DEFS = f"""
<defs>
  <pattern id="hormigon" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="14" height="14" fill="#d9d9d9"/><line x1="0" y1="0" x2="0" y2="14" stroke="#b5b5b5" stroke-width="3"/>
  </pattern>
  <pattern id="aislante" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="12" height="12" fill="{AMAR}"/><line x1="0" y1="0" x2="0" y2="12" stroke="#c9a81a" stroke-width="3"/>
  </pattern>
  <pattern id="tierra" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="22" height="22" fill="#c9a77c"/><line x1="0" y1="0" x2="0" y2="22" stroke="#a9875c" stroke-width="2"/>
  </pattern>
  <linearGradient id="interior" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f4f8fc"/><stop offset="1" stop-color="#ffffff"/>
  </linearGradient>
  <linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#e9f2fb"/><stop offset="1" stop-color="#ffffff"/>
  </linearGradient>
  <linearGradient id="vidrio" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#cfe8fb"/><stop offset="1" stop-color="#9ccff3"/>
  </linearGradient>
  <linearGradient id="caldera" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#f6b3a2"/><stop offset="1" stop-color="#ee9480"/>
  </linearGradient>
  <filter id="sombra" x="-10%" y="-10%" width="130%" height="130%">
    <feDropShadow dx="2" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.18"/>
  </filter>
  <marker id="fR" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ROJO}"/></marker>
  <marker id="fA" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{AZUL}"/></marker>
  <marker id="fG" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>
</defs>"""


def svg(w, h, cuerpo, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{FONT}" fill="{TXT}">\n<title>{titulo}</title>{DEFS}\n'
            f'<rect width="{w}" height="{h}" fill="white"/>\n{cuerpo}\n</svg>\n')


def t(x, y, s, size=18, w="normal", anchor="start", color=TXT, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{color}" {extra}>{s}</text>'


def num(x, y, n, confirmado=True, r=17):
    dash = "" if confirmado else 'stroke-dasharray="5 4"'
    fill = "#111" if confirmado else "white"
    col = "white" if confirmado else "#111"
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#111" stroke-width="2.2" {dash}/>'
            + t(x, y + 6.5, n, 18, "bold", "middle", col))


def titulo_plano(texto, sub):
    return t(30, 46, texto, 28, "bold", color=NAVY) + t(30, 76, sub, 16, color="#555")


def tripode(x, ybase, ytop, r=18):
    return (f'<g stroke="#111" stroke-width="5" stroke-linecap="round">'
            f'<line x1="{x}" y1="{ytop + r}" x2="{x - 32}" y2="{ybase}"/><line x1="{x}" y1="{ytop + r}" x2="{x + 32}" y2="{ybase}"/>'
            f'<line x1="{x}" y1="{ytop + r}" x2="{x}" y2="{ybase}"/></g>'
            f'<circle cx="{x}" cy="{ytop}" r="{r}" fill="#111"/>'
            f'<circle cx="{x - r/3}" cy="{ytop - r/3}" r="{r/4}" fill="white" opacity="0.55"/>')


def serpentin(x0, x1, ymid, amp, paso, color=ROJO, ancho=5):
    pts, x, s = [], x0, 1
    d = f"M{x0},{ymid}"
    while x < x1:
        d += f" C{x + paso*0.1},{ymid - s*amp} {x + paso*0.9},{ymid - s*amp} {x + paso},{ymid}"
        x += paso; s = -s
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{ancho}" stroke-linecap="round"/>'


# ---------------------------------------------------------------------------
def corte_lateral():
    W, H = 1600, 1080
    c = [titulo_plano("Esquema del sistema estudiado", "Corte lateral de la vivienda · sin escala")]
    # recuadro de etapas
    c.append(f'<g filter="url(#sombra)"><rect x="1010" y="20" width="570" height="190" rx="12" fill="white" stroke="{NAVY}" stroke-width="2"/>'
             f'<rect x="1010" y="20" width="570" height="44" rx="12" fill="{NAVY}"/><rect x="1010" y="50" width="570" height="14" fill="{NAVY}"/></g>')
    c.append(t(1295, 50, "Etapas experimentales", 22, "bold", "middle", "white"))
    etapas = [("E1", "10–16 ago", "Sin aislante · sin piso radiante", False, False),
              ("E2", "24–26 ago", "Aislante en el techo · sin piso radiante", True, False),
              ("E3", "11–24 set", "Aislante en el techo · con piso radiante", True, True)]
    for i, (e, f, txt, ais, piso) in enumerate(etapas):
        y = 92 + i*42
        c.append(f'<path d="M1032,{y + 8} L1052,{y - 10} L1072,{y + 8} Z" fill="{AMAR if ais else "white"}" stroke="#111" stroke-width="2"/>'
                 f'<rect x="1036" y="{y + 8}" width="32" height="20" fill="white" stroke="#111" stroke-width="2"/>')
        if piso:
            c.append(serpentin(1039, 1065, y + 24, 3, 4, ROJO, 1.6))
        c.append(t(1088, y + 22, f'<tspan font-weight="bold">{e}</tspan> ({f}): {txt}', 17))

    # exterior: cielo y terreno
    c.append(f'<rect x="0" y="230" width="1600" height="470" fill="url(#cielo)"/>')
    c.append(f'<rect x="0" y="700" width="1600" height="90" fill="url(#tierra)"/>')
    for gx in [40, 150, 300]:
        c.append(f'<path d="M{gx},700 l4,-14 l3,14 l4,-18 l3,18 l4,-12 l3,12" fill="none" stroke="#4c9a3f" stroke-width="2.5"/>')
    c.append(t(60, 270, "EXTERIOR", 20, "bold", color="#6b7480"))

    # vivienda
    X0, X1, YT, YP = 440, 1560, 290, 640
    c.append(f'<rect x="{X0}" y="{YT}" width="{X1 - X0}" height="{YP - YT}" fill="url(#interior)"/>')
    c.append(f'<rect x="{X0 - 20}" y="{YT - 40}" width="{X1 - X0 + 40}" height="40" fill="url(#hormigon)" stroke="#666" stroke-width="2"/>')  # techo
    c.append(f'<rect x="{X0 + 40}" y="{YT}" width="{X1 - X0 - 80}" height="22" fill="url(#aislante)" stroke="#9c8312" stroke-width="1.5"/>')  # aislante
    c.append(f'<rect x="{X0}" y="{YT}" width="40" height="{YP - YT + 60}" fill="url(#hormigon)" stroke="#666" stroke-width="2"/>')
    c.append(f'<rect x="{X1 - 40}" y="{YT}" width="40" height="{YP - YT + 60}" fill="url(#hormigon)" stroke="#666" stroke-width="2"/>')
    c.append(f'<rect x="{X0 + 40}" y="{YP}" width="{X1 - X0 - 80}" height="60" fill="#e7e4df" stroke="#666" stroke-width="2"/>')  # losa
    c.append(f'<rect x="{X0 - 20}" y="{YP + 60}" width="{X1 - X0 + 40}" height="24" fill="url(#hormigon)" stroke="#666" stroke-width="2"/>')  # base
    c.append(f'<g filter="url(#sombra)"><rect x="590" y="170" width="250" height="44" rx="12" fill="#fff6c9" stroke="#111" stroke-width="2"/></g>'
             + t(715, 199, "Aislante (desde E2)", 19, "bold", "middle")
             + f'<line x1="715" y1="214" x2="740" y2="{YT + 10}" stroke="#111" stroke-width="2"/>')
    c.append(t(X1 - 60, YT + 60, "HABITACIÓN", 20, "bold", "end", "#6b7480"))

    # puerta y ventana
    c.append(f'<rect x="510" y="355" width="110" height="285" rx="3" fill="#b5713a" stroke="#6e3f17" stroke-width="3"/>'
             f'<rect x="522" y="368" width="86" height="259" fill="none" stroke="#8f5426" stroke-width="2"/>'
             f'<rect x="586" y="490" width="16" height="8" rx="3" fill="#ddd" stroke="#555"/>')
    c.append(f'<g transform="translate(-60,20)"><rect x="1140" y="345" width="240" height="150" fill="#9aa1a8" rx="3"/>'
             f'<rect x="1150" y="355" width="105" height="130" fill="url(#vidrio)"/><rect x="1265" y="355" width="105" height="130" fill="url(#vidrio)"/>'
             f'<path d="M1170,465 L1230,375 M1285,465 L1345,375" stroke="white" stroke-width="3" opacity="0.6"/></g>')

    # serpentín bajo el piso (mitad izquierda)
    c.append(serpentin(495, 1000, 670, 18, 18, ROJO, 6))

    # sensores interiores
    c.append(f'<circle cx="760" cy="{YP}" r="6" fill="#111"/>' + num(760, 565, 4) + t(760, 605, "T_piso_A", 16, anchor="middle"))
    c.append(f'<circle cx="1420" cy="{YP}" r="7" fill="white" stroke="#111" stroke-width="2" stroke-dasharray="4 3"/>'
             + num(1420, 565, 5, False) + t(1420, 605, "T_piso_AB", 16, anchor="middle"))
    c.append(tripode(960, YP, 455) + num(960, 405, 7))
    c.append(f'<line x1="900" y1="{YP - 4}" x2="900" y2="462" stroke="#333" stroke-width="1.6" marker-end="url(#fG)" marker-start="url(#fG)" stroke-dasharray="5 4"/>'
             + t(890, 545, "≈1.1 m", 15, anchor="end", color="#555") + t(890, 565, "(supuesto)", 13, anchor="end", color="#888"))
    for zn, zx in [("P1", 1080), ("P2", 1160), ("P3", 1240)]:
        c.append(f'<circle cx="{zx}" cy="{YP}" r="6" fill="#111"/>' + t(zx, YP + 30, zn, 19, "bold", "middle"))
    c.append(f'<path d="M1080,{YP - 22} Q1160,{YP - 95} 1240,{YP - 22}" fill="none" stroke="#333" stroke-width="2.2" marker-end="url(#fG)"/>'
             + t(1160, YP - 75, "≈40 min en cada zona", 15, anchor="middle"))

    # exterior: TM-288 exterior y piso B
    c.append(tripode(95, 700, 470) + num(95, 420, 8, False) + t(95, 380, "¿a la sombra?", 14, anchor="middle", color="#555"))
    c.append(f'<circle cx="185" cy="700" r="6" fill="#111"/>' + num(185, 650, 6) + t(185, 728, "T_piso_B", 16, anchor="middle", color="#111"))

    # caldera, bomba y tuberías
    c.append(f'<rect x="200" y="400" width="130" height="200" rx="10" fill="none" stroke="#555" stroke-width="1.8" stroke-dasharray="7 5"/>')
    c.append(f'<g filter="url(#sombra)"><rect x="215" y="420" width="100" height="160" rx="12" fill="url(#caldera)" stroke="#9e4b39" stroke-width="2.5"/></g>'
             f'<circle cx="265" cy="455" r="15" fill="white" stroke="#555" stroke-width="2"/><line x1="265" y1="455" x2="273" y2="447" stroke="#555" stroke-width="2"/>')
    c.append(num(265, 510, 1) + t(265, 560, "T_cald_int", 14, anchor="middle"))
    c.append(f'<g filter="url(#sombra)"><rect x="185" y="300" width="160" height="58" rx="10" fill="white" stroke="#555" stroke-width="1.8" stroke-dasharray="6 4"/></g>'
             + t(265, 325, "Caldera", 17, "bold", "middle") + t(265, 347, "(ubicación por confirmar)", 13, anchor="middle", color="#555")
             + f'<line x1="265" y1="358" x2="265" y2="398" stroke="#555" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#fG)"/>')
    # ingreso (rojo)
    c.append(f'<path d="M315,490 H415 V660 H492" fill="none" stroke="{ROJO}" stroke-width="7" stroke-linejoin="round"/>'
             f'<line x1="345" y1="470" x2="385" y2="470" stroke="{ROJO}" stroke-width="3" marker-end="url(#fR)"/>')
    c.append(num(372, 435, 2) + t(372, 405, "T_tub_ing", 14, anchor="middle"))
    # retorno (azul) con bomba
    c.append(f'<path d="M492,688 H265 V582" fill="none" stroke="{AZUL}" stroke-width="7" stroke-linejoin="round"/>'
             f'<line x1="430" y1="710" x2="390" y2="710" stroke="{AZUL}" stroke-width="3" marker-end="url(#fA)"/>')
    c.append(f'<rect x="303" y="663" width="54" height="50" rx="8" fill="none" stroke="#555" stroke-width="1.8" stroke-dasharray="6 4"/>'
             f'<circle cx="330" cy="688" r="20" fill="white" stroke="#111" stroke-width="2.5"/><path d="M322,676 L342,688 L322,700 Z" fill="#111"/>')
    c.append(num(455, 740, 3) + t(455, 772, "T_tub_sal", 14, anchor="middle", color="#111"))
    c.append(f'<g filter="url(#sombra)"><rect x="210" y="735" width="190" height="52" rx="8" fill="white" stroke="#555" stroke-width="1.6"/></g>'
             + t(305, 757, "Bomba (deducida)", 15, "bold", "middle") + t(305, 777, "ciclos de ≈25 min", 13, anchor="middle", color="#555")
             + f'<line x1="330" y1="735" x2="330" y2="712" stroke="#555" stroke-width="1.6" marker-end="url(#fG)"/>')

    # leyenda
    c.append(f'<g filter="url(#sombra)"><rect x="20" y="820" width="1560" height="235" rx="12" fill="white" stroke="#333" stroke-width="2"/></g>'
             f'<line x1="800" y1="835" x2="800" y2="1040" stroke="#ccc" stroke-width="2"/>')
    c.append(t(45, 857, "Leyenda", 20, "bold", color=NAVY))
    L = [(f'<line x1="50" y1="890" x2="140" y2="890" stroke="{ROJO}" stroke-width="7" marker-end="url(#fR)"/>', "Agua caliente: ingreso al piso"),
         (f'<line x1="140" y1="935" x2="50" y2="935" stroke="{AZUL}" stroke-width="7" marker-end="url(#fA)"/>', "Agua de retorno: salida del piso"),
         (f'<rect x="50" y="965" width="90" height="26" fill="url(#aislante)" stroke="#9c8312"/>', "Aislante térmico (solo en el techo)"),
         (serpentin(50, 140, 1023, 10, 9, ROJO, 4), "Serpentín del piso radiante (solo E3)")]
    ys = [890, 935, 978, 1023]
    for (g_, txt), y in zip(L, ys):
        c.append(g_ + t(165, y + 6, txt, 18))
    R = [(num(870, 890, "n"), "Sensor: ubicación confirmada"),
         (num(870, 935, "n", False), "Sensor deducido o por confirmar"),
         (f'<path d="M835,995 Q870,955 905,995" fill="none" stroke="#333" stroke-width="2.2" marker-end="url(#fG)"/>', "Recorrido del TM-288 interior (P1 → P2 → P3)"),
         (f'<circle cx="870" cy="1023" r="14" fill="#111"/><circle cx="865" cy="1018" r="4" fill="white" opacity="0.6"/>', "Medidor TM-288: aire, globo (40 mm) y humedad")]
    for (g_, txt), y in zip(R, ys):
        c.append(g_ + t(930, y + 6, txt, 18))
    (OUT / "01_corte_lateral.svg").write_text(svg(W, H, "\n".join(c), "Esquema del sistema estudiado: corte lateral"))


# ---------------------------------------------------------------------------
def planta():
    W, H = 1400, 980
    c = [titulo_plano("Vista en planta", "Distribución esquemática · sin escala · medidas y orientación por confirmar")]
    X0, Y0, X1, Y1 = 260, 150, 1120, 760
    c.append(f'<rect x="0" y="100" width="1400" height="760" fill="#f3f6f1"/>')
    c.append(t(60, 140, "EXTERIOR", 18, "bold", color="#6b7480"))
    c.append(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="url(#hormigon)" stroke="#555" stroke-width="2"/>')
    c.append(f'<rect x="{X0 + 30}" y="{Y0 + 30}" width="{X1 - X0 - 60}" height="{Y1 - Y0 - 60}" fill="#fbfaf7" stroke="#555" stroke-width="1.5"/>')
    # zona con piso radiante (serpentín en planta)
    zx0, zy0, zx1, zy1 = X0 + 60, Y0 + 60, 700, Y1 - 60
    c.append(f'<rect x="{zx0}" y="{zy0}" width="{zx1 - zx0}" height="{zy1 - zy0}" fill="#fdecea" stroke="{ROJO}" stroke-width="1.5" stroke-dasharray="8 5"/>')
    d, y, izq = f"M{zx0 + 20},{zy1 - 15}", zy1 - 15, True
    while y > zy0 + 40:
        x_ = zx1 - 25 if izq else zx0 + 20
        d += f" H{x_} A20,20 0 0 {0 if izq else 1} {x_},{y - 40}"
        y -= 40; izq = not izq
    c.append(f'<path d="{d}" fill="none" stroke="{ROJO}" stroke-width="5" stroke-linecap="round"/>')
    c.append(t((zx0 + zx1)/2, zy0 - 12, "Zona con piso radiante (extensión esquemática)", 15, anchor="middle", color=ROJO))
    # puerta (abajo) y ventana (derecha)
    c.append(f'<rect x="760" y="{Y1 - 30}" width="110" height="30" fill="white"/>'
             f'<path d="M760,{Y1 - 30} A110,110 0 0 0 870,{Y1 - 140}" fill="none" stroke="#8f5426" stroke-width="2" stroke-dasharray="6 4"/>'
             f'<line x1="760" y1="{Y1 - 30}" x2="760" y2="{Y1 - 140}" stroke="#8f5426" stroke-width="4"/>' + t(815, Y1 + 28, "Puerta", 15, anchor="middle"))
    c.append(f'<rect x="{X1 - 30}" y="330" width="30" height="200" fill="url(#vidrio)" stroke="#555"/>' + t(X1 + 12, 435, "Ventana", 15))
    # sensores y zonas de medición
    c.append(num(560, 450, 4) + t(560, 487, "Piso A", 14, anchor="middle"))
    c.append(num(1000, 640, 5, False) + t(1000, 677, "Piso AB", 14, anchor="middle") + t(1000, 695, "(ubicación deducida)", 12, anchor="middle", color="#666"))
    pz = [("P1", 780, 300), ("P2", 900, 420), ("P3", 1020, 300)]
    for zn, x, y in pz:
        c.append(f'<circle cx="{x}" cy="{y}" r="26" fill="#e8eef6" stroke="{NAVY}" stroke-width="2"/>' + t(x, y + 6, zn, 17, "bold", "middle", NAVY))
    c.append(f'<path d="M806,318 Q860,380 876,404" fill="none" stroke="#333" stroke-width="2" marker-end="url(#fG)"/>'
             f'<path d="M926,404 Q960,360 996,318" fill="none" stroke="#333" stroke-width="2" marker-end="url(#fG)"/>')
    c.append(num(900, 240, 7) + t(900, 205, "TM-288 interior (posiciones por confirmar)", 13, anchor="middle", color="#555"))
    # exterior: caldera, bomba, tuberías, TM-288 exterior y piso B
    c.append(f'<rect x="60" y="360" width="120" height="150" rx="10" fill="url(#caldera)" stroke="#555" stroke-width="2" stroke-dasharray="7 5"/>'
             + num(120, 435, 1) + t(120, 535, "Caldera", 15, "bold", "middle") + t(120, 553, "(por confirmar)", 12, anchor="middle", color="#666"))
    c.append(f'<path d="M180,410 H{zx0 + 20}" fill="none" stroke="{ROJO}" stroke-width="6" marker-end="url(#fR)"/>'
             f'<path d="M{zx0 + 20},{zy1 - 15} H230 V480 H180" fill="none" stroke="{AZUL}" stroke-width="6" stroke-linejoin="round" marker-end="url(#fA)"/>')
    c.append(num(215, 380, 2) + num(270, zy1 + 25, 3))
    c.append(f'<circle cx="230" cy="600" r="17" fill="white" stroke="#111" stroke-width="2" stroke-dasharray="4 3"/><path d="M224,591 L240,600 L224,609 Z" fill="#111"/>'
             + t(255, 605, "Bomba (deducida)", 13, color="#555"))
    c.append(num(120, 760, 8, False) + t(120, 795, "TM-288 exterior", 13, anchor="middle"))
    c.append(num(200, 840, 6) + t(230, 846, "Piso B (piso de afuera, control)", 14))
    c.append(t(700, 935, "La forma del serpentín, su extensión y la ubicación de puerta, ventana y zonas son ilustrativas: confirmarlas en campo.",
               15, anchor="middle", color="#555"))
    (OUT / "02_planta.svg").write_text(svg(W, H, "\n".join(c), "Vista en planta esquemática"))


# ---------------------------------------------------------------------------
def circuito(d):
    e3 = d[d.Etapa == "E3"]
    tc, ti, ts = e3.T_cald_int.mean(), e3.T_tub_ing.mean(), e3.T_tub_sal.mean()
    pa, top = e3.T_piso_A.mean(), e3.T_op_int.mean()
    W, H = 1400, 760
    c = [titulo_plano("Circuito hidráulico del piso radiante",
                      "Temperaturas medias de E3 (lecturas con dato del caldero) · esquema sin escala")]
    # caldera
    c.append(f'<g filter="url(#sombra)"><rect x="80" y="240" width="220" height="300" rx="16" fill="url(#caldera)" stroke="#555" stroke-width="2.5" stroke-dasharray="8 5"/></g>')
    c.append(t(190, 290, "Caldera", 24, "bold", "middle") + num(190, 360, 1)
             + t(190, 420, f"{tc:.1f} °C", 30, "bold", "middle", "#7a2416") + t(190, 450, "temperatura media", 14, anchor="middle", color="#555")
             + t(190, 505, "calienta ≈20 min y descarga;", 13, anchor="middle", color="#555")
             + t(190, 523, "ciclos de ≈25 min (deducido)", 13, anchor="middle", color="#555"))
    # piso radiante
    c.append(f'<g filter="url(#sombra)"><rect x="840" y="200" width="480" height="380" rx="16" fill="#fff7f5" stroke="#555" stroke-width="2"/></g>')
    c.append(t(1080, 240, "Piso radiante (solo E3)", 22, "bold", "middle"))
    d_, y = "M870,290", 290
    for k in range(6):
        y2 = y + 42
        d_ += f" H1260 A21,21 0 0 1 1260,{y2}" if k % 2 == 0 else f" H900 A21,21 0 0 0 900,{y2}"
        y = y2
    d_ += " H870"
    c.append(f'<path d="{d_}" fill="none" stroke="url(#gradPiso)" stroke-width="7" stroke-linecap="round"/>')
    c.append('<defs><linearGradient id="gradPiso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0392b"/><stop offset="1" stop-color="#1f78d1"/></linearGradient></defs>')
    c.append(num(1080, 625, 4) + t(1110, 632, f"Piso A: {pa:.1f} °C (superficie)", 17))
    # tuberías
    c.append(f'<path d="M300,290 H870" fill="none" stroke="{ROJO}" stroke-width="9" marker-end="url(#fR)"/>')
    c.append(f'<path d="M870,543 H600 V600 H190 V552" fill="none" stroke="{AZUL}" stroke-width="9" stroke-linejoin="round" marker-end="url(#fA)"/>')
    c.append(num(560, 250, 2) + t(590, 256, f"Ingreso: {ti:.1f} °C", 20, "bold", color=ROJO))
    c.append(num(640, 645, 3) + t(670, 652, f"Retorno: {ts:.1f} °C", 20, "bold", color=AZUL))
    c.append(f'<circle cx="460" cy="600" r="30" fill="white" stroke="#111" stroke-width="2.5" stroke-dasharray="6 4"/><path d="M448,582 L478,600 L448,618 Z" fill="#111"/>'
             + t(460, 655, "Bomba (deducida)", 15, anchor="middle", color="#555"))
    c.append(f'<g filter="url(#sombra)"><rect x="440" y="360" width="300" height="88" rx="10" fill="white" stroke="{NAVY}" stroke-width="1.8"/></g>'
             + t(590, 393, f"Salto ingreso − retorno: {ti - ts:.1f} °C", 18, "bold", "middle", NAVY)
             + t(590, 422, "calor que el agua entrega al piso", 14, anchor="middle", color="#555"))
    c.append(t(700, 730, f"El ambiente (T_op) promedió {top:.1f} °C en E3. Faltan datos del caldero y las tuberías en los últimos 25 min de cada sesión.",
               15, anchor="middle", color="#555"))
    (OUT / "03_circuito_hidraulico.svg").write_text(svg(W, H, "\n".join(c), "Circuito hidráulico del piso radiante"))


# ---------------------------------------------------------------------------
def detalle_piso(d):
    e3 = d[d.Etapa == "E3"]
    pa, pab, pb = e3.T_piso_A.mean(), e3.T_piso_AB.mean(), e3.T_piso_B.mean()
    W, H = 1400, 700
    c = [titulo_plano("Detalle del piso: dónde mide cada sensor",
                      "Corte del piso · capas esquemáticas (espesores y materiales por confirmar) · promedios de E3")]
    # capas: acabado, mortero con tubos, base, terreno
    c.append(f'<rect x="60" y="300" width="980" height="24" fill="#cfc6b8" stroke="#666"/>'
             f'<rect x="60" y="324" width="980" height="70" fill="#e7e4df" stroke="#666"/>'
             f'<rect x="60" y="394" width="980" height="60" fill="url(#hormigon)" stroke="#666"/>'
             f'<rect x="0" y="454" width="1400" height="110" fill="url(#tierra)"/>')
    c.append(f'<rect x="1040" y="140" width="40" height="314" fill="url(#hormigon)" stroke="#666" stroke-width="2"/>'
             + t(1060, 128, "Muro", 15, anchor="middle"))
    c.append(f'<rect x="1080" y="430" width="320" height="24" fill="#cfc6b8" stroke="#666"/>')
    for lab, y in [("Acabado", 317), ("Mortero con tubería", 365), ("Base", 430)]:
        c.append(t(1030, y, lab, 14, anchor="end", color="#444"))
    # tubos en corte, más juntos a la izquierda (zona A) y ausentes a la derecha (zona AB)
    tubos = [110, 190, 270, 350, 430, 510, 590]
    for x in tubos:
        c.append(f'<circle cx="{x}" cy="358" r="14" fill="{ROJO}" stroke="#7a2416" stroke-width="2"/>')
        c.append(f'<path d="M{x - 8},292 q6,-12 0,-24 q-6,-12 0,-24 M{x + 8},292 q6,-12 0,-24 q-6,-12 0,-24" fill="none" stroke="#f08a5d" stroke-width="2.5" opacity="0.8"/>')
    # sensores
    c.append(f'<circle cx="270" cy="300" r="8" fill="#111"/>' + num(270, 200, 4)
             + f'<line x1="270" y1="217" x2="270" y2="292" stroke="#111" stroke-width="1.6"/>'
             + t(300, 190, f"Piso A: {pa:.1f} °C", 20, "bold") + t(300, 214, "sobre la tubería, dentro de la habitación", 14, color="#555"))
    c.append(f'<circle cx="880" cy="300" r="9" fill="white" stroke="#111" stroke-width="2" stroke-dasharray="4 3"/>' + num(880, 200, 5, False)
             + f'<line x1="880" y1="217" x2="880" y2="291" stroke="#111" stroke-width="1.6" stroke-dasharray="4 3"/>'
             + t(860, 160, f"Piso AB: {pab:.1f} °C", 20, "bold", "end")
             + t(860, 184, "dentro, lejos de la tubería (deducido)", 14, anchor="end", color="#555"))
    c.append(f'<circle cx="1240" cy="430" r="8" fill="#111"/>' + num(1240, 330, 6)
             + f'<line x1="1240" y1="347" x2="1240" y2="422" stroke="#111" stroke-width="1.6"/>'
             + t(1240, 285, f"Piso B: {pb:.1f} °C", 20, "bold", "middle") + t(1240, 307, "piso de afuera, sin calefacción", 14, anchor="middle", color="#555"))
    c.append(t(560, 620, "Cuanto más cerca de la tubería, más se calienta la superficie: A > AB > B.", 18, anchor="middle", color=NAVY, w="bold"))
    c.append(t(560, 650, "La distribución de los tubos es ilustrativa; la ubicación del sensor AB se dedujo de los datos.", 15, anchor="middle", color="#555"))
    (OUT / "04_detalle_piso.svg").write_text(svg(W, H, "\n".join(c), "Detalle del piso y ubicación de los sensores"))


# ---------------------------------------------------------------------------
def sesion_tipica(d):
    x = d[(d.Etapa == "E3") & (d.Horario == "Mañana")].copy()
    x["t"] = x.Hora.apply(lambda h: (h.hour*60 + h.minute) - 300)
    g = x.groupby("t")[["T_piso_A", "T_op_int", "T_tub_ing"]].mean()
    desc = [int(t_) for t_ in g.index[g.T_tub_ing.diff() > 5]]
    W, H = 1400, 820
    c = [titulo_plano("Una sesión típica con el sistema encendido",
                      "Sesión de la mañana en E3 (05:00–07:00), promedio de 14 días")]
    PX0, PX1 = 140, 1340
    tx = lambda t_: PX0 + (PX1 - PX0)*t_/120
    # carril de zonas
    for zn, a_, b_, col in [("P1", 0, 40, "#dbe8f5"), ("P2", 45, 80, "#f8e3cc"), ("P3", 85, 120, "#d9efdd")]:
        c.append(f'<rect x="{tx(a_)}" y="110" width="{tx(b_) - tx(a_)}" height="40" rx="6" fill="{col}" stroke="#888"/>'
                 + t((tx(a_) + tx(b_))/2, 137, f"Zona {zn}", 17, "bold", "middle"))
    c.append(t(PX0 - 12, 137, "Equipo", 15, anchor="end", color="#555"))
    # carril de la caldera
    c.append(t(PX0 - 12, 197, "Caldera", 15, anchor="end", color="#555"))
    prev = 0
    for k, dt in enumerate(desc):
        c.append(f'<rect x="{tx(prev)}" y="172" width="{tx(dt) - tx(prev)}" height="36" rx="6" fill="#f6c3b6" stroke="#b05a46"/>'
                 + t((tx(prev) + tx(dt))/2, 196, "calienta", 14, anchor="middle"))
        c.append(f'<line x1="{tx(dt)}" y1="165" x2="{tx(dt)}" y2="640" stroke="{ROJO}" stroke-width="1.8" stroke-dasharray="6 5"/>'
                 + t(tx(dt), 228, f"descarga {k + 1}", 13, anchor="middle", color=ROJO, w="bold"))
        prev = dt
    ult = int(g.T_tub_ing.last_valid_index())
    c.append(f'<rect x="{tx(ult + 5)}" y="172" width="{tx(120) - tx(ult + 5)}" height="36" rx="6" fill="#eee" stroke="#aaa" stroke-dasharray="5 4"/>'
             + t((tx(ult + 5) + tx(120))/2, 196, "sin datos", 14, anchor="middle", color="#777"))
    # gráfico
    GY0, GY1, vmin, vmax = 640, 270, 8, 18
    ty = lambda v: GY0 - (GY0 - GY1)*(v - vmin)/(vmax - vmin)
    for v in range(vmin, vmax + 1, 2):
        c.append(f'<line x1="{PX0}" y1="{ty(v)}" x2="{PX1}" y2="{ty(v)}" stroke="#e6e6e6"/>' + t(PX0 - 10, ty(v) + 5, f"{v}", 14, anchor="end", color="#555"))
    for m in range(0, 121, 20):
        c.append(t(tx(m), GY0 + 26, f"{m}", 14, anchor="middle", color="#555"))
    c.append(f'<line x1="{PX0}" y1="{GY0}" x2="{PX1}" y2="{GY0}" stroke="#333" stroke-width="1.5"/>')
    c.append(t((PX0 + PX1)/2, GY0 + 55, "Minutos desde el inicio de la sesión", 16, anchor="middle"))
    c.append(t(40, (GY0 + GY1)/2, "Temperatura (°C)", 16, anchor="middle", extra=f'transform="rotate(-90 40 {(GY0 + GY1)/2})"'))
    c.append(f'<rect x="{PX0 + 6}" y="{GY1 + 1}" width="330" height="62" rx="6" fill="white" opacity="0.92"/>')
    for col, nom, color, w_ in [("T_piso_A", "Piso A", ROJO, 4), ("T_op_int", "T_op interior", NAVY, 4)]:
        pts = " ".join(f"{tx(t_):.1f},{ty(v):.1f}" for t_, v in g[col].items())
        c.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{w_}" stroke-linejoin="round"/>')
        yl = GY1 + 20 + (0 if col == "T_piso_A" else 28)
        c.append(f'<line x1="{PX0 + 15}" y1="{yl - 5}" x2="{PX0 + 50}" y2="{yl - 5}" stroke="{color}" stroke-width="4"/>'
                 + t(PX0 + 60, yl, f"{nom}: de {g[col].iloc[0]:.1f} a {g[col].iloc[-1]:.1f} °C", 16, "bold", color=color))
    c.append(t(700, 790, "El piso A sube por escalones después de cada descarga; la temperatura operativa sube despacio y de forma continua.",
               16, anchor="middle", color="#555"))
    (OUT / "05_sesion_tipica.svg").write_text(svg(W, H, "\n".join(c), "Una sesión típica en E3"))


def a_pdf():
    """Convierte cada SVG a PDF (para LaTeX) con rsvg-convert, si está instalado."""
    import shutil, subprocess
    if shutil.which("rsvg-convert") is None:
        print("  (aviso: rsvg-convert no está instalado; no se actualizan los PDF de los planos)")
        return
    for f_ in sorted(OUT.glob("*.svg")):
        subprocess.run(["rsvg-convert", "-f", "pdf", str(f_), "-o", str(f_.with_suffix(".pdf"))], check=True)


def main():
    d = lecturas()
    corte_lateral(); planta(); circuito(d); detalle_piso(d); sesion_tipica(d)
    a_pdf()


if __name__ == "__main__":
    main()
