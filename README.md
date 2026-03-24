# Análisis Algorítmico de Activos Financieros
**Universidad del Quindío — Ingeniería de Sistemas y Computación**  
**Análisis de Algoritmos — Seguimiento 1, 2026-1**

---

## Descripción

Sistema automatizado de análisis de datos financieros históricos de 20 activos (acciones colombianas BVC + ETFs globales). Implementa un proceso ETL completo y 12 algoritmos de ordenamiento desde cero, sin uso de librerías de alto nivel prohibidas.

---

## Requisitos del sistema

| Componente | Versión mínima |
|---|---|
| Python | 3.10+ |
| pip | 22+ |

---

## Instalación paso a paso

### 1. Clonar o descomprimir el proyecto

```bash
cd analisis_algoritmos
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

Sabrás que está activo porque aparece `(venv)` al inicio de la línea.

### 4. Instalar dependencias

```bash
pip install requests pandas matplotlib
```

---

## Ejecución del proyecto

Los scripts deben correrse **en orden**. Cada uno depende del anterior.

### Paso 1 — Descargar datos financieros
```bash
python scripts/01_descarga_datos.py
```
- Descarga 5 años de datos diarios para 20 activos desde Yahoo Finance
- Guarda 20 archivos CSV en `data/raw/`
- Tiempo estimado: ~25 segundos (1 segundo de pausa entre activos)

### Paso 2 — Limpiar y unificar datos
```bash
python scripts/02_limpieza_datos.py
```
- Lee los 20 CSVs, limpia valores faltantes y anomalías
- Unifica todo en `data/processed/dataset_maestro.csv`
- Resultado esperado: ~25,290 registros

### Paso 3 — Ejecutar los 12 algoritmos de ordenamiento
```bash
python scripts/03_algoritmos_ordenamiento.py
```
- Implementa y mide los 12 algoritmos sobre el dataset completo
- Verifica la correctitud de cada resultado
- Guarda `results/tabla_tiempos.csv` y `results/top15_volumen.csv`
- ⚠️ **Tiempo estimado: ~4 minutos** (Selection Sort y Gnome Sort son O(n²))

### Paso 4 — Generar la gráfica de barras
```bash
python scripts/04_analisis_resultados.py
```
- Lee los tiempos del paso anterior
- Genera `results/grafica_tiempos.png` y la abre en pantalla

---

## Estructura del proyecto

```
analisis_algoritmos/
│
├── data/
│   ├── raw/                        ← CSVs individuales por activo (generados en Paso 1)
│   └── processed/
│       └── dataset_maestro.csv     ← Dataset unificado (generado en Paso 2)
│
├── scripts/
│   ├── 01_descarga_datos.py        ← ETL: descarga via HTTP
│   ├── 02_limpieza_datos.py        ← ETL: limpieza y unificación
│   ├── 03_algoritmos_ordenamiento.py  ← 12 algoritmos desde cero
│   └── 04_analisis_resultados.py   ← Gráfica de barras
│
├── results/
│   ├── tabla_tiempos.csv           ← Tiempos de los 12 algoritmos (generado en Paso 3)
│   ├── top15_volumen.csv           ← Top 15 días mayor volumen (generado en Paso 3)
│   └── grafica_tiempos.png         ← Gráfica comparativa (generada en Paso 4)
│
├── venv/                           ← Entorno virtual (NO subir a Git)
└── README.md                       ← Este archivo
```

---

## Activos financieros incluidos

| Ticker | Nombre | Mercado |
|---|---|---|
| EC | Ecopetrol S.A. | NYSE |
| CIB | Bancolombia S.A. | NYSE |
| GGAL | Grupo Aval | NYSE |
| GEB.CL | Grupo Energía Bogotá | BVC |
| ISA.CL | Interconexión Eléctrica S.A. | BVC |
| CELSIA.CL | Celsia S.A. E.S.P. | BVC |
| NUTRESA.CL | Grupo Nutresa | BVC |
| EXITO.CL | Almacenes Éxito S.A. | BVC |
| CEMARGOS.CL | Cementos Argos | BVC |
| CNEC.CL | Canacol Energy | BVC |
| VOO | Vanguard S&P 500 ETF | NYSE |
| SPY | SPDR S&P 500 ETF | NYSE |
| QQQ | Invesco QQQ Nasdaq 100 | Nasdaq |
| IVV | iShares Core S&P 500 | NYSE |
| VTI | Vanguard Total Stock Market ETF | NYSE |
| EEM | iShares MSCI Emerging Markets | NYSE |
| GLD | SPDR Gold Shares | NYSE |
| AAPL | Apple Inc. | Nasdaq |
| MSFT | Microsoft Corporation | Nasdaq |
| AMZN | Amazon.com Inc. | Nasdaq |

---

## Algoritmos de ordenamiento implementados

| # | Algoritmo | Complejidad | Tiempo (n=25,290) |
|---|---|---|---|
| 1 | TimSort | O(n log n) | 0.1078 s |
| 2 | Comb Sort | O(n²/2^p) | 0.3400 s |
| 3 | Selection Sort | O(n²) | 84.3676 s |
| 4 | Tree Sort | O(n log n) | 6.4797 s |
| 5 | Pigeonhole Sort | O(n + rango) | 0.0321 s |
| 6 | Bucket Sort | O(n + k) | 0.3872 s |
| 7 | QuickSort | O(n log n) | 0.2564 s |
| 8 | HeapSort | O(n log n) | 0.2564 s |
| 9 | Bitonic Sort | O(n log² n) | 0.8117 s |
| 10 | Gnome Sort | O(n²) | 114.6324 s |
| 11 | Binary Insertion Sort | O(n log n) comp / O(n²) mov | 8.8498 s |
| 12 | Radix Sort | O(n × d) | 0.1793 s |

Criterio de ordenamiento: **fecha ascendente**, desempate por **precio de cierre ascendente**.

---

## Librerías permitidas y prohibidas

| Librería | Estado | Motivo |
|---|---|---|
| `requests` | ✅ Permitida | Peticiones HTTP explícitas |
| `pandas` | ✅ Permitida | Manejo de estructuras de datos |
| `matplotlib` | ✅ Permitida | Generación de gráficas |
| `csv`, `json`, `time` | ✅ Permitidas | Stdlib de Python |
| `yfinance` | ❌ Prohibida | Encapsula la descarga |
| `pandas_datareader` | ❌ Prohibida | Encapsula la descarga |

---

## Resultados esperados

Al finalizar todos los pasos, la carpeta `results/` debe contener:

- `tabla_tiempos.csv` — tabla con los 12 algoritmos, su complejidad y tiempo de ejecución
- `top15_volumen.csv` — los 15 registros con mayor volumen de negociación
- `grafica_tiempos.png` — diagrama de barras horizontal en escala logarítmica

---

## Solución de problemas comunes

**Error: `ModuleNotFoundError: No module named 'requests'`**  
→ El entorno virtual no está activo. Ejecuta `venv\Scripts\activate` (Windows) y vuelve a intentar.

**Algunos activos muestran `[ERROR]` durante la descarga**  
→ Puede ser un problema temporal de conexión. Vuelve a correr `01_descarga_datos.py`. Los activos ya descargados no se sobreescriben si modificas el script para omitir los exitosos.

**El Paso 3 tarda mucho**  
→ Es normal. Selection Sort y Gnome Sort son O(n²) con 25,290 registros. Espera aproximadamente 4 minutos en total.

**`RecursionError` en QuickSort o Tree Sort**  
→ El script ya maneja esto con `sys.setrecursionlimit()`. Si persiste, reinicia el entorno virtual.

---

## Declaración de uso de IA

En el desarrollo de este proyecto se utilizó inteligencia artificial generativa (Claude de Anthropic) como herramienta de apoyo para la estructura del código, la explicación de conceptos y la generación de documentación. El diseño algorítmico, las decisiones técnicas y la verificación de resultados fueron realizados por el equipo de estudiantes.