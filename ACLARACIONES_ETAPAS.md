# Aclaraciones: etapas del ensayo de piso radiante

Análisis de datos – Metodología de la Investigación (UNA Puno) · 3 de diciembre de 2026

**Resumen.** El ensayo tiene **tres etapas**, no dos fases. Con las mismas condiciones de clima exterior y horario:

- El **aislante en el techo**, sin calefacción (etapa 2 frente a etapa 1), **no cambió** la temperatura operativa media: −0.07 °C, con p = 0.81.
- El **piso radiante** (etapa 3 frente a etapa 2, las dos con aislante) la **subió 3.30 °C**, con IC 95 % de 2.79 a 3.81 °C y p < 0.001.

---

## 1. Etapas

| Etapa | Archivo | Fechas | Aislante | Piso radiante | Lecturas usadas | Bloques |
|---|---|---|---|---|---|---|
| E1 | `7_dias_oficial.xlsx` | 10–16 ago 2026 | No | No | 525 | 63 |
| E2 | `3_dias_oficial.xlsx` | 24–26 ago 2026 | Sí (techo) | No (caldera apagada, ~12 °C) | 225 | 27 |
| E3 | `14_dias_oficial.xlsx` | 11–24 set 2026 | Sí (techo) | Sí | 1050 de 1134 | 126 |

- **Bloque:** promedio de cada zona (P1, P2 y P3) en cada horario de cada día. Las lecturas cada 5 min no son independientes: con ellas, el estadístico de Durbin-Watson da 0.24.
- **Ventana horaria:** en E3 se quitaron las lecturas de 07:05, 07:10, 14:35, 14:40, 22:05 y 22:10. Así las tres etapas cubren la misma ventana: 05:00–07:00, 12:30–14:30 y 20:00–22:00.
- **Sensores de piso:**
  - **T_piso_A** mide la superficie del piso radiante, dentro de la habitación.
  - **T_piso_B** mide el piso de afuera, sin calefacción; sirve como referencia.
  - **T_piso_AB** solo existe en E3, con valores intermedios entre A y B. Falta confirmar dónde está.
- **Columna "Fase" de los Excel:** E1 y E2 aparecen las dos como `Basal`, aunque difieren en el aislante. Para el análisis hay que usar la etapa, no esa columna.

## 2. Qué mide cada comparación

| Comparación | Qué cambia | Qué mide |
|---|---|---|
| E2 − E1 | Se agrega el aislante en el techo | Efecto del aislante, sin calefacción |
| **E3 − E2** | **Se agrega el piso radiante** | **Efecto del piso radiante, con el aislante en los dos casos** |
| E3 − E1 | Las dos cosas | Efecto combinado |

La comparación correcta para evaluar el sistema es **E3 − E2**, porque en las dos etapas está el aislante y solo cambia el piso radiante.

No hay una etapa con piso radiante y sin aislante. Por eso no se puede saber si el piso rinde distinto con aislante o sin él (no se puede probar la interacción aislante × piso).

## 3. Cómo se comporta cada etapa

### Promedios por etapa

| Variable | E1: sin aislante, sin piso | E2: con aislante, sin piso | E3: con aislante, con piso |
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

### E1 – Sin aislante y sin piso radiante

- La temperatura interior sigue a la exterior. El interior está en promedio 6.1 °C más caliente que el exterior, por la inercia del edificio y la ganancia solar del día.
- La mañana es lo más frío: 9.3 °C de temperatura operativa con 1.1 °C afuera.
- De la noche a la mañana siguiente, la temperatura operativa baja 2.8 °C (promedio de 6 noches).

### E2 – Con aislante en el techo y sin piso radiante

- En promedio, a igual clima y horario, se comporta **igual que E1**: la diferencia es de −0.07 °C, con IC 95 % de −0.61 a 0.48.
- **Por horario aparece la tendencia que se espera de un aislante en el techo**, aunque ninguna diferencia es significativa (interacción aislante × horario: p = 0.11):

  | Horario | T_op (°C) | T_radc (°C) | Lectura física |
  |---|---|---|---|
  | Mañana | +0.40 (p = 0.13) | +0.46 (p = 0.06) | El techo pierde menos calor hacia el cielo durante la noche |
  | Noche | −0.09 | +0.13 | Casi sin cambio |
  | Tarde | −0.60 | −0.73 | Entra menos calor del sol a través del techo |

  El efecto aparece más en la temperatura radiante que en la del aire, porque el aislante cambia sobre todo la temperatura de la superficie del techo, que el globo termómetro "ve".
