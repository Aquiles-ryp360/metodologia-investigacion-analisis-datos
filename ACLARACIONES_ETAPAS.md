# Aclaraciones: las tres etapas del ensayo de piso radiante

Análisis de datos · Metodología de la Investigación · UNA Puno · 3 de diciembre de 2026

## Resumen

El ensayo no tiene dos fases (basal y activa), sino **tres etapas**: en cada una se agregó algo a la vivienda. Después de descontar la temperatura exterior y el horario, se encontró lo siguiente:

- **Aislante en el techo, solo** (E2 frente a E1): no se detectó ningún cambio en la temperatura operativa interior. La diferencia es −0.07 °C, con IC 95 % de −0.61 a 0.48 °C y p = 0.81.
- **Piso radiante** (E3 frente a E2, las dos con aislante): la temperatura operativa interior **sube 3.30 °C**, con IC 95 % de 2.79 a 3.81 °C y p < 0.001.

---

## 1. Las etapas

| Etapa | Archivo | Fechas (2026) | Aislante | Piso radiante | Lecturas usadas | Bloques |
|---|---|---|---|---|---|---|
| E1 | `7_dias_oficial.xlsx` | 10 al 16 de agosto | No | No | 525 | 63 |
| E2 | `3_dias_oficial.xlsx` | 24 al 26 de agosto | Sí, en el techo | No (caldero apagado, ~12 °C) | 225 | 27 |
| E3 | `14_dias_oficial.xlsx` | 11 al 24 de setiembre | Sí, en el techo | Sí | 1050 de 1134 | 126 |

Para leer la tabla hay que tener en cuenta cinco cosas:

- **Bloque:** es el promedio de una zona (P1, P2 o P3) en un horario de un día. Se trabaja con bloques porque las lecturas cada 5 min no son independientes entre sí: con ellas, el estadístico de Durbin-Watson da 0.24, cuando lo esperable sin dependencia es un valor cercano a 2.
- **Misma ventana horaria:** E3 tiene dos lecturas más por sesión. Se quitaron las de 07:05, 07:10, 14:35, 14:40, 22:05 y 22:10. Así las tres etapas cubren 05:00–07:00, 12:30–14:30 y 20:00–22:00.
- **Dónde está el aislante:** solo en el **techo**. Los muros, las ventanas y el piso no se aislaron.
- **Dónde están los sensores de piso:**
  - **T_piso_A** mide la superficie del piso radiante, dentro de la habitación.
  - **T_piso_B** mide el piso de afuera, sin calefacción, y sirve como referencia.
  - **T_piso_AB** solo existe en E3. Según los datos, está dentro de la habitación pero más lejos de la tubería (ver sección 3); falta confirmarlo en campo.
- **La columna `Fase` no distingue E1 de E2:** las dos aparecen como `Basal`, aunque E2 ya tiene el aislante. Para el análisis se usa la etapa, no esa columna.

## 2. Qué mide cada comparación

| Comparación | Qué cambia | Qué mide |
|---|---|---|
| E2 − E1 | Se agrega el aislante en el techo | El efecto del aislante, sin calefacción |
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

### E2: con aislante en el techo y sin piso radiante

- A igual clima y horario, **no se distingue de E1**: la diferencia es de −0.07 °C, con IC 95 % de −0.61 a 0.48 °C.
- **Por horario aparece la tendencia que se espera de un aislante en el techo**, aunque ninguna diferencia es significativa (interacción aislante × horario: p = 0.11):

  | Horario | T_op (°C) | T_radc (°C) | Lectura física |
  |---|---|---|---|
  | Mañana | +0.40 (p = 0.13) | +0.46 (p = 0.06) | El techo pierde menos calor hacia el cielo durante la noche |
  | Noche | −0.09 | +0.13 | Casi sin cambio |
  | Tarde | −0.60 | −0.73 | Entra menos calor del sol a través del techo |

  El efecto se nota más en la temperatura radiante que en la del aire. Esto encaja con un aislante de techo, porque lo que cambia sobre todo es la temperatura de la superficie del techo, que el globo termómetro "ve".
