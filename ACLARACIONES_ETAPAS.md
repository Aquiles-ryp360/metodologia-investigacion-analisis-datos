# Aclaraciones: las tres etapas del ensayo de piso radiante

Análisis de datos · Metodología de la Investigación · UNA Puno · 3 de diciembre de 2026

## Resumen

El ensayo no tiene dos fases (basal y activa), sino **tres etapas**: en cada una se agregó algo a la vivienda. Después de descontar la temperatura exterior y el horario, se encontró lo siguiente:

- **Aislante solo** (E2 frente a E1): no se detectó ningún cambio en la temperatura operativa interior. La diferencia es −0.07 °C, con IC 95 % de −0.61 a 0.48 °C y p = 0.81.
- **Piso radiante** (E3 frente a E2, las dos con aislante): la temperatura operativa interior **sube 3.30 °C**, con IC 95 % de 2.79 a 3.81 °C y p < 0.001.

---

## 1. Las etapas

| Etapa | Archivo | Fechas (2026) | Aislante | Piso radiante | Lecturas usadas | Bloques |
|---|---|---|---|---|---|---|
| E1 | `7_dias_oficial.xlsx` | 10 al 16 de agosto | No | No | 525 | 63 |
| E2 | `3_dias_oficial.xlsx` | 24 al 26 de agosto | Sí | No (caldero apagado, ~12 °C) | 225 | 27 |
| E3 | `14_dias_oficial.xlsx` | 11 al 24 de setiembre | Sí | Sí | 1050 de 1134 | 126 |

Para leer la tabla hay que tener en cuenta tres cosas:

- **Bloque:** es el promedio de una zona (P1, P2 o P3) en un horario de un día. Se trabaja con bloques porque las lecturas cada 5 min no son independientes entre sí: con ellas, el estadístico de Durbin-Watson da 0.24, cuando lo esperable sin dependencia es un valor cercano a 2.
- **Misma ventana horaria:** E3 tiene dos lecturas más por sesión. Se quitaron las de 07:05, 07:10, 14:35, 14:40, 22:05 y 22:10. Así las tres etapas cubren 05:00–07:00, 12:30–14:30 y 20:00–22:00.
- **La columna `Fase` no distingue E1 de E2:** las dos aparecen como `Basal`, aunque E2 ya tiene el aislante. Para el análisis se usa la etapa, no esa columna.

## 2. Qué mide cada comparación

| Comparación | Qué cambia | Qué mide |
|---|---|---|
| E2 − E1 | Se agrega el aislante | El efecto del aislante, sin calefacción |
| **E3 − E2** | **Se agrega el piso radiante** | **El efecto del piso radiante, con aislante en las dos etapas** |
| E3 − E1 | Se agregan los dos | El efecto combinado |

El efecto del sistema se mide con **E3 − E2**, porque es la única comparación en la que solo cambia el piso radiante.

No hubo una etapa con piso radiante y sin aislante. Por eso no se puede saber si el piso rinde distinto con aislante o sin él. Dicho en términos estadísticos, no se puede probar la interacción aislante × piso.

## 3. Comportamiento de cada etapa

### Promedios por etapa

Los promedios de esta tabla y de la siguiente se calculan sobre las lecturas.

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

- La temperatura interior sigue a la exterior. En promedio, el interior está 6.1 °C por encima del exterior, por la inercia térmica de la vivienda y lo que gana con el sol durante el día.
- La mañana es el momento más frío: 9.3 °C de temperatura operativa, con 1.1 °C afuera.
- Entre la noche y la mañana siguiente, la temperatura operativa baja en promedio 2.8 °C (6 noches).

### E2: con aislante y sin piso radiante

- A igual clima y horario, **no se distingue de E1**: la diferencia es de −0.07 °C, con IC 95 % de −0.61 a 0.48 °C.
- **Explicación física probable:** el aislante reduce las pérdidas de calor, pero sin una fuente de calor adentro hay poco calor que conservar. Su beneficio debería notarse cuando el sistema está encendido. Con estos datos no se puede comprobar, porque no hay una etapa con piso y sin aislante.
- La humedad relativa interior es unos 3 puntos menor que en E1, pero la diferencia no llega a ser significativa (p = 0.054).

