# Aclaraciones: las tres etapas del ensayo de piso radiante

Análisis de datos · Metodología de la Investigación · UNA Puno · 3 de diciembre de 2026

## Resumen

> **Trabajo de investigación del curso:** [`documento/informe.pdf`](documento/informe.pdf). **Material de apoyo:** versión completa en [`documento/main.pdf`](documento/main.pdf) (con el capítulo "Interpretación de los resultados" al final) y versión breve en [`documento/breve.pdf`](documento/breve.pdf).

El ensayo no tiene dos fases (basal y activa), sino **tres etapas**: en cada una se agregó algo a la vivienda. Descontando la temperatura exterior y el horario:

- **Aislante en el techo, sin calefacción** (E2 frente a E1): no se detectó un cambio en la temperatura operativa media. La diferencia es −0.07 °C, con IC 95 % de −0.61 a 0.48 °C y p = 0.81.
- **Piso radiante** (E3 frente a E2, las dos con aislante): la temperatura operativa **sube 3.30 °C**, con IC 95 % de 2.79 a 3.81 °C y p < 0.001.

---

## 1. Las etapas

| Etapa | Archivo | Fechas (2026) | Aislante | Piso radiante | Lecturas usadas | Bloques |
|---|---|---|---|---|---|---|
| E1 | `7_dias_oficial.xlsx` | 10 al 16 de agosto | No | No | 525 | 63 |
| E2 | `3_dias_oficial.xlsx` | 24 al 26 de agosto | Sí, en el techo | No (caldero apagado, ~12 °C) | 225 | 27 |
| E3 | `14_dias_oficial.xlsx` | 11 al 24 de setiembre | Sí, en el techo | Sí | 1050 de 1134 | 126 |

- **Bloque:** promedio de una zona (P1, P2 o P3) en un horario de un día. Se usan bloques porque las lecturas cada 5 min no son independientes: con ellas, el estadístico de Durbin-Watson da 0.24, cuando sin dependencia debería estar cerca de 2.
- **Misma ventana horaria:** E3 tiene dos lecturas más por sesión. Se quitaron las de 07:05, 07:10, 14:35, 14:40, 22:05 y 22:10, y así las tres etapas cubren 05:00–07:00, 12:30–14:30 y 20:00–22:00.
- **Sensores del piso:**
  - **T_piso_A** mide la superficie del piso radiante, dentro de la habitación.
  - **T_piso_B** mide el piso de afuera, sin calefacción, y sirve como referencia.
  - **T_piso_AB** solo existe en E3. Según los datos, está dentro de la habitación pero más lejos de la tubería (ver la sección 3). Hay que confirmarlo en campo.
- **La columna `Fase` no distingue E1 de E2:** las dos aparecen como `Basal`, aunque E2 ya tiene el aislante. El análisis se hace por etapa, no con esa columna.

### Esquema del sistema

![Esquema del sistema estudiado y ubicación de los sensores](documento/figuras/esquemas/01_corte_lateral.svg)

*Corte lateral, sin escala. Los elementos con línea punteada son deducidos de los datos o están por confirmar en campo (sección 8). Los planos (corte lateral, planta, circuito hidráulico, detalle del piso y sesión típica) se generan con `python/esquemas_svg.py` y están en `documento/figuras/esquemas/`.*

## 2. Qué mide cada comparación

| Comparación | Qué cambia | Qué mide |
|---|---|---|
| E2 − E1 | Se agrega el aislante en el techo | Efecto del aislante, sin calefacción |
| **E3 − E2** | **Se agrega el piso radiante** | **Efecto del piso radiante, con aislante en las dos etapas** |
| E3 − E1 | Se agregan los dos | Efecto combinado |

El efecto del sistema se mide con **E3 − E2**, la única comparación en la que solo cambia el piso radiante.

No hubo una etapa con piso radiante y sin aislante. Por eso no se puede saber si el piso rinde distinto con aislante o sin él; en términos estadísticos, no se puede probar la interacción aislante × piso.

## 3. Comportamiento de cada etapa

### Promedios por etapa

Promedios calculados sobre las lecturas.