- **Explicación física probable:** el aislante reduce las pérdidas de calor, pero sin una fuente de calor adentro hay poco calor que conservar. Su beneficio debería notarse cuando el sistema está encendido. Con estos datos no se puede comprobar, porque no hay una etapa con piso y sin aislante.
- La humedad relativa interior es unos 3 puntos menor que en E1, pero la diferencia no llega a ser significativa (p = 0.054).

### E3: con aislante en el techo y con piso radiante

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

### Sensores de piso en E3: qué mide cada uno

| Indicador (E3) | Piso A | Piso AB | Piso B |
|---|---|---|---|
| Media (°C) | 16.3 | 14.4 | 7.0 |
| Al inicio de la sesión de la mañana, antes de calentar (°C) | 10.0 | 9.7 | 5.6 |
| Cambio desde el inicio hasta que se apaga el caldero (°C) | +7.2 a +8.0 | +4.8 a +4.9 | −1.3 a −3.1 |
| Correlación de los cambios cada 5 min con T_tub_ing | 0.67 | 0.31 | −0.21 |
| Correlación con el piso A (Spearman) | 1 | 0.94 | 0.64 |
| Correlación con T_aire_ext (Spearman) | 0.51 | 0.60 | 0.83 |

- **Piso A**, sobre el piso radiante dentro de la habitación: responde enseguida a cada descarga, por escalones.
- **Piso AB**, con ubicación deducida de los datos: está **dentro de la habitación, sobre el piso calefaccionado, pero más lejos de la tubería**. Puede estar entre dos tubos, en el borde de la zona calefaccionada o hacia el final del circuito. Hay tres razones:
  - antes de calentar marca casi lo mismo que A, así que guarda el mismo calor;
  - responde a las descargas, pero con menos intensidad que A y algo de retraso;
  - se mueve casi igual que A (ρ = 0.94).
  
  Queda al 80 % del camino entre B y A. **Hay que confirmarlo en campo.**
- **Piso B**, en el piso de afuera: sigue al clima exterior (ρ = 0.83) y no recibe calor del sistema. Por eso sirve como control.
- **Observación para revisar:** el piso B baja unos 2 °C justo cuando arranca la circulación (05:25). Hay tres posibles causas: el agua que quedó fría en la tubería pasa cerca del sensor; se abre una puerta para operar el caldero; o la bomba produce interferencia eléctrica en el sensor.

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

El piso A (dentro de la habitación) sube 9.15 °C, y el piso B (afuera) apenas 0.85 °C. El calor se queda en la habitación, y el piso B confirma que la subida del piso A se debe al sistema y no al clima.

La etapa es lo que más influye en la temperatura interior, y dentro de la etapa casi todo el efecto viene del piso radiante. La pendiente de T_ext es igual en las tres etapas (F = 1.02, p = 0.36): el clima exterior afecta al interior igual, haya aislante o no.

## 5. Qué cambia en el análisis

1. **Analizar tres etapas, no "basal contra activo".** Si se juntan E1 y E2 como basal, el resultado casi no cambia (+3.25 °C), porque no se detectó diferencia entre ellas. Aun así, el efecto del sistema debe medirse contra E2, y la igualdad entre E1 y E2 debe probarse y reportarse, no suponerse.
2. **Reportar el aislante como un resultado más.** Sin calefacción, no se detectó que el aislante del techo cambie la temperatura interior media. Solo hay una tendencia, no significativa: algo más de calor en la mañana y algo menos en la tarde.
3. **Describir cómo opera el sistema.** Se enciende al inicio de cada sesión y trabaja en ciclos de unos 25 minutos. Esto explica por qué la mañana sigue fría: a las 05:00 el sistema arranca con el caldero frío.
4. **Tratar las zonas como tiempo de calentamiento.** La comparación entre zonas pasa a la sección de limitaciones.

