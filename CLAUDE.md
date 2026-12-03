# Guía para Claude: análisis de datos del piso radiante

Este archivo lo lee Claude al empezar cada sesión. Resume el contexto, las decisiones ya tomadas y los errores que no deben repetirse. **Léelo entero antes de editar.**

## Proyecto

- **Curso:** Metodología de la Investigación (Grupo A), UNA Puno, IX semestre. Docente: Ing. Mateo Alejandro Salinas Mena.
- **Estudiantes:** Ramos Yapo, Aquiles Taylor y Mamani Galindo, Renzo Gabriel.
- **Tema:** regresión lineal y ANOVA (Montgomery, cap. 3 y 10), aplicados a mediciones de campo de una vivienda con piso radiante.
- **Documentos:**
  - `documento/informe.pdf`: **el trabajo de investigación que se sustenta en el curso** (`informe.tex`). Estructura de informe de investigación (Hernández-Sampieri): resumen y abstract, problema, objetivos, hipótesis, marco teórico con antecedentes, metodología, resultados con contraste de hipótesis, discusión, conclusiones por objetivo, recomendaciones, referencias APA 7 y anexos (matriz de consistencia, puntos por confirmar, cálculo detallado y código). Sus capítulos propios están en `plantillas/inf_*.tex`. Reutiliza `recoleccion`, `comportamiento` y `etapas` con el comando `\demote`, que convierte un capítulo en sección. No incluye el solucionario de Montgomery.
  - `documento/main.pdf`: la versión completa, generada desde LaTeX. Termina con el capítulo "Interpretación de los resultados" (`plantillas/interpretacion.tex`).
  - `documento/breve.pdf`: la versión breve para presentar, de 4 páginas (`breve.tex` + `plantillas/breve_cuerpo.tex`). Usa los mismos números que la completa.
  - Los tres documentos comparten `documento/preambulo.tex` y `documento/referencias.tex`. Las referencias están en APA 7 y se citan con natbib: `\citep{clave}` da "(Autor, año)" y `\citet{clave}` da "Autor (año)".
  - La sección "Ojo" está en `plantillas/ojo.tex`, compartida por `main.pdf` (conclusiones) y el informe (anexo).
  - `ACLARACIONES_ETAPAS.md`: resumen de las etapas, el instrumento, los puntos pendientes y el plan de análisis.

**Mantén los dos documentos con la misma información.** Si cambias un dato o una conclusión en uno, cámbialo también en el otro.

## Cómo se genera el documento

```bash
pip install numpy scipy pandas matplotlib statsmodels openpyxl   # y rsvg-convert (librsvg) para los planos
python3 python/generar_todo.py                       # calcula números, tablas, figuras y planos
cd documento && latexmk -pdf informe.tex && latexmk -pdf main.tex && latexmk -pdf breve.tex
```

- **Todos los números del PDF salen del código.** Las plantillas (`documento/plantillas/*.tex`) llevan marcadores `@@clave@@`, y `python/analisis_datos.py` los rellena.
- **No edites `documento/generado/`:** se sobrescribe cada vez que se corre el código. El texto se cambia en `plantillas/` o en `capitulos/`, y los números en el código.
- **Si agregas un número nuevo,** calcúlalo en el código (`ctx["clave"] = ...`) y ponlo en la plantilla como `@@clave@@`. Nunca escribas a mano un resultado.
- **Antes de subir cambios,** corre `generar_todo.py`, compila el PDF y confirma que no quedan `@@` sin rellenar ni referencias indefinidas en `main.log`.

## Los datos

### Etapas

| Etapa | Archivo | Fechas (2026) | Aislante | Piso radiante |
|---|---|---|---|---|
| E1 | `datos/excel/7_dias_oficial.xlsx` | 10 al 16 de agosto | No | No |
| E2 | `datos/excel/3_dias_oficial.xlsx` | 24 al 26 de agosto | Sí, en el techo | No |
| E3 | `datos/excel/14_dias_oficial.xlsx` | 11 al 24 de setiembre | Sí, en el techo | Sí |

- **El aislante está solo en el techo.** Los muros, las ventanas y el piso no se aislaron.
- **La columna `Fase` no distingue E1 de E2:** las dos dicen `Basal`. Usa la columna `Etapa`, que crea el código.

### Cómo se tomaron las lecturas

- **Sesiones:** tres por día, de 2 h cada una (mañana 05:00–07:00, tarde 12:30–14:30, noche 20:00–22:00).
- **Frecuencia:** una lectura cada 5 min.
- **Ventana común:** E3 tiene dos lecturas más por sesión. Se quitan las de 07:05, 07:10, 14:35, 14:40, 22:05 y 22:10, y quedan 1800 lecturas.
- **Zonas:** un solo equipo recorre P1, P2 y P3 en ese orden. **Zona y hora van juntas.**
- **Unidad de análisis:** el bloque, es decir, el promedio de una zona en una sesión. Son 216 bloques (63, 27 y 126). Las lecturas cada 5 min no son independientes (Durbin-Watson = 0.24).