| Variable | E1: sin aislante ni piso | E2: con aislante, sin piso | E3: con aislante y piso |
|---|---|---|---|
| T_aire_ext (°C) | 6.14 | 5.48 | 6.37 |
| T_aire_int (°C) | 9.81 | 9.49 | 12.47 |
| T_radc_int (°C) | 14.73 | 14.54 | 18.60 |
| **T_op_int (°C)** | **12.27** | **12.01** | **15.53** |
| T_op − T_ext (°C) | 6.12 | 6.53 | 9.16 |
| T_piso_A (°C) | 7.54 | 7.14 | 16.25 |
| T_piso_B (°C) | 6.21 | 5.77 | 7.04 |
| H_rel_int (%) | 56.2 | 52.6 | 50.2 |

### T_op_int por horario (°C)

| Horario | E1 | E2 | E3 |
|---|---|---|---|
| Mañana (05:00–07:00) | 9.27 | 9.86 | 12.57 |
| Tarde (12:30–14:30) | 15.73 | 15.00 | 18.47 |
| Noche (20:00–22:00) | 11.80 | 11.19 | 15.56 |

### E1: sin aislante y sin piso radiante

- La temperatura interior sigue a la exterior. En promedio, el interior está 6.1 °C por encima del exterior, por la inercia térmica de la vivienda y el calor que gana con el sol durante el día.
- La mañana es el momento más frío: 9.3 °C de temperatura operativa, con 1.1 °C afuera.
- Entre la noche y la mañana siguiente, la temperatura operativa baja 2.8 °C en promedio (6 noches).

### E2: con aislante en el techo y sin piso radiante

- **En promedio no se distingue de E1:** a igual clima y horario, la diferencia es de −0.07 °C, con IC 95 % de −0.61 a 0.48 °C.
- **Por horario aparece la tendencia que se esperaría de un aislante en el techo**, aunque ninguna diferencia es significativa. La interacción aislante × horario da p = 0.11 con estos datos (solo E1 y E2); con los 216 bloques da p = 0.053 (paso 8 del plan). Ninguno llega a 0.05: es una tendencia, no un efecto demostrado. Cada horario se ajustó por separado con E1 y E2, controlando por T_ext:

  | Horario | T_op (°C) | T_radc (°C) | Posible explicación física |
  |---|---|---|---|
  | Mañana | +0.40 (p = 0.13) | +0.49 (p = 0.07) | El techo pierde menos calor hacia el cielo durante la noche |
  | Tarde | −0.47 (p = 0.36) | −0.39 (p = 0.58) | Entra menos calor del sol a través del techo |
  | Noche | −0.27 (p = 0.17) | −0.12 (p = 0.52) | Casi sin cambio |

  El aislante cambia sobre todo la temperatura de la superficie interior del techo, y esa superficie la "ve" el globo termómetro. Por eso la señal más clara aparece en la temperatura radiante, en la mañana.
- **Por qué no hay ganancia en promedio:** el aislante reduce las pérdidas de calor, pero sin calefacción hay poco calor extra que conservar. Su beneficio debería notarse con el sistema encendido, pero con estos datos no se puede comprobar, porque no hubo una etapa con piso y sin aislante.
- La humedad relativa interior es unos 3 puntos menor que en E1, una diferencia que no llega a ser significativa (p = 0.054).

### E3: con aislante en el techo y con piso radiante

**El sistema funciona solo durante cada sesión de medición: se enciende al empezar y trabaja en ciclos.**

1. **Arranque.** El caldero parte de unos 15–22 °C. A los 20 minutos llega a unos 40 °C, y en los ciclos siguientes, a 50–60 °C.
2. **Ciclos de 25 minutos.** Cuando el caldero se calienta, el agua caliente pasa al piso: la temperatura del caldero baja y la del agua de ingreso (`T_tub_ing`) sube de golpe. Esto ocurre a estas horas:
   - Mañana: 05:25, 05:50, 06:15 y 06:40.
   - Tarde: 12:55, 13:20, 13:45 y 14:10.
   - Noche: 20:25, 20:50, 21:15 y 21:40.
3. **Respuesta del piso.** El piso A sube por escalones después de cada descarga. Entre el inicio y el final de la sesión gana unos 5.5 °C; en la mañana, por ejemplo, pasa de 10.0 a 15.6 °C.
4. **Respuesta del ambiente.** Dentro de la sesión, la temperatura operativa sube 2.4 °C en la mañana, 1.7 °C en la noche y 0.7 °C en la tarde.
5. **Calor residual.** Al empezar la sesión, cuando el caldero todavía está frío, la vivienda ya está más templada que en E2. A las 05:00 la temperatura operativa es de 11.1 °C, frente a 9.9 °C en E2, y a las 20:00 es de 14.4 °C, frente a 11.4 °C. Parte del calor de una sesión queda guardado en el piso para la siguiente.
6. **Faltan datos del caldero y las tuberías** en los últimos 25 minutos de cada sesión (06:45–07:10, 14:15–14:40 y 21:45–22:10). Son 252 lecturas del archivo original. Lo más probable es que el sistema ya estuviera apagado, pero hay que confirmarlo.

