"""Diagrama esquemático del sistema estudiado (corte lateral de la vivienda).

Genera documento/figuras/diagrama_sistema.png y .pdf.
Lo que está confirmado se dibuja con línea continua; lo deducido o por
confirmar, con línea punteada (ver la sección "Ojo" del documento).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, FancyBboxPatch, Polygon
from estilo import FIG

ROJO, AZUL, AMAR, GRIS = "#c0392b", "#1f5fa8", "#f2c14e", "#555555"
SUELO, MURO, LOSA = "#d9cfc1", "#bfb6a8", "#e8e2d8"


def sensor(ax, x, y, n, confirmado=True, color="white"):
    ax.add_patch(Circle((x, y), 1.9, facecolor=color, edgecolor="black", lw=1.3,
                        ls="-" if confirmado else (0, (2, 1.5)), zorder=8))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=9, fontweight="bold", zorder=9)


def tm288(ax, x, y):
    """Medidor TM-288: caja con globo negro arriba, sobre un trípode."""
    ax.plot([x, x - 2], [y, y - 9], color=GRIS, lw=1); ax.plot([x, x + 2], [y, y - 9], color=GRIS, lw=1)
    ax.plot([x, x], [y, y - 9], color=GRIS, lw=1)
    ax.add_patch(Rectangle((x - 1.6, y), 3.2, 4.5, facecolor="#f4f4f4", edgecolor="black", lw=1, zorder=6))
    ax.add_patch(Circle((x, y + 5.8), 1.3, facecolor="black", zorder=6))


def flecha(ax, p0, p1, color, lw=1.6, rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", ls=ls, zorder=7))


def main():
    fig, ax = plt.subplots(figsize=(13, 8.6))
    ax.set_xlim(0, 140); ax.set_ylim(-2, 86); ax.set_aspect("equal"); ax.axis("off")

    # ---------------- suelo y exterior
    ax.add_patch(Rectangle((0, -2), 140, 8, facecolor=SUELO, edgecolor="none"))
    ax.text(15, 46, "EXTERIOR", ha="center", fontsize=11, color=GRIS, fontweight="bold")
    # TM-288 exterior (8) y piso B (6)
    tm288(ax, 14, 18); sensor(ax, 19.5, 26, 8, confirmado=False)
    ax.text(14, 33.5, "TM-288 exterior\n(¿a la sombra?)", ha="center", fontsize=8)
    sensor(ax, 25, 6.8, 6)
    ax.text(25, 1.5, "Piso de afuera", ha="center", fontsize=8)

    # ---------------- vivienda: muros, techo, aislante, puerta
    x0, x1, yp, yt = 34, 104, 6, 42
    ax.add_patch(Rectangle((x0, yp), 2, yt - yp, facecolor=MURO, edgecolor="black", lw=1))
    ax.add_patch(Rectangle((x1 - 2, yp), 2, yt - yp, facecolor=MURO, edgecolor="black", lw=1))
    ax.add_patch(Rectangle((x0 - 2, yt + 2.2), x1 - x0 + 4, 2, facecolor=MURO, edgecolor="black", lw=1))  # techo
    ax.add_patch(Rectangle((x0 + 2, yt), x1 - x0 - 4, 2.2, facecolor=AMAR, edgecolor="black", lw=1,
                           hatch="////", zorder=3))                                                  # aislante
    ax.annotate("Aislante en el techo (desde E2)", xy=(48, yt + 1.1), xytext=(40, yt + 9),
                fontsize=9, arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.add_patch(Rectangle((x0, yp + 2), 2, 15, facecolor="#8b5a2b", edgecolor="black", lw=1))     # puerta
    ax.text(x0 - 1, yp + 19, "Puerta", ha="right", fontsize=8)
    ax.text(x0 + 4, yt - 4.5, "HABITACIÓN", ha="left", fontsize=11, color=GRIS, fontweight="bold")

    # ---------------- losa con piso radiante (serpentín)
    ax.add_patch(Rectangle((x0 + 2, yp - 4), x1 - x0 - 4, 4, facecolor=LOSA, edgecolor="black", lw=1, zorder=2))
    xs = np.linspace(x0 + 5, x1 - 5, 400)
    ax.plot(xs, yp - 2 + 1.1*np.sin(xs*1.15), color=ROJO, lw=2, zorder=4)
    ax.text(x0 + 5, yp - 5.8, "Serpentín del piso radiante (solo E3)", fontsize=8.5, color=ROJO)

    # sensores de piso: A (4) cerca de la tubería, AB (5) lejos (por confirmar)
    sensor(ax, 88, yp + 1.9, 4, color="#e8f5ec")
    sensor(ax, 50, yp + 1.9, 5, confirmado=False, color="#e8f5ec")

    # ---------------- TM-288 interior y recorrido P1 → P2 → P3
    zonas = {"P1": 58, "P2": 70, "P3": 82}
    for zn, xz in zonas.items():
        ax.plot([xz - 2.5, xz + 2.5], [yp + 0.3, yp + 0.3], color="black", lw=3, solid_capstyle="butt", zorder=5)
        ax.text(xz, yp + 3.2, zn, ha="center", fontsize=9, fontweight="bold")
    tm288(ax, 70, yp + 14); sensor(ax, 75.5, yp + 17, 7)
    flecha(ax, (58, yp + 25), (70, yp + 25), GRIS, lw=1.2, rad=-0.4)
    flecha(ax, (70, yp + 25), (82, yp + 25), GRIS, lw=1.2, rad=-0.4)
    ax.text(70, yp + 28.5, "El TM-288 interior recorre P1 → P2 → P3\n(unos 40 min en cada zona)",
            ha="center", va="bottom", fontsize=8.5)

    # ---------------- caldero, bomba y tuberías (ubicación por confirmar)
    cx, cy = 118, 14
    ax.add_patch(FancyBboxPatch((cx, cy), 16, 17, boxstyle="round,pad=0.4", facecolor="#fbe9e7",
                                edgecolor="black", lw=1.2, ls=(0, (3, 2)), zorder=5))
    ax.text(cx + 8, cy + 13.5, "Caldero", ha="center", fontsize=10, fontweight="bold", zorder=6)
    ax.text(cx + 8, cy + 11, "(ubicación\npor confirmar)", ha="center", va="top", fontsize=7.5, zorder=6)
    sensor(ax, cx + 8, cy + 3.2, 1, color="#fde0dc")
    # tubería de ingreso (roja): caldero → piso; de salida (azul): piso → bomba → caldero
    yi, ys = yp - 1.3, yp - 2.9
    xr, xb = 108, 113
    ax.plot([cx, xr, xr, x1 - 2], [cy + 9, cy + 9, yi, yi], color=ROJO, lw=2.4, zorder=4)
    ax.plot([x1 - 2, xb, xb, cx], [ys, ys, cy + 3, cy + 3], color=AZUL, lw=2.4, zorder=4)
    flecha(ax, (xr, cy + 3), (xr, yi + 1.5), ROJO, lw=2)
    flecha(ax, (xb, cy - 4), (xb, cy - 0.5), AZUL, lw=2)
    ax.add_patch(Circle((xb, cy + 3), 1.6, facecolor="white", edgecolor="black", lw=1.2,
                        ls=(0, (2, 1.5)), zorder=6))
    ax.text(xb, cy + 3, "B", ha="center", va="center", fontsize=8, fontweight="bold", zorder=7)
    ax.text(xb + 2.3, cy - 0.6, "Bomba (deducida)", ha="left", va="top", fontsize=7.5)
    sensor(ax, xr, cy + 12.5, 2, color="#fde0dc")
    sensor(ax, xb - 2.5, ys - 2.6, 3, color="#dce9f7")
    ax.text(cx + 9, cy - 4.2, "Se enciende al inicio de cada sesión\ny calienta en ciclos de\nunos 25 min (deducido)",
            ha="center", va="top", fontsize=7.5)

    # ---------------- recuadros de información (parte superior)
    def caja(x, y, w, h, titulo, lineas, fs=8.6):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", facecolor="#fafafa",
                                    edgecolor="#999999", lw=0.9))
        ax.text(x + 1, y + h - 1.2, titulo, fontsize=9.5, fontweight="bold", va="top")
        for i, ln in enumerate(lineas):
            ax.text(x + 1, y + h - 4.6 - i*3.05, ln, fontsize=fs, va="top")

    caja(1, 53, 33, 31, "Etapas del ensayo",
         ["E1 (10–16 ago):", "   sin aislante, sin piso radiante",
          "E2 (24–26 ago):", "   aislante en el techo, sin piso",
          "E3 (11–24 set):", "   aislante en el techo + piso radiante",
          "", "Sesiones: 05:00, 12:30 y 20:00 (2 h)", "Una lectura cada 5 min"])
    caja(37, 53, 52, 31, "Sensores",
         ["1  Caldero (T_cald_int)",
          "2  Agua que entra al piso (T_tub_ing)",
          "3  Agua que sale del piso (T_tub_sal)",
          "4  Piso A: sobre el piso radiante, dentro",
          "5  Piso AB: dentro, lejos de la tubería (por confirmar)",
          "6  Piso B: piso de afuera, sin calefacción (control)",
          "7  TM-288 interior: aire, globo y humedad",
          "8  TM-288 exterior: aire, globo y humedad"], fs=8.3)
    caja(92, 53, 46, 31, "Leyenda", [])
    ly = 77.5
    ax.plot([94, 99], [ly, ly], color=ROJO, lw=2.4); ax.text(100.5, ly, "Agua caliente (ingreso)", va="center", fontsize=8.3)
    ax.plot([94, 99], [ly - 3.4, ly - 3.4], color=AZUL, lw=2.4); ax.text(100.5, ly - 3.4, "Agua de retorno (salida)", va="center", fontsize=8.3)
    ax.add_patch(Rectangle((94, ly - 8), 5, 2, facecolor=AMAR, edgecolor="black", hatch="////", lw=0.8))
    ax.text(100.5, ly - 6.9, "Aislante térmico", va="center", fontsize=8.3)
    xs2 = np.linspace(94, 99, 60); ax.plot(xs2, ly - 10.4 + 0.6*np.sin(xs2*4), color=ROJO, lw=1.6)
    ax.text(100.5, ly - 10.4, "Serpentín del piso radiante", va="center", fontsize=8.3)
    ax.add_patch(Circle((96.5, ly - 13.9), 1.3, facecolor="white", edgecolor="black", lw=1.2))
    ax.text(100.5, ly - 13.9, "Sensor: ubicación confirmada", va="center", fontsize=8.3)
    ax.add_patch(Circle((96.5, ly - 17.4), 1.3, facecolor="white", edgecolor="black", lw=1.2, ls=(0, (2, 1.5))))
    ax.text(100.5, ly - 17.4, "Por confirmar o deducido", va="center", fontsize=8.3)
    ax.add_patch(Rectangle((95.5, ly - 22.3), 2, 2.6, facecolor="#f4f4f4", edgecolor="black", lw=0.8))
    ax.add_patch(Circle((96.5, ly - 19.0), 0.8, facecolor="black"))
    ax.text(100.5, ly - 21.0, "Medidor TM-288 (globo de 40 mm)", va="center", fontsize=8.3)

    fig.savefig(FIG / "diagrama_sistema.png", dpi=220, bbox_inches="tight")
    fig.savefig(FIG / "diagrama_sistema.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
