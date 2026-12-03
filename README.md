# Metodología de la Investigación — Análisis de datos

Curso de Metodología de la Investigación (Grupo A), Ing. Mateo Alejandro Salinas Mena.
Universidad Nacional del Altiplano — Puno, Escuela Profesional de Ingeniería Mecánica Eléctrica, IX semestre.

**Documento:** [`documento/main.pdf`](documento/main.pdf). Es un solucionario y guía de estudio de **regresión lineal y ANOVA**, basado en Montgomery, *Diseño y análisis de experimentos* (2.ª ed., cap. 3 y 10).

## Contenido

| Capítulo | Tema |
|---|---|
| 1 | Introducción: objetivo, conceptos básicos, qué método usar |
| 2 | **Planteamiento de la recolección:** campañas, protocolo diario, zonas, variables, fórmulas ISO 7726 verificadas, calidad de datos, supuestos |
| 3 | **Comportamiento de los datos:** un día típico, perfiles dentro de la sesión, sistema de calefacción, zonas |
| 4 | Regresión lineal paso a paso: 2 ejemplos a mano con 6 bloques, verificados con software, y luego con todos los datos |
| 5 | ANOVA paso a paso: a mano y con todos los datos |
| 6 | Conclusiones y recomendaciones para futuras mediciones |
| Anexo A | Uso del software (Python, Google Colab, Excel) |
| Anexo B | Código comentado: cada línea con su fórmula |
| Anexos C–F | Material de apoyo de Montgomery: fórmulas del cap. 10, solucionario, Ejemplo 3-1 y guía para el examen |

## Resultado principal (caso de estudio)

Modelo: regresión lineal múltiple con variable indicadora, estimado con 216 bloques (día × horario × zona):

```
T_op = 9.24 + 0.499·T_ext + 3.13·z        (z = 1 si el sistema está activo)
R² = 0.837   ·   β₂ = 3.13 °C, IC 95 % [2.77; 3.49]
```

A igual temperatura exterior, el piso radiante activo eleva la temperatura operativa interior unos **3.1 °C**.

## Estructura

```
datos/
  excel/                     archivos de campo originales (3, 7 y 14 días)
  piso_radiante_bloques.csv  promedios por día × horario × zona (generado)
  *.csv                      datos de los ejemplos y problemas del libro
python/
  regresion.py               mínimos cuadrados matriciales (ec. 10-12 a 10-61)
  datos_campo.py             lectura de los Excel y armado de bloques
  analisis_datos.py          capítulos 2 a 6 (datos de campo)
  solucionario_cap10.py      anexo D
  anova_cap3.py              anexo E
  generar_todo.py            ejecuta todo
documento/
  main.tex                   documento principal
  capitulos/                 texto escrito a mano
  plantillas/                texto con marcadores @@clave@@
  generado/                  plantillas con los números (no editar)
  figuras/                   figuras generadas
```

## Cómo reproducir

```bash
pip install numpy scipy pandas matplotlib statsmodels openpyxl
python3 python/generar_todo.py         # números, tablas y figuras
cd documento && latexmk -pdf main.tex  # PDF
```

Ningún número del documento se escribe a mano: Python lo calcula y lo pone en las plantillas. Si cambian los Excel, basta con volver a correr los dos comandos.