### E3: con aislante y con piso radiante

**El sistema funciona solo durante cada sesión de medición: se enciende al empezar y trabaja en ciclos.** Los tiempos son los de la sesión de la mañana; en la tarde y en la noche el patrón es el mismo.

1. **Arranque.** El caldero parte de unos 15–22 °C. A los 20 minutos llega a unos 40 °C, y en los ciclos siguientes alcanza 50–60 °C.
2. **Ciclos de 25 minutos.** Cuando el caldero se calienta, el agua caliente pasa al piso: la temperatura del caldero baja y la del agua de ingreso (`T_tub_ing`) sube de golpe. En la mañana esto ocurre a las 05:25, 05:50, 06:15 y 06:40. En la tarde ocurre a las 12:55, 13:20, 13:45 y 14:10, y en la noche a las 20:25, 20:50, 21:15 y 21:40.
3. **Respuesta del piso.** El piso A sube por escalones después de cada descarga. Entre el inicio y el final de la sesión gana unos 5.5 °C; en la mañana pasa de 10.0 a 15.6 °C.
4. **Respuesta del ambiente.** Dentro de la sesión, la temperatura operativa sube 2.4 °C en la mañana, 1.7 °C en la noche y 0.7 °C en la tarde.
5. **Calor residual.** Al empezar la sesión, la vivienda ya está más templada que en E2, aunque el caldero todavía está frío. A las 05:00 la temperatura operativa es de 11.1 °C, frente a 9.9 °C en E2. A las 20:00 es de 14.4 °C, frente a 11.4 °C. Parte del calor de una sesión queda guardado para la siguiente.
6. **Faltan datos del caldero y las tuberías** en los últimos 25 minutos de cada sesión (06:45–07:10, 14:15–14:40 y 21:45–22:10): son 252 lecturas en el archivo original. Lo más probable es que el sistema ya estuviera apagado, pero hay que confirmarlo.

| Hora (mañana, E3) | T_cald_int (°C) | T_tub_ing (°C) | T_piso_A (°C) | T_op_int (°C) |
|---|---|---|---|---|
| 05:00 (inicio) | 15.0 | 12.9 | 10.0 | 11.1 |
| 05:20 | 39.3 | 13.8 | 9.1 | 11.5 |
| 05:25 (1.ª descarga) | 28.0 | 26.8 | 10.7 | 11.7 |
| 05:50 (2.ª descarga) | 34.7 | 34.7 | 13.0 | 12.3 |
| 06:15 (3.ª descarga) | 36.2 | 36.5 | 15.3 | 12.9 |
| 06:40 (4.ª descarga) | 40.6 | 40.2 | 16.9 | 13.5 |
| 07:00 (fin) | — | — | 15.6 | 13.5 |

Valores promedio de los 14 días. Los guiones indican lecturas sin dato.

**Qué significa esto para las zonas.** P1, P2 y P3 se miden una tras otra durante la sesión, con un solo equipo.

- **En E3**, la temperatura operativa sube de P1 a P3: 14.7, 15.6 y 16.4 °C.
- **En E1 y E2** casi no cambia: queda entre 11.8 y 12.5 °C.

La "diferencia entre zonas" de E3 refleja el tiempo que el sistema lleva encendido, no la ubicación. No debe interpretarse como una diferencia entre lugares de la vivienda.

## 4. Efecto de cada cambio (regresión con los bloques)

Se usan dos variables indicadoras: Aislante = 1 en E2 y E3, y Piso = 1 en E3. Además se controla por la temperatura exterior y por el horario (la mañana es la referencia).

```
T_op = 9.00 − 0.07·Aislante + 3.30·Piso + 0.289·T_ext + 2.87·Tarde + 1.63·Noche
```

n = 216 bloques · R² ajustado = 0.863 · F = 271.2 (p < 0.001) · Durbin-Watson = 1.37