- En promedio no hay ganancia porque el aislante reduce las pérdidas, pero sin calefacción no hay calor extra que conservar. Se espera que su beneficio aparezca con el sistema encendido.
- La humedad relativa interior baja unos 3 puntos, pero no es significativa (p = 0.054).

### E3 – Con aislante y con piso radiante

**El sistema funciona de forma intermitente: se enciende al inicio de cada horario de medición.**

- **Arranque:** la caldera parte de unos 15–22 °C y en unos 20 min sube a 40–65 °C.
- **Ciclos de unos 25 min:** cuando la caldera se calienta, el agua pasa al piso. En ese momento, la temperatura de la caldera baja y la del agua de ingreso (`T_tub_ing`) sube de golpe a 25–45 °C. En la mañana estas descargas ocurren a las 05:25, 05:50, 06:15 y 06:40. En la tarde y la noche se repite el mismo patrón.
- **Respuesta del piso:** el piso A sube por escalones después de cada descarga, unos 5.5 °C en cada ventana.
- **Respuesta del ambiente:** dentro de cada ventana, la temperatura operativa sube +2.4 °C en la mañana, +1.7 °C en la noche y +0.7 °C en la tarde.
- **Calor residual:** al empezar la noche (20:00), la temperatura operativa ya está en 14.4 °C, frente a unos 11.8 °C en E1. Al empezar la mañana (05:00), está en 11.1 °C, frente a unos 9.3 °C. Parte del calor de una sesión queda para la siguiente.
- **Sin datos de caldera y tuberías:** faltan en los últimos 25 min de cada ventana (06:45–07:10, 14:15–14:40 y 21:45–22:10), es decir, 252 lecturas. Probablemente el sistema ya estaba apagado.

| Hora (mañana, E3) | T_cald_int (°C) | T_tub_ing (°C) | T_piso_A (°C) | T_op_int (°C) |
|---|---|---|---|---|
| 05:00 | 15.0 | 12.9 | 10.0 | 11.1 |
| 05:20 | 39.3 | 13.8 | 9.1 | 11.5 |
| 05:25 (1.ª descarga) | 28.0 | 26.8 | 10.7 | 11.7 |
| 05:50 (2.ª descarga) | 34.7 | 34.7 | 13.0 | 12.3 |
| 06:15 (3.ª descarga) | 36.2 | 36.5 | 15.3 | 12.9 |
| 06:40 (4.ª descarga) | 40.6 | 40.2 | 16.9 | 13.5 |
| 07:00 | — | — | 15.6 | 13.5 |

Promedio de los 14 días. Los guiones corresponden a lecturas sin dato.

**Consecuencia para las zonas.** P1, P2 y P3 se miden en orden durante esas 2 h. Por eso, en E3 la temperatura operativa sube de P1 a P3 (14.7, 15.6 y 16.4 °C), y en E1 y E2 no cambia (12.1–12.5 °C). La "diferencia entre zonas" es en realidad el tiempo que el sistema lleva encendido. No hay que interpretarla como diferencia entre posiciones.

## 4. Efecto de cada cambio (regresión sobre bloques)

Modelo con dos variables indicadoras: Aislante = 1 en E2 y E3; Piso = 1 en E3.

```
T_op = 9.00 − 0.07·Aislante + 3.30·Piso + 0.289·T_ext + 2.87·Tarde + 1.63·Noche
```

n = 216 bloques · R² ajustado = 0.863 · F = 271.2 (p < 0.001) · Durbin-Watson = 1.37

| Comparación | Efecto en T_op (°C) | IC 95 % | IC Newey-West | p | Conclusión |
|---|---|---|---|---|---|
| Aislante (E2 − E1) | −0.07 | −0.61 a 0.48 | −0.55 a 0.42 | 0.81 | No significativo |
| **Piso radiante (E3 − E2)** | **+3.30** | **2.79 a 3.81** | **2.81 a 3.80** | **< 0.001** | **Significativo** |
| Combinado (E3 − E1) | +3.23 | — | — | < 0.001 | Significativo |