## 6. Limitaciones

- **E2 tiene solo 3 días (27 bloques).** El intervalo del aislante (±0.55 °C) no permite descartar efectos menores a medio grado.
- **Las etapas fueron sucesivas, no intercaladas** (agosto y luego setiembre). La regresión descuenta la temperatura exterior, pero no la radiación solar ni el viento.
- **No hubo una etapa con piso radiante y sin aislante.** No se sabe cuánto del efecto del piso depende del aislante.
- **El aislante solo está en el techo.** Los muros, las ventanas y el piso no se aislaron, y por ahí se sigue perdiendo calor.
- **La ubicación del sensor AB se dedujo de los datos**; falta confirmarla en campo.
- **El piso B baja unos 2 °C cuando arranca la bomba.** Hay que descartar interferencia eléctrica o una puerta abierta.
- **Hay un dato raro del 10 de agosto (E1):** ese día el piso A promedió 12.3 °C, frente a unos 5–8 °C en los demás días. Conviene revisar ese sensor.

## 7. Plan de análisis (paso a paso)

Cada paso corrige un problema del paso anterior. Se empieza comparando medias y se llega a un modelo que separa el efecto del piso, el del aislante, el del clima y el de la hora.

1. **Preparar los datos**
   - **Qué:** unir los 3 Excel con una columna `Etapa` (E1, E2, E3); recortar E3 a la misma ventana horaria; verificar que T_op = (T_aire + T_radc)/2.
   - **Por qué:** la columna `Fase` llama `Basal` tanto a E1 como a E2, aunque difieren en el aislante. Además, los 10 min extra de E3 caen cuando el sistema ya calentó.
   - **Resultado:** 1800 lecturas (525, 225 y 1050).
2. **Formar bloques (día × horario × zona)**
   - **Qué:** promediar cada zona en cada horario de cada día.
   - **Por qué:** las lecturas cada 5 min no son independientes (DW = 0.24). Así los valores p salen falsamente pequeños.
   - **Resultado:** n = 216 bloques (63, 27 y 126).
3. **Describir y graficar**
   - **Qué:** medias por etapa y horario; perfil cada 5 min dentro de la sesión; dispersión de T_op contra T_ext por etapa.
   - **Por qué:** ver los efectos y la dinámica del sistema (ciclos de unos 25 min), y encontrar datos raros antes de modelar.
   - **Resultado:** T_op de 12.27, 12.00 y 15.57 °C. Se detectan el día raro del piso A (10 de agosto) y la caída del piso B al arrancar la bomba.
4. **ANOVA de un factor (etapa) y prueba de Tukey**
   - **Qué:** comparar las tres medias.
   - **Por qué:** es la primera respuesta. Todavía no corrige por el clima.
   - **Resultado:** F = 38.5 (p < 0.001). Tukey: E1 = E2 (p = 0.91); E3 es mayor que E1 (+3.30) y que E2 (+3.57), con p < 0.001.
5. **ANOVA de dos factores (etapa × horario)**
   - **Qué:** agregar el horario y su interacción con la etapa.
   - **Por qué:** la hora pesa mucho, y hay que ver si cada etapa se comporta igual en los tres horarios.
   - **Resultado:** etapa F = 170.7 y horario F = 363.5 (p < 0.001); interacción F = 2.35 (p = 0.055).
6. **Regresión simple: T_op contra T_ext**
   - **Por qué:** mostrar que el clima solo no basta.
   - **Resultado:** R² = 0.60. Los bloques de E3 quedan por encima de la recta.
