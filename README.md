# Metodología de la Investigación — Análisis de datos

Curso de Metodología de la Investigación (Grupo A), Ing. Mateo Alejandro Salinas Mena.
Universidad Nacional del Altiplano — Puno, Escuela Profesional de Ingeniería Mecánica Eléctrica, IX semestre.

**Documento:** [`documento/main.pdf`](documento/main.pdf). Es un solucionario y guía de estudio de **regresión lineal y ANOVA**, basado en Montgomery, *Diseño y análisis de experimentos* (2.ª ed., cap. 3 y 10).

## Contenido

| Capítulo | Tema |
|---|---|
| 1 | ¿Qué método usar? Tabla de decisión y respuesta para los datos de campo |
| 2 | Teoría del capítulo 10: mínimos cuadrados, ANOVA de la regresión, pruebas *t*, IC, residuos, falta de ajuste, variables indicadoras |
| 3 | **Caso de estudio:** datos de campo de calefacción por piso radiante (fase Basal frente a Activo) |
| 4 | Solucionario: Ejemplo 10-1 y problemas 10-1 a 10-9, 10-12, 10-13 y 10-14 |
| 5 | ANOVA de un factor (Ejemplo 3-1) y su modelo de regresión polinomial |
| 6 | Procedimiento paso a paso para el examen |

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
  caso_piso_radiante.py      capítulo 3
  solucionario_cap10.py      capítulo 4
  anova_cap3.py              capítulo 5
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