| Hora (mañana, E3) | T_cald_int (°C) | T_tub_ing (°C) | T_piso_A (°C) | T_op_int (°C) |
|---|---|---|---|---|
| 05:00 (inicio) | 15.0 | 12.9 | 10.0 | 11.1 |
| 05:20 | 39.3 | 13.8 | 9.1 | 11.5 |
| 05:25 (1.ª descarga) | 28.0 | 26.8 | 10.7 | 11.7 |
| 05:50 (2.ª descarga) | 34.7 | 34.7 | 13.0 | 12.3 |
| 06:15 (3.ª descarga) | 36.2 | 36.5 | 15.3 | 12.9 |
| 06:40 (4.ª descarga) | 40.6 | 40.2 | 16.9 | 13.5 |
| 07:00 (fin) | — | — | 15.6 | 13.5 |

Promedio de los 14 días. Los guiones indican lecturas sin dato.

**Qué significa esto para las zonas.** Un solo equipo mide P1, P2 y P3 una tras otra durante la sesión.

- **En E3** la temperatura operativa sube de P1 a P3: 14.7, 15.6 y 16.4 °C.
- **En E1 y E2** casi no cambia: queda entre 11.8 y 12.5 °C.

La "diferencia entre zonas" refleja el tiempo que el sistema lleva encendido, no la ubicación. No debe interpretarse como una diferencia entre lugares de la vivienda.

### Sensores del piso en E3: qué mide cada uno

| Indicador (E3) | Piso A | Piso AB | Piso B |
|---|---|---|---|
| Promedio (°C) | 16.2 | 14.4 | 7.0 |
| Al inicio de la sesión de la mañana, antes de calentar (°C) | 10.0 | 9.7 | 5.6 |
| Cambio entre el inicio y el apagado del caldero, por sesión (°C) | +6.9 a +8.6 | +3.4 a +4.9 | −1.2 a −3.1 |
| Correlación de sus cambios cada 5 min con los de T_tub_ing | 0.67 | 0.31 | −0.21 |
| Correlación con el piso A (Spearman) | 1 | 0.94 | 0.64 |
| Correlación con T_aire_ext (Spearman) | 0.51 | 0.60 | 0.83 |

- **Piso A** (sobre el piso radiante, dentro de la habitación): responde de inmediato a cada descarga de agua caliente, por escalones.
- **Piso AB** (ubicación deducida de los datos): está **dentro de la habitación, sobre el piso calefaccionado, pero más lejos de la tubería**. Puede estar entre dos tubos, en el borde de la zona calefaccionada o hacia el final del circuito. Lo indican tres cosas:
  - antes de calentar marca casi lo mismo que A, así que guarda el mismo calor;
  - responde a las descargas, pero con menos intensidad y algo de retraso;
  - se mueve igual que A (ρ = 0.94) y sigue poco al exterior.

  Su promedio queda al 80 % del camino entre B y A. **Hay que confirmarlo en campo.**
- **Piso B** (piso de afuera): sigue al clima exterior (ρ = 0.83) y no recibe calor del sistema.
- **Observación para revisar:** el piso B baja unos 2 °C justo cuando arranca la circulación del agua (05:25). Hay tres posibles causas:
  - el agua fría que quedó en la tubería pasa cerca del sensor;
  - se abre una puerta para operar el caldero;
  - la bomba produce interferencia eléctrica en el sensor.

## 4. Efecto de cada cambio (regresión con los bloques)

Se usan dos variables indicadoras, Aislante = 1 en E2 y E3 y Piso = 1 en E3, y se controla por la temperatura exterior y el horario. La mañana es la referencia.

```
T_op = 9.00 − 0.07·Aislante + 3.30·Piso + 0.289·T_ext + 2.87·Tarde + 1.63·Noche
```

n = 216 bloques · R² ajustado = 0.863 · F = 271.2 (p < 0.001) · Durbin-Watson = 1.37

