"""Regenera todos los números, tablas y figuras del documento.

Uso:  python3 python/generar_todo.py
Luego: cd documento && latexmk -pdf main.tex
"""
import datos_campo
import caso_piso_radiante
import solucionario_cap10
import anova_cap3
from estilo import DATOS

if __name__ == "__main__":
    datos_campo.bloques().to_csv(DATOS / "piso_radiante_bloques.csv", index=False, float_format="%.4f")
    print("Bloques de campo .............. ok")
    caso_piso_radiante.main()
    print("Caso piso radiante ............ ok")
    solucionario_cap10.main()
    print("Solucionario cap. 10 .......... ok")
    anova_cap3.main()
    print("ANOVA cap. 3 .................. ok")