### Sensores

- **Piso A:** sobre el piso radiante, dentro de la habitación (confirmado).
- **Piso B:** piso de afuera, sin calefacción; sirve de control (confirmado).
- **Piso AB:** solo existe en E3. Según los datos, está dentro de la habitación pero lejos de la tubería. **Es deducido, no confirmado.**
- **Caldero y tuberías:** `T_tub_ing` es el agua que entra al piso y `T_tub_sal` la que sale. En E3 faltan los últimos 25 min de cada sesión.

### Instrumento (TM-288 de Tenmars)

- **Qué mide:** temperatura del aire, temperatura del globo negro (de plástico, 40 mm), humedad relativa y WBGT. **No mide radiación, irradiancia ni viento.**
- **`T_radc_int` se calcula,** no se mide: ISO 7726 con convección natural, D = 0.04 m y ε = 0.95. **`T_op_int`** es (T_aire + T_radc)/2. Las dos fórmulas están verificadas en todas las filas.
- **ε = 0.95 es un supuesto,** y también lo es que el aire esté quieto (velocidad no medida).
- **Fuente de la fórmula:** ecuación 7 de Evren et al. (2025, *Nature Communications*), basada en la ISO 7726:1998.
- **El globo es de 40 mm,** y la ISO recomienda 150 mm. Con un globo de ese tamaño, T_r es poco confiable (Teitelbaum et al., 2022), así que se usa para comparar etapas, no como valor absoluto.
- **Rangos del manual:** aire de 0 a 50 °C y globo de 0 a 80 °C, con tolerancias válidas solo entre 15 y 40 °C. Hay lecturas exteriores bajo 0 °C, fuera del rango.
- **Lo que no mide el TM-288:** las temperaturas del piso, del caldero y de las tuberías. Vienen de otros sensores, todavía sin identificar.

### Esquema del sistema

- **Convención:** lo confirmado va con línea continua y lo deducido o por confirmar, con línea punteada. Hoy van punteados el sensor AB, el TM-288 exterior, la ubicación de la caldera y la bomba.
- **Cuando se confirme algo en campo,** cambia el estilo de línea en `python/esquemas_svg.py`.
- **Planos vectoriales:** `python/esquemas_svg.py` genera en `documento/figuras/esquemas/` cinco SVG, y su versión PDF para LaTeX: corte lateral, planta, circuito hidráulico, detalle del piso y sesión típica. Los números de los planos 03 a 05 salen de los datos.
  - Para convertirlos a PDF: `rsvg-convert -f pdf archivo.svg -o archivo.pdf`.
  - En la planta, la extensión del serpentín y la ubicación de la puerta, la ventana y las zonas son ilustrativas.
  - La altura de ≈1.1 m del TM-288 es un supuesto.

## Decisiones de análisis (no cambiarlas sin motivo)

- **Variable respuesta:** `T_op_int`.
- **Modelo principal:** `T_op ~ Aislante + Piso + T_ext + C(Horario)` sobre los bloques. Aislante = 1 en E2 y E3; Piso = 1 en E3. Así, β_Aislante = E2 − E1 y β_Piso = E3 − E2.
- **El efecto del sistema se mide con E3 − E2,** porque es la única comparación en que solo cambia el piso.
- **Juntar E1 y E2 como `Basal`** se permite en los capítulos siguientes, porque se probó que no difieren (p = 0.81). Hay que decirlo siempre que se haga.
- **Intervalo robusto:** Newey-West con 3 rezagos y los bloques en orden cronológico (Mañana → Tarde → Noche como categoría ordenada, no en orden alfabético).
- **Importancia relativa:** β estandarizado y η² parcial. Los coeficientes en °C no se comparan entre sí.

## Resultados de referencia (para detectar cambios inesperados)

| Resultado | Valor |
|---|---|
| Piso radiante (E3 − E2) | +3.30 °C (IC 95 %: 2.79 a 3.81; Newey-West: 2.81 a 3.80) |
| Aislante (E2 − E1) | −0.07 °C (p = 0.81) |
| R² ajustado | 0.863 |
| Coeficiente de T_ext | 0.289 |
| η² parcial | piso 0.44, T_ext 0.20, horario 0.19 |
| Lecturas con T_op ≥ 18 °C | 1.7 % en E1, 1.8 % en E2 y 24.0 % en E3 |

Si el código da números distintos, revisa la ventana horaria, el armado de bloques y el orden por horario antes de cambiar el texto.

## Errores ya corregidos: no los repitas