| Comparación | Efecto en T_op (°C) | IC 95 % | IC 95 % robusto (Newey-West, 3 rezagos) | p | Conclusión |
|---|---|---|---|---|---|
| Aislante (E2 − E1) | −0.07 | −0.61 a 0.48 | −0.55 a 0.42 | 0.81 | No significativo |
| **Piso radiante (E3 − E2)** | **+3.30** | **2.79 a 3.81** | **2.81 a 3.80** | **< 0.001** | **Significativo** |
| Combinado (E3 − E1) | +3.23 | — | — | < 0.001 | Significativo |

Con el mismo modelo aplicado a otras variables:

| Variable | Aislante (E2 − E1) | Piso radiante (E3 − E2) |
|---|---|---|
| T_aire_int (°C) | −0.13 (p = 0.58) | +2.76 (p < 0.001) |
| T_piso_A (°C), dentro de la habitación | −0.32 (p = 0.63) | +9.15 (p < 0.001) |
| T_piso_B (°C), piso de afuera | −0.11 (p = 0.80) | +0.85 (p = 0.037) |
| H_rel_int (%) | −3.04 (p = 0.054) | −3.07 (p = 0.036) |

El piso A sube 9.15 °C y el piso B solo 0.85 °C. El calor se queda en la habitación, y el piso B funciona como control: confirma que la subida del piso A se debe al sistema y no al clima.

**ANOVA tipo II del modelo** (la etapa como un factor de 3 niveles):

| Factor | F | p | η² parcial |
|---|---|---|---|
| Etapa | 190.5 | < 0.001 | 0.64 |
| T_aire_ext | 53.7 | < 0.001 | 0.20 |
| Horario | 24.7 | < 0.001 | 0.19 |

La etapa es lo que más influye en la temperatura interior, y dentro de la etapa casi todo el efecto viene del piso radiante. La pendiente de T_ext es igual en las tres etapas (F = 1.02, p = 0.36): el clima exterior afecta igual al interior, haya aislante o no.

## 5. Qué cambia en el análisis

1. **Analizar tres etapas, no "basal contra activo".** Si se juntan E1 y E2 como basal, el resultado casi no cambia (+3.25 °C), porque no se detectó diferencia entre ellas. Aun así, el efecto del sistema debe medirse contra E2, y la igualdad entre E1 y E2 debe probarse y reportarse, no suponerse.
2. **Reportar el aislante como un resultado más.** Sin calefacción, no se detectó que el aislante del techo cambie la temperatura interior media. Solo hay una tendencia, no significativa: algo más de calor en la mañana y algo menos en la tarde.
3. **Describir cómo opera el sistema.** Se enciende al inicio de cada sesión y trabaja en ciclos de 25 minutos. Esto explica por qué la mañana sigue fría: a las 05:00 el caldero arranca frío.
4. **Tratar las zonas como tiempo de calentamiento.** La comparación entre zonas pasa a las limitaciones.

## 6. Limitaciones

- **E2 tiene solo 3 días (27 bloques).** El intervalo del aislante (±0.55 °C) no permite descartar efectos menores a medio grado.
- **Las etapas fueron sucesivas, no intercaladas** (agosto y luego setiembre). La regresión descuenta la temperatura exterior, pero no la radiación solar ni el viento.
- **No hubo una etapa con piso radiante y sin aislante.** No se sabe cuánto del efecto del piso depende del aislante.
- **El aislante solo está en el techo.** Los muros, las ventanas y el piso siguen sin aislar, y por ahí se sigue perdiendo calor.
- **La ubicación del sensor AB se dedujo de los datos**; falta confirmarla en campo.
- **El piso B baja unos 2 °C cuando arranca la bomba.** Hay que descartar una interferencia eléctrica o una puerta abierta.
- **Hay un dato raro del 10 de agosto (E1):** ese día el piso A promedió 12.3 °C, frente a unos 5–8 °C en los demás días. Conviene revisar ese sensor.

## 7. El instrumento y cómo se obtuvieron los datos

El aire, el globo y la humedad, interiores y exteriores, se midieron con el **medidor de estrés térmico Tenmars TM-288**, de clase 2 según la norma JIS B 7922. Trae un globo negro de plástico de 40 mm.

