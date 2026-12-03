"""Estilo común de las figuras y rutas del proyecto."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
FIG = RAIZ / "documento" / "figuras"
FIG.mkdir(parents=True, exist_ok=True)

AZUL, NARANJA, GRIS, VERDE, ROJO = "#1f4e79", "#d9822b", "#6b6b6b", "#2e8b57", "#b03a2e"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8,
    "savefig.dpi": 200, "savefig.bbox": "tight", "figure.figsize": (6.2, 3.8),
})


def guardar(fig, nombre):
    fig.savefig(FIG / nombre)
    plt.close(fig)