El mismo modelo, aplicado a otras variables:

| Variable | Aislante (E2 − E1) | Piso radiante (E3 − E2) |
|---|---|---|
| T_aire_int (°C) | −0.13 (p = 0.58) | +2.76 (p < 0.001) |
| T_piso_A (°C) | −0.32 (p = 0.63) | +9.15 (p < 0.001) |
| T_piso_B (°C), piso de afuera | −0.11 (p = 0.80) | +0.85 (p = 0.037) |
| H_rel_int (%) | −3.04 (p = 0.054) | −3.07 (p = 0.036) |

**ANOVA tipo II del modelo:**

| Factor | F | p | η² parcial |
|---|---|---|---|
| Etapa | 190.5 | < 0.001 | 0.64 |
| T_aire_ext | 53.7 | < 0.001 | 0.20 |
| Horario | 24.7 | < 0.001 | 0.19 |

El piso A (dentro de la habitación) sube 9.15 °C, y el piso B (afuera) apenas 0.85 °C. El calor se queda en la habitación, y el piso B funciona como control: confirma que la subida del piso A se debe al sistema y no al clima.

La variable que más influye es la etapa, y dentro de ella el piso radiante. La pendiente de T_ext es la misma en las tres etapas (F = 1.02, p = 0.36): el clima afecta igual al interior con aislante o sin él.

## 5. Qué cambia en el análisis

1. **Usar tres etapas, no "basal contra activo".** Unir E1 y E2 como basal da casi el mismo número (+3.25 °C), porque E1 y E2 no difieren. Pero el efecto del sistema se debe medir contra E2, y la igualdad entre E1 y E2 se debe probar y reportar, no suponer.
2. **Reportar el aislante como resultado.** Sin calefacción, el aislante del techo no cambia la temperatura interior media. Solo muestra una tendencia, no significativa: un poco más de calor en la mañana y un poco menos en la tarde.
3. **Describir la operación del sistema:** se enciende al inicio de cada horario, con ciclos de unos 25 min. Esto explica por qué la mañana sigue siendo fría: el sistema arranca en frío a las 05:00.
4. **Las zonas son tiempo.** La sección de zonas pasa a limitaciones.

## 6. Limitaciones

- **E2 tiene solo 3 días (27 bloques).** El IC del aislante (±0.55 °C) no permite descartar efectos más pequeños que unos 0.5 °C.
- **Las etapas fueron sucesivas (agosto y luego setiembre), no intercaladas.** La regresión controla la temperatura exterior, pero no la radiación solar ni el viento.
- **No hay una etapa con piso radiante y sin aislante.** No se sabe cuánto del efecto del piso depende del aislante.
- **Falta confirmar la ubicación del sensor AB.**
- **El aislante solo está en el techo.** Los muros, las ventanas y el piso siguen sin aislar, y por ahí se sigue perdiendo calor.
- **El 10 de agosto (E1), el piso A promedió 12.3 °C**, frente a unos 7 °C los demás días. Hay que revisar ese sensor.

## 7. Reproducir

```python
import pandas as pd, statsmodels.formula.api as smf

e1 = pd.read_excel("datos/excel/7_dias_oficial.xlsx").assign(Etapa="E1")
e2 = pd.read_excel("datos/excel/3_dias_oficial.xlsx").assign(Etapa="E2")
e3 = (pd.read_excel("datos/excel/14_dias_oficial.xlsx")
        .rename(columns={"FECHAS": "Fecha"}).assign(Etapa="E3"))
fuera = ["07:05:00", "07:10:00", "14:35:00", "14:40:00", "22:05:00", "22:10:00"]
e3 = e3[~e3["Hora"].astype(str).isin(fuera)]

d = pd.concat([e1, e2, e3], ignore_index=True)
d["Horario"] = d["Horario"].str.capitalize()
b = (d.groupby(["Etapa", "Fecha", "Horario", "ZONA"], as_index=False)
       .agg(Top=("T_op_int", "mean"), Text=("T_aire_ext", "mean")))
b["Aislante"] = b["Etapa"].isin(["E2", "E3"]).astype(int)
b["Piso"] = (b["Etapa"] == "E3").astype(int)

m = smf.ols("Top ~ Aislante + Piso + Text + C(Horario, Treatment('Mañana'))", b).fit()
print(m.summary())
```