**El equipo mide cuatro cosas:** la temperatura del aire, la temperatura del globo negro, la humedad relativa y el índice WBGT (este último no se registró). **No mide radiación, irradiancia ni velocidad del aire.**

| Magnitud | Rango (manual) | Tolerancia (solo entre 15 y 40 °C) | En los datos |
|---|---|---|---|
| Aire (T_a) | 0–50 °C | ±0.8 °C | Interior: solo el 8.0 % está entre 15 y 40 °C. Exterior: el 9.2 % está bajo 0 °C (mínimo −5.3 °C) |
| Globo (T_g) | 0–80 °C | ±0.6 °C | Interior: el 45.0 % está entre 15 y 40 °C. Exterior: el 4.4 % está bajo 0 °C (mínimo −3.9 °C) |
| Humedad relativa | 20–80 % (±5 %); fuera de ese rango, ±7 % | — | Exterior: el 7.2 % está fuera de 20–80 % |

**Condiciones de uso del manual:** de 0 a 50 °C, humedad relativa menor de 80 % sin condensación y velocidad del aire de al menos 0.3 m/s. Esta última choca con el supuesto de aire quieto del cálculo de T_r. Falta confirmar a qué medición se refiere y qué versión del manual corresponde al equipo, porque hay versiones con tolerancias distintas (aire ±0.6 °C, humedad 30–90 %). Aquí se usan los valores de la tabla.

### Cómo se obtuvo la radiación

1. El equipo registra T_a y T_g.
2. Con la fórmula de la ISO 7726:1998 para convección natural se calcula la **temperatura radiante media** T_r, con D = 0.04 m y ε = 0.95. Es la ecuación 7 de Evren et al. (2025).
   - El diámetro es el del globo del TM-288.
   - La emisividad no figura en el manual: es un supuesto, el valor típico de un globo negro mate.
3. Con T_a y T_r se calcula la **temperatura operativa**: T_op = (T_a + T_r)/2.

Se comprobó en las 1884 filas que los Excel usan exactamente estas fórmulas.

### Supuestos que hay que declarar

- **Aire quieto.** La velocidad del aire no se midió, y la fórmula de convección natural vale si el aire se mueve a menos de unos 0.06 m/s. Así cambiarían los resultados con otras velocidades:

  | Velocidad del aire | T_r media | T_op media |
  |---|---|---|
  | Aire quieto (lo que usan los Excel) | 17.0 °C | 14.1 °C |
  | 0.1 m/s | 17.8 °C | 14.6 °C |
  | 0.2 m/s | 19.5 °C | 15.4 °C |

  El supuesto mueve todas las etapas en la misma dirección, así que afecta poco a la diferencia entre ellas.
- **La incertidumbre se amplifica.** Cada grado de error del globo cambia T_r en unos 2 °C. Con las tolerancias del manual, T_r tiene una incertidumbre de unos ±1.4 °C y T_op de unos ±0.6 °C. Como el mismo equipo midió las tres etapas, ese error se cancela al compararlas.

- **El globo es pequeño.** La ISO 7726 recomienda 150 mm, y el del TM-288 mide 40 mm, el tamaño de una pelota de ping-pong. Teitelbaum et al. (2022) muestran que con globos de ese tamaño la T_r es poco confiable por un sesgo de convección. Por eso T_r y T_op se usan para comparar etapas medidas con el mismo equipo, no como valores absolutos exactos.

### Sobre la "irradiancia"

Con T_r se puede calcular la irradiancia radiante media, σ·T_r⁴. Da unos 390 W/m² sin el sistema y 411 W/m² con el sistema.

- Es la misma información que T_r, solo que en otras unidades.
- **No es radiación solar.** La radiación solar no se puede obtener del globo exterior, porque falta la velocidad del viento.
- En la tarde, el globo exterior marca apenas 4.3 °C más que el aire, así que probablemente estaba a la sombra o con viento.

### Lo que no mide el TM-288

El piso (A, AB y B), el caldero y las tuberías se midieron con otros sensores. Hay que identificar su marca, modelo y tipo (de contacto o infrarrojo).

### Cómo explicarlo en la sustentación

> "La temperatura de globo y la del aire se midieron con el TM-288. La temperatura radiante media no se midió: se calculó con la ecuación de la ISO 7726, con el diámetro del globo del equipo (40 mm), una emisividad de 0.95 y el supuesto de aire quieto. Con ellas se obtuvo la temperatura operativa, que es nuestra variable respuesta. Como el mismo equipo midió las tres etapas, los errores del instrumento afectan a todas por igual, y el efecto que reportamos es una diferencia entre etapas."