| Comparación | Efecto en T_op (°C) | IC 95 % | IC 95 % robusto (Newey-West, 4 rezagos) | p | Conclusión |
|---|---|---|---|---|---|
| Aislante (E2 − E1) | −0.07 | −0.61 a 0.48 | −0.50 a 0.37 | 0.81 | No significativo |
| **Piso radiante (E3 − E2)** | **+3.30** | **2.79 a 3.81** | **2.81 a 3.79** | **< 0.001** | **Significativo** |
| Combinado (E3 − E1) | +3.23 | — | — | < 0.001 | Significativo |

El intervalo robusto tiene en cuenta que entre bloques seguidos aún queda algo de dependencia (Durbin-Watson = 1.37). Las conclusiones no cambian.

Con el mismo modelo aplicado a otras variables:

| Variable | Aislante (E2 − E1) | Piso radiante (E3 − E2) |
|---|---|---|
| T_aire_int (°C) | −0.13 (p = 0.58) | +2.76 (p < 0.001) |
| T_piso_A (°C) | −0.32 (p = 0.63) | +9.15 (p < 0.001) |
| T_piso_B (°C) | −0.11 (p = 0.80) | +0.85 (p = 0.037) |
| H_rel_int (%) | −3.04 (p = 0.054) | −3.07 (p = 0.036) |

**ANOVA tipo II del modelo** (con la etapa como un factor de 3 niveles):

| Factor | F | p | η² parcial |
|---|---|---|---|
| Etapa | 190.5 | < 0.001 | 0.64 |
| T_aire_ext | 53.7 | < 0.001 | 0.20 |
| Horario | 24.7 | < 0.001 | 0.19 |

La etapa es lo que más influye en la temperatura interior, y dentro de la etapa casi todo el efecto viene del piso radiante. La pendiente de T_ext es igual en las tres etapas (F = 1.02, p = 0.36): el clima exterior afecta al interior igual, haya aislante o no.

## 5. Qué cambia en el análisis

1. **Analizar tres etapas, no "basal contra activo".** Si se juntan E1 y E2 como basal, el resultado casi no cambia (+3.25 °C), porque no se detectó diferencia entre ellas. Aun así, el efecto del sistema debe medirse contra E2, y la igualdad entre E1 y E2 debe probarse y reportarse, no suponerse.
2. **Reportar el aislante como un resultado más.** Sin calefacción, no se detectó que el aislante cambie la temperatura interior.
3. **Describir cómo opera el sistema.** Se enciende al inicio de cada sesión y trabaja en ciclos de unos 25 minutos. Esto explica por qué la mañana sigue fría: a las 05:00 el sistema arranca con el caldero frío.
4. **Tratar las zonas como tiempo de calentamiento.** La comparación entre zonas pasa a la sección de limitaciones.

## 6. Limitaciones

- **E2 tiene solo 3 días (27 bloques).** El intervalo del aislante (±0.55 °C) no permite descartar efectos menores a medio grado.
- **Las etapas fueron sucesivas, no intercaladas** (agosto y luego setiembre). La regresión descuenta la temperatura exterior, pero no la radiación solar ni el viento.
- **No hubo una etapa con piso radiante y sin aislante.** No se sabe cuánto del efecto del piso depende del aislante.
- **Falta documentar dónde se colocó el aislante** (bajo el piso, en los muros o en el techo) y **dónde están los sensores del piso A, AB y B**. El piso B casi no responde al sistema.
- **Hay un dato raro del 10 de agosto (E1):** ese día el piso A promedió 12.3 °C, frente a unos 5–8 °C en los demás días. Conviene revisar ese sensor.

## 7. Cómo reproducir los resultados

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
m = smf.ols("Top ~ Aislante + Piso + Text + C(Horario, Treatment('Mañana'))", b).fit()
print(m.summary())

# Intervalos robustos (Newey-West, 4 rezagos), con los bloques en orden de tiempo
b = b.sort_values(["Fecha", "Horario", "ZONA"])
mr = smf.ols("Top ~ Aislante + Piso + Text + C(Horario, Treatment('Mañana'))", b).fit(
    cov_type="HAC", cov_kwds={"maxlags": 4})
print(mr.conf_int().loc[["Aislante", "Piso"]])
```