1. **"P3 es la zona más caliente."** Falso: las zonas se miden en orden de tiempo, y en E3 la diferencia es tiempo de calentamiento. Se trata como limitación.
2. **"Fase basal contra activa" como diseño.** Son tres etapas. Basal junta E1 y E2 y solo se usa después de justificarlo.
3. **"VIF máximo 7.2 por Aislante y Piso."** El 7.2 es de la indicadora Tarde, que se relaciona con T_ext. Aislante y Piso tienen VIF de unos 2.4.
4. **Dos valores p de aislante × horario sin explicar.** p = 0.114 es con E1 y E2 solamente; p = 0.053 es con los 216 bloques. Siempre se dice de qué modelo sale cada uno.
5. **Ordenar los bloques con `sort_values(["Fecha","Horario","ZONA"])` sin categoría ordenada.** Así queda en orden alfabético (Mañana, Noche, Tarde), que no es cronológico.
6. **"Se midió la radiación / irradiancia."** No: `T_r` se calcula a partir del globo. La irradiancia σ·T_r⁴ es la misma información en W/m², y **no es radiación solar**.
7. **Olvidar recortar E3 a la ventana común** o presentar las 1884 lecturas como si fueran independientes.
8. **Escribir "el aislante no tiene efecto".** Lo correcto es "no se detectó un efecto": E2 tiene solo 3 días.

## Puntos pendientes (sección "Ojo")

Están en `ACLARACIONES_ETAPAS.md` (sección 8) y en el capítulo de conclusiones del PDF (tabla "Estado de cada punto del ensayo"). Cuando el equipo de campo confirme alguno, pásalo de "por aclarar" a "confirmado" **en los dos documentos**. Hoy faltan estos:

- la ubicación exacta y la altitud de la vivienda (el informe dice "región Puno");
- la ubicación del sensor AB;
- la caída de unos 2 °C del piso B cuando arranca la bomba;
- las horas reales de encendido y apagado del caldero;
- los instrumentos del piso, el caldero y las tuberías;
- si se usaron uno o dos TM-288 (hay datos interiores y exteriores a la misma hora);
- la emisividad del globo y la velocidad del aire;
- las condiciones de uso del manual del TM-288 (aire ≥ 0.3 m/s, humedad < 80 %) y la versión del manual;
- si el equipo exterior estaba a la sombra;
- el pico de 20.1 °C de la tubería en E2;
- el piso A del 10 de agosto.

## Fuentes del marco teórico (verificadas)

Los antecedentes del informe salen de fuentes revisadas. Si se agrega una fuente, hay que leerla antes de citarla.

- **Qquelcca y Aguilar (2022):** tesis de la UNAJ sobre piso radiante solar en Juliaca.
- **Linares y Cuéllar (2022):** *Anales Científicos* 83(1), sobre Santa Rosa, Puno.
- **Martín Wieser et al. (2021):** *Estoa* 10(19), sobre Orduña, Puno.
- **Ponce-Gonzales et al. (2021):** *TECNIA* 31(1), sobre Imata, Arequipa.
- **Olesen (2002):** *ASHRAE Journal* 44(7).
- **Teitelbaum et al. (2022):** *Scientific Reports*.
- **Evren et al. (2025):** *Nature Communications*.
- **OMS (2018):** recomienda 18 °C en el interior.
- **Caretas (2026):** reporta −20.8 °C en Mazo Cruz.
- **PCM (s. f.):** plan multisectorial ante heladas y friaje.

## Reglas de redacción

- **Idioma:** español, con oraciones cortas y una idea por oración. Explicar como para un compañero del curso.
- **Formato de números:** punto decimal, unidades siempre (°C, %, W/m²), intervalos como "IC 95 %: a a b".
- **Cómo reportar un resultado:** cuánto cambia, en qué unidades y con qué intervalo. No basta con "se rechaza H₀".
- **Prudencia:** "no se detectó" en vez de "no hay efecto"; "tendencia" cuando p está entre 0.05 y 0.15.
- **Origen de cada dato:** marcarlo como **confirmado**, **comprobado con los datos**, **deducido** o **supuesto**. Lo deducido o supuesto nunca se presenta como medido.
- **Estructura del texto:** cada sección empieza por la conclusión y después muestra la evidencia (tabla, figura, prueba).
- **Coherencia:** el `.md` y el PDF dicen lo mismo, con los mismos números.

## Flujo de trabajo con git

- **Antes de editar:** haz `git pull`. Aquiles y Renzo trabajan en paralelo, y ya hubo una vez en que un commit hecho sobre una versión vieja borró cambios.
- **Commits:** cambios pequeños, con un mensaje en español que diga qué se cambió y por qué.
- **Cambios grandes de contenido:** usa una rama y un pull request. Las correcciones menores pueden ir directo a `main`.