## 8. Ojo: lo confirmado y lo que falta aclarar

| Punto | Estado | Detalle |
|---|---|---|
| Tres etapas (E1, E2, E3) | Confirmado en campo | E1 sin aislante ni piso; E2 con aislante; E3 con aislante y piso |
| Aislante en el techo | Confirmado en campo | Muros, ventanas y piso sin aislar |
| Sensor piso A | Confirmado en campo | Sobre el piso radiante, dentro de la habitación |
| Sensor piso B | Confirmado en campo | Piso de afuera, sin calefacción; sirve de control |
| Fórmulas de T_r y T_op | Comprobado con los datos | ISO 7726, iguales en las 1884 filas |
| Globo de 40 mm | Comprobado con el fabricante | Es el diámetro del globo del TM-288 |
| **Ubicación y altitud de la vivienda** | **Por precisar** | Vivienda de la región Puno; anotar distrito, coordenadas y altitud |
| **Ubicación del sensor piso AB** | **Deducido de los datos** | Dentro de la habitación, lejos de la tubería. Confirmarlo en campo |
| **Caída del piso B al arrancar la bomba** | **Por explicar** | Baja unos 2 °C a las 05:25. ¿Agua fría en la tubería, una puerta abierta o interferencia eléctrica de la bomba? |
| **Encendido y apagado del sistema** | **Deducido de los datos** | Ciclos de 25 min desde el inicio de cada sesión. Anotar las horas reales |
| **Instrumento del piso, caldero y tuberías** | **Por identificar** | El TM-288 no mide superficies ni agua |
| **¿Uno o dos TM-288?** | **Por aclarar** | Hay datos interiores y exteriores a la misma hora: tuvo que haber dos equipos, u otro instrumento afuera |
| **Emisividad del globo (0.95)** | **Supuesto** | No figura en el manual |
| **Tamaño del globo (40 mm)** | **Limitación del equipo** | La ISO 7726 recomienda 150 mm; con 40 mm, T_r es menos confiable (Teitelbaum et al., 2022) |
| **Velocidad del aire** | **No medida** | Se supone aire quieto (menos de unos 0.06 m/s) |
| **Condiciones de uso del manual** | **Por aclarar** | El manual pide aire a 0.3 m/s o más y humedad bajo 80 %, sin condensación; hay versiones del manual con tolerancias distintas (aire ±0.6 °C, humedad 30–90 %). Confirmar el modelo y la versión |
| **Lecturas fuera de rango** | **Limitación del equipo** | El 9.2 % del aire exterior está bajo 0 °C, fuera del rango del TM-288 |
| **Equipo exterior** | **Por aclarar** | ¿Estaba a la sombra? |
| **Pico de la tubería en E2** | **Por revisar** | 20.1 °C el 26 de agosto a las 06:55, con el sistema apagado |
| **Piso A del 10 de agosto** | **Por revisar** | Promedió 12.3 °C, frente a 5.3–7.7 °C en los demás días |

> **Ojo en la sustentación:** un punto "deducido" o "supuesto" se presenta así, nunca como un hecho medido. Ninguno de estos puntos cambia el resultado principal (+3.30 °C por el piso radiante), porque afectan a todas las etapas por igual o solo a variables secundarias.

## 9. Plan de análisis, paso a paso

Cada paso corrige una limitación del anterior. Se empieza comparando medias y se llega a un modelo que separa el efecto del piso, el del aislante, el del clima y el de la hora. Los resultados de los pasos 3 en adelante están calculados con los bloques.

1. **Preparar los datos.**
   - **Qué:** unir los tres Excel con una columna `Etapa` (E1, E2, E3), recortar E3 a la ventana común y verificar que T_op = (T_aire + T_radc)/2.
   - **Por qué:** la columna `Fase` llama `Basal` a E1 y a E2, aunque difieren en el aislante. Además, los 10 minutos extra de E3 caen cuando el sistema ya calentó.
   - **Resultado:** 1800 lecturas (525, 225 y 1050).
2. **Formar bloques** (día × horario × zona).
   - **Qué:** promediar cada zona en cada sesión.
   - **Por qué:** las lecturas cada 5 min no son independientes (DW = 0.24); con ellas, los valores p saldrían engañosamente pequeños.
   - **Resultado:** n = 216 bloques (63, 27 y 126).
