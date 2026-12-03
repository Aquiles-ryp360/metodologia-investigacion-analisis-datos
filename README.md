# Metodología de la Investigación — Análisis de datos

Curso de Metodología de la Investigación (Grupo A), Ing. Mateo Alejandro Salinas Mena.
Universidad Nacional del Altiplano — Puno, Escuela Profesional de Ingeniería Mecánica Eléctrica, IX semestre.

**Trabajo de investigación (para la sustentación del curso):** [`documento/informe.pdf`](documento/informe.pdf). Sigue la estructura de un informe de investigación: problema, objetivos, hipótesis, marco teórico, metodología, resultados, discusión, conclusiones, recomendaciones, referencias APA y matriz de consistencia.

**Material de apoyo:** guía de estudio completa en [`documento/main.pdf`](documento/main.pdf) (con el solucionario de Montgomery) y resumen de 4 páginas en [`documento/breve.pdf`](documento/breve.pdf). Es un solucionario y guía de estudio de **regresión lineal y ANOVA**, basado en Montgomery, *Diseño y análisis de experimentos* (2.ª ed., cap. 3 y 10).

## Contenido

| Capítulo | Tema |
|---|---|
| 1 | Introducción: objetivo, conceptos básicos, qué método usar |
| 2 | **Planteamiento de la recolección:** campañas, protocolo diario, zonas, variables, fórmulas ISO 7726 verificadas, calidad de datos, supuestos |
| 3 | **Comportamiento de los datos:** por etapa, perfiles dentro de la sesión, sistema de calefacción, sensores del piso, zonas |
| 4 | **Análisis secuencial entre etapas:** E2 frente a E1 (aislante) y E3 frente a E2 (piso radiante) |
| 5 | Regresión lineal paso a paso (Basal contra Activo): 2 ejemplos a mano verificados con software y luego todos los datos |
| 6 | ANOVA paso a paso: a mano y con todos los datos |
| 7 | Conclusiones: comparación de todas las estimaciones y recomendaciones |
| Anexo A | Uso del software (Python, Google Colab, Excel) |
| Anexo B | Código comentado: cada línea con su fórmula |
| Anexos C–F | Material de apoyo de Montgomery: fórmulas del cap. 10, solucionario, Ejemplo 3-1 y guía para el examen |

## Resultado principal

El ensayo tiene tres etapas: **E1** sin aislante ni piso radiante, **E2** con aislante en el techo y **E3** con aislante y piso radiante (ver [`ACLARACIONES_ETAPAS.md`](ACLARACIONES_ETAPAS.md)). El modelo con 216 bloques (día × horario × zona) es:

```
T_op = 9.00 − 0.07·Aislante + 3.30·Piso + 0.289·T_ext + 2.87·Tarde + 1.63·Noche     R²aj = 0.863
```

- **Aislante, sin calefacción (E2 − E1):** −0.07 °C, IC 95 % [−0.61; 0.48]. No se detectó efecto.
- **Piso radiante (E3 − E2):** **+3.30 °C**, IC 95 % [2.79; 3.81].
- Las demás formas de medirlo (Basal contra Activo, con o sin horario) dan entre 3.2 y 3.6 °C.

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

## Para trabajar con Claude

[`CLAUDE.md`](CLAUDE.md) reúne el contexto del ensayo, las decisiones de análisis, los errores que ya se corrigieron, los puntos pendientes y las reglas de redacción. Claude lo lee al empezar cada sesión. Si se confirma algo en campo, hay que actualizarlo ahí también.
