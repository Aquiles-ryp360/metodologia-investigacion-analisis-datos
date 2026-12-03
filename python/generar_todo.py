"""Regenera todos los números, tablas y figuras del documento.

Uso:  python3 python/generar_todo.py
Luego: cd documento && latexmk -pdf main.tex
"""
import datos_campo
import analisis_datos
import solucionario_cap10
import anova_cap3
import diagrama_sistema
import esquemas_svg
from estilo import DATOS

if __name__ == "__main__":
    datos_campo.bloques().to_csv(DATOS / "piso_radiante_bloques.csv", index=False, float_format="%.4f")
    print("Bloques de campo .............. ok")
    analisis_datos.main()
    print("Datos de campo (cap. 2 a 6) ... ok")
    solucionario_cap10.main()
    print("Solucionario cap. 10 .......... ok")
    anova_cap3.main()
    print("ANOVA cap. 3 .................. ok")
    diagrama_sistema.main()
    print("Diagrama del sistema .......... ok")
    esquemas_svg.main()
    print("Planos SVG (figuras/esquemas) . ok")
