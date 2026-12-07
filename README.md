# Análisis de Vibraciones y Diagnóstico de Fallas en Máquinas Rotativas

Este repositorio contiene material práctico en Python para el estudio y análisis de señales de vibración orientadas al mantenimiento predictivo y diagnóstico de fallas en equipo biomédico. Incluye tanto la simulación de escenarios en una centrífuga clínica como el procesamiento de señales reales de acelerometría.

---

## Contenido del Repositorio

* **`centrifuga.py`**: Script de simulación de un estudio de caso de una centrífuga clínica operando a $3.000\text{ RPM}$ ($1\text{x} = 50\text{ Hz}$). Genera señales sintéticas de velocidad de vibración ($\text{mm/s}$) para tres condiciones de operación y guarda las gráficas en el dominio del tiempo y de la frecuencia (FFT) con los límites de severidad de la norma **ISO 20816 (Clase I)**.
* **`codigo_fallas.py`**: Script para cargar y procesar señales reales de vibración provenientes de acelerómetros en formato `.npz` (basado en el conjunto de datos de rodamientos de *Case Western Reserve University* - [CWRU Bearing NumPy](https://github.com/srigas/CWRU_Bearing_NumPy/)). Realiza la integración numérica de aceleración a velocidad, calcula métricas estadísticas y grafica el espectro de frecuencias.
* **Archivos de datos (`.npz`)**: Registros de señales de aceleración (por ejemplo, `1750_B_21_DE12.npz`) que contienen mediciones en distintos puntos del banco de pruebas (`DE`: *Drive End*, `FE`: *Fan End*, `BA`: *Baseline*).

---

## Requisitos Previos

Para ejecutar los scripts necesitas tener instalado **Python 3.8 o superior** y las siguientes librerías científicas:

* `numpy`
* `matplotlib`
* `scipy`

Puedes instalar todas las dependencias ejecutando el siguiente comando en tu terminal:

```bash
pip install numpy matplotlib scipy
```

---

## Guía de Uso

### 1. Simulación de Centrífuga Clínica (`centrifuga.py`)

Este script modela tres escenarios con una frecuencia de muestreo $f_s = 4000\text{ Hz}$ y una duración de $2\text{ s}$:
1. **Línea base (Centrífuga sana)**: Operación normal dentro de la Zona B de la norma ISO 20816.
2. **Escenario A**: Falla por desbalanceo de masa (predominio del componente $1\text{x}$).
3. **Escenario B**: Desgaste de rodamientos y holgura mecánica (armónicos, componentes de alta frecuencia e impactos periódicos).

**Ejecución:**
```bash
python centrifuga.py
```

**Resultados:**
Al finalizar, el script imprimirá en consola el valor RMS global de cada caso y generará automáticamente tres imágenes en alta resolución en la misma carpeta:
* `espectro_linea_base.png`
* `espectro_escenario_A.png`
* `espectro_escenario_B.png`

---

### 2. Procesamiento de Señales de Acelerómetro (`codigo_fallas.py`)

Este script toma una señal real de aceleración (en $g$), aplica un filtro pasa-altos Butterworth de orden 4 a $10\text{ Hz}$ y la integra numéricamente para obtener la señal de velocidad ($\text{mm/s}$). Posteriormente, calcula:
* Valor **RMS** de la velocidad.
* **Curtosis de Pearson** (comparando el histograma de la señal con una distribución normal teórica).
* **Espectro de amplitud unilateral (FFT)**.

**Configuración:**
Antes de ejecutar, verifica que el archivo `.npz` esté en el mismo directorio que el script. Puedes cambiar el archivo a analizar o el canal del sensor modificando estas líneas al inicio de `codigo_fallas.py`:

```python
filename = '1750_B_21_DE12.npz'
s_type = 'FE'  # Opciones disponibles según el archivo: 'BA', 'DE', 'FE'
```

**Ejecución:**
```bash
python codigo_fallas.py
```

**Resultados:**
Se abrirá una ventana interactiva con tres paneles: la señal de velocidad en el tiempo (con su nivel RMS), el histograma de densidad de probabilidad con el valor de curtosis y el espectro FFT.

---

## Créditos y Referencias

* **Autoría**: Carolina Corredor.
* **Conjunto de datos de ejemplo**: [CWRU Bearing Dataset en formato NumPy](https://github.com/srigas/CWRU_Bearing_NumPy/).
* **Normativa de referencia**: ISO 20816 (Evaluación de la vibración en máquinas).