7. **Regresión múltiple (modelo principal)**
   - **Qué:** `T_op = β0 + β1·Aislante + β2·Piso + β3·T_ext + β4·Tarde + β5·Noche`, donde Aislante = 1 en E2 y E3, y Piso = 1 en E3.
   - **Por qué:** cada coeficiente es el efecto de un solo cambio, a igual clima y horario. β1 = E2 − E1 y β2 = E3 − E2.
   - **Resultado:** β1 = −0.07 °C (p = 0.81); β2 = **+3.30 °C** (IC 95 %: 2.79 a 3.81). R² ajustado = 0.863.
8. **Probar interacciones (suma de cuadrados extra)**
   - **Qué:** Piso × T_ext, Piso × horario y Aislante × horario.
   - **Por qué:** el modelo supone efectos iguales con cualquier clima y a cualquier hora. Eso hay que comprobarlo.
   - **Resultado:**
     - Piso × T_ext: p = 0.44, así que las rectas son paralelas.
     - Piso × horario: p = 0.036. El piso suma +3.1 °C en la mañana, +2.9 °C en la tarde y +3.9 °C en la noche.
     - Aislante × horario: p = 0.053. Hay una tendencia: algo más de calor en la mañana y algo menos en la tarde.
9. **Ordenar qué influye más**
   - **Qué:** β estandarizado, η² parcial (ANOVA tipo II) y cuánto baja R² al quitar cada variable.
   - **Por qué:** los coeficientes B tienen unidades distintas y no se comparan entre sí.
   - **Resultado:**

     | Variable | β estandarizado | η² parcial |
     |---|---|---|
     | Piso radiante | 0.50 | 0.44 |
     | T_ext | 0.44 | 0.20 |
     | Horario | 0.42 (tarde) / 0.24 (noche) | 0.19 |
     | Aislante | −0.01 | 0.00 |

     **Lo que más influye es el piso radiante.**
10. **Verificar los supuestos**
    - **Qué:** Shapiro-Wilk, Breusch-Pagan, VIF, distancia de Cook y Durbin-Watson.
    - **Por qué:** si un supuesto falla, los valores p y los IC pueden estar mal.
    - **Resultado:**
      - Normalidad: W = 0.983 (p = 0.012), una desviación leve que con n = 216 se tolera.
      - Varianza no constante: Breusch-Pagan p < 0.001.
      - VIF máximo de 7.2 y distancia de Cook máxima de 0.06.
      - Durbin-Watson = 1.37.
      
      Por eso se reporta el IC de Newey-West (4 rezagos), robusto a la heterocedasticidad y a la autocorrelación: piso de 2.81 a 3.79 °C. La conclusión no cambia.
11. **Explicar el mecanismo (solo E3)**
    - **Qué:** ajustar `T_op ~ T_piso_A + T_ext` y `T_piso_A ~ T_tub_ing + T_ext`, y comparar con el piso B como control.
    - **Por qué:** mostrar cómo actúa el sistema, del agua al piso y del piso al ambiente.
    - **Resultado:** R² = 0.94 y R² = 0.83. El piso A sube +9.15 °C, y el B (afuera) solo +0.85 °C.
12. **Evaluar el confort y predecir**
    - **Qué:** porcentaje de lecturas con T_op ≥ 18 °C (mínimo recomendado por la OMS), y predicción para una madrugada a 0 °C.
    - **Por qué:** que el efecto sea significativo no significa que alcance para el confort.
    - **Resultado:**

      | Indicador | E1 | E2 | E3 |
      |---|---|---|---|
      | Lecturas con T_op ≥ 18 °C | 1.7 % | 1.8 % | 24.0 % |

      Con piso y aislante, a 0 °C en la mañana se esperan 12.2 °C (intervalo de predicción: 9.8 a 14.6 °C).
13. **Redactar**
    - **Qué:** para cada objetivo, poner la tabla, luego el gráfico y luego la interpretación en °C, con su IC.
    - **Por qué:** no basta con "se rechaza H₀". Hay que decir cuánto cambia y con qué incertidumbre.

## 8. Cómo reproducir los resultados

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