3. **Describir y graficar.**
   - **Qué:** medias por etapa y horario, perfil cada 5 min dentro de la sesión y dispersión de T_op contra T_ext por etapa.
   - **Por qué:** ver los efectos y cómo opera el sistema (ciclos de 25 min), y encontrar datos raros antes de modelar.
   - **Resultado:** T_op de 12.27, 12.00 y 15.57 °C (promedio de bloques). Se detectan el día raro del piso A (10 de agosto) y la caída del piso B al arrancar la bomba.
4. **ANOVA de un factor (etapa) y prueba de Tukey.**
   - **Qué:** comparar las tres medias.
   - **Por qué:** es la primera respuesta, aunque todavía no corrige por el clima.
   - **Resultado:** F = 38.5 (p < 0.001). Tukey: no hay diferencia entre E1 y E2 (p = 0.91); E3 supera a E1 en 3.30 °C y a E2 en 3.57 °C (p < 0.001).
5. **ANOVA de dos factores (etapa × horario).**
   - **Qué:** agregar el horario y su interacción con la etapa.
   - **Por qué:** la hora pesa mucho, y hay que ver si cada etapa se comporta igual en los tres horarios.
   - **Resultado:** etapa F = 170.7 y horario F = 363.5 (p < 0.001); interacción F = 2.35 (p = 0.055).
6. **Regresión simple: T_op contra T_ext.**
   - **Por qué:** mostrar que el clima solo no basta.
   - **Resultado:** R² = 0.60, y los bloques de E3 quedan por encima de la recta.
7. **Regresión múltiple (modelo principal).**
   - **Qué:** `T_op = β0 + β1·Aislante + β2·Piso + β3·T_ext + β4·Tarde + β5·Noche`.
   - **Por qué:** cada coeficiente mide el efecto de un solo cambio, a igual clima y horario: β1 = E2 − E1 y β2 = E3 − E2.
   - **Resultado:** β1 = −0.07 °C (p = 0.81) y β2 = **+3.30 °C** (IC 95 %: 2.79 a 3.81). R² ajustado = 0.863.
8. **Probar interacciones** con suma de cuadrados extra.
   - **Qué:** Piso × T_ext, Piso × horario y Aislante × horario.
   - **Por qué:** el modelo supone efectos iguales con cualquier clima y a cualquier hora, y eso hay que comprobarlo.
   - **Resultado:**
     - Piso × T_ext: p = 0.44. Las rectas son paralelas.
     - Piso × horario: p = 0.036. El piso suma 3.1 °C en la mañana, 2.9 °C en la tarde y 3.9 °C en la noche.
     - Aislante × horario: p = 0.053 con las tres etapas (p = 0.11 solo con E1 y E2). Solo una tendencia (ver la sección 3).
9. **Ordenar qué influye más.**
   - **Qué:** β estandarizado y η² parcial.
   - **Por qué:** los coeficientes en °C tienen unidades distintas y no se pueden comparar entre sí.
   - **Resultado:**

     | Variable | β estandarizado | η² parcial |
     |---|---|---|
     | Piso radiante | 0.50 | 0.44 |
     | T_ext | 0.44 | 0.20 |
     | Horario | 0.42 (tarde) / 0.24 (noche) | 0.19 |
     | Aislante | −0.01 | 0.00 |

     **Lo que más influye es el piso radiante.**
10. **Verificar los supuestos.**
    - **Qué:** Shapiro-Wilk, Breusch-Pagan, VIF, distancia de Cook y Durbin-Watson.
    - **Por qué:** si un supuesto falla, los valores p y los intervalos pueden estar mal.
    - **Resultado:**
      - Normalidad: W = 0.983 (p = 0.012). Es una desviación leve, tolerable con n = 216.
      - Varianza constante: Breusch-Pagan da p < 0.001, así que la varianza no es constante.
      - VIF máximo de 7.2, que es el de la indicadora de la tarde, relacionada con T_ext (VIF 5.6) porque en la tarde hace más calor afuera. Aislante y Piso tienen VIF de 2.4: están relacionados (Piso = 1 implica Aislante = 1), pero poco.
      - Distancia de Cook máxima de 0.06.
      - Durbin-Watson = 1.37.

      Por eso se reporta también el intervalo de Newey-West, que es robusto a la heterocedasticidad y a la autocorrelación: 2.81 a 3.80 °C para el piso. La conclusión no cambia.
11. **Explicar el mecanismo** (solo E3).
    - **Qué:** ajustar `T_op ~ T_piso_A + T_ext` y `T_piso_A ~ T_tub_ing + T_ext`, y usar el piso B como control.
    - **Por qué:** mostrar cómo actúa el sistema: del agua al piso y del piso al ambiente.
    - **Resultado:** R² de 0.94 y 0.83. El piso A sube 9.15 °C y el B (afuera) solo 0.85 °C.
12. **Evaluar el confort y predecir.**
    - **Qué:** porcentaje de lecturas con T_op ≥ 18 °C (mínimo recomendado por la OMS) y predicción para una madrugada a 0 °C.
    - **Por qué:** que un efecto sea significativo no quiere decir que alcance para el confort.
    - **Resultado:**

      | Indicador | E1 | E2 | E3 |
      |---|---|---|---|
      | Lecturas con T_op ≥ 18 °C | 1.7 % | 1.8 % | 24.0 % |

      Con piso y aislante, a 0 °C en la mañana se espera una T_op de 12.2 °C (intervalo de predicción: 9.8 a 14.6 °C), todavía lejos de los 18 °C.
13. **Redactar.**
    - **Qué:** para cada objetivo, poner la tabla, luego el gráfico y luego la interpretación en °C, con su intervalo.
    - **Por qué:** no basta con "se rechaza H₀"; hay que decir cuánto cambia y con qué incertidumbre.

## 10. Referencias del cálculo de la radiación

- ISO (1998). *ISO 7726:1998. Ergonomics of the thermal environment — Instruments for measuring physical quantities.*
- Evren, F., Biswas, S. y Graves, R. (2025). Measuring mean radiant temperature for indoor comfort assessment using low-resolution optical sensors. *Nature Communications*, 16. https://doi.org/10.1038/s41467-024-55122-z (ecuación 7).
- Teitelbaum, E. et al. (2022). Addressing a systematic error correcting for free and mixed convection when measuring mean radiant temperature with globe thermometers. *Scientific Reports*, 12, 6473. https://doi.org/10.1038/s41598-022-10172-5
- Tenmars. *TM-288 Heat Stress WBGT Meter*: manual y especificaciones (globo negro de plástico de 40 mm).

## 11. Cómo reproducir los resultados

```python
import pandas as pd
import statsmodels.formula.api as smf

# Cargar las tres etapas
e1 = pd.read_excel("datos/excel/7_dias_oficial.xlsx").assign(Etapa="E1")
e2 = pd.read_excel("datos/excel/3_dias_oficial.xlsx").assign(Etapa="E2")
e3 = (pd.read_excel("datos/excel/14_dias_oficial.xlsx")
        .rename(columns={"FECHAS": "Fecha"}).assign(Etapa="E3"))

# Misma ventana horaria en las tres etapas
fuera = ["07:05:00", "07:10:00", "14:35:00", "14:40:00", "22:05:00", "22:10:00"]
e3 = e3[~e3["Hora"].astype(str).isin(fuera)]

# Bloques: promedio por etapa, día, horario y zona
d = pd.concat([e1, e2, e3], ignore_index=True)
d["Horario"] = d["Horario"].str.capitalize()
b = (d.groupby(["Etapa", "Fecha", "Horario", "ZONA"], as_index=False)
       .agg(Top=("T_op_int", "mean"), Text=("T_aire_ext", "mean")))

# Variables indicadoras
b["Aislante"] = b["Etapa"].isin(["E2", "E3"]).astype(int)
b["Piso"] = (b["Etapa"] == "E3").astype(int)

# Regresión
formula = "Top ~ Aislante + Piso + Text + C(Horario, Treatment('Mañana'))"
m = smf.ols(formula, b).fit()
print(m.summary())

# Intervalos robustos (Newey-West, 3 rezagos), con los bloques en orden cronológico
b["Horario"] = pd.Categorical(b["Horario"], ["Mañana", "Tarde", "Noche"])
b = b.sort_values(["Fecha", "Horario", "ZONA"])
mr = smf.ols(formula, b).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
print(mr.conf_int().loc[["Aislante", "Piso"]])
```

El análisis completo, con figuras y el documento en PDF, está en `python/` y `documento/`.
