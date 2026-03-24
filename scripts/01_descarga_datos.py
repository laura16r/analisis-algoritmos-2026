import requests
import json
import csv
import os
import time

# Carpeta donde se guardan los datos crudos
CARPETA_RAW = "data/raw"

# Lista de 20 activos (acciones colombianas + ETFs globales)
ACTIVOS = [
    # Acciones colombianas (sufijo .CL para la BVC en Yahoo Finance)
    "EC",        # Ecopetrol (cotiza en NYSE)
    "CIB",       # Bancolombia (NYSE)
    "GGAL",      # Grupo Aval (NYSE)
    "GEB.CL",    # Grupo Energía Bogotá (BVC)
    "ISA.CL",    # ISA (BVC)
    "CELSIA.CL", # Bancolombia preferencial (BVC)
    "NUTRESA.CL",  # Grupo Nutresa (BVC)
    "EXITO.CL",    # Grupo Éxito (BVC) - Nota: puede requerir ajuste de ticker
    "CEMARGOS.CL", # Cementos Argos (BVC)
    "CNEC.CL",     # Canacol Energy (BVC)

    # ETFs y acciones globales relevantes
    "VOO",       # Vanguard S&P 500 ETF
    "SPY",       # SPDR S&P 500 ETF
    "QQQ",       # Invesco QQQ (Nasdaq 100)
    "IVV",       # iShares Core S&P 500
    "VTI",       # Vanguard Total Stock Market ETF
    "EEM",       # iShares MSCI Emerging Markets ETF
    "GLD",       # SPDR Gold Shares
    "AAPL",      # Apple
    "MSFT",      # Microsoft
    "AMZN",      # Amazon
]

# Parámetros de descarga
INTERVALO = "1d"    # Datos diarios
RANGO     = "5y"    # Últimos 5 años

# Cabeceras HTTP para simular un navegador real (Yahoo a veces bloquea bots)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# ─────────────────────────────────────────────
# FUNCIÓN 1: Construir la URL de consulta
# ─────────────────────────────────────────────

def construir_url(ticker, intervalo, rango):
    """
    Construye manualmente la URL para la API de Yahoo Finance.

    Parámetros:
        ticker   : símbolo del activo, ej. "EC"
        intervalo: frecuencia de los datos, ej. "1d" (diario)
        rango    : horizonte histórico, ej. "5y" (5 años)

    Retorna:
        url (str): URL completa lista para hacer la petición
    """
    base = "https://query1.finance.yahoo.com/v8/finance/chart/"
    url  = f"{base}{ticker}?interval={intervalo}&range={rango}"
    return url


# ─────────────────────────────────────────────
# FUNCIÓN 2: Hacer la petición HTTP y obtener JSON
# ─────────────────────────────────────────────

def descargar_json(url, ticker):
    """
    Hace la petición HTTP GET a la URL dada y retorna el JSON parseado.

    Maneja errores de red, códigos HTTP incorrectos y JSON malformado.

    Parámetros:
        url    : URL a consultar
        ticker : nombre del activo (solo para mensajes de error)

    Retorna:
        dict con el JSON de respuesta, o None si hubo error
    """
    try:
        respuesta = requests.get(url, headers=HEADERS, timeout=15)

        # Verificar que el servidor respondió OK (código 200)
        if respuesta.status_code != 200:
            print(f"  [ERROR] {ticker}: el servidor respondió con código {respuesta.status_code}")
            return None

        # Parsear el texto de la respuesta como JSON
        datos = json.loads(respuesta.text)
        return datos

    except requests.exceptions.ConnectionError:
        print(f"  [ERROR] {ticker}: no hay conexión a internet.")
        return None

    except requests.exceptions.Timeout:
        print(f"  [ERROR] {ticker}: la petición tardó demasiado (timeout).")
        return None

    except json.JSONDecodeError:
        print(f"  [ERROR] {ticker}: la respuesta no es un JSON válido.")
        return None


# ─────────────────────────────────────────────
# FUNCIÓN 3: Extraer los datos del JSON de Yahoo
# ─────────────────────────────────────────────

def parsear_respuesta(datos_json, ticker):
    """
    Extrae los campos relevantes del JSON de Yahoo Finance.

    La estructura del JSON de Yahoo es:
    {
      "chart": {
        "result": [{
          "timestamp": [...],           ← fechas en UNIX timestamp
          "indicators": {
            "quote": [{
              "open":   [...],
              "close":  [...],
              "high":   [...],
              "low":    [...],
              "volume": [...]
            }]
          }
        }]
      }
    }

    Parámetros:
        datos_json : dict con el JSON completo
        ticker     : símbolo del activo

    Retorna:
        lista de dicts, cada uno con una fila de datos
    """
    try:
        resultado = datos_json["chart"]["result"]

        if resultado is None or len(resultado) == 0:
            print(f"  [AVISO] {ticker}: Yahoo no devolvió datos.")
            return []

        bloque    = resultado[0]
        timestamps = bloque["timestamp"]
        quote      = bloque["indicators"]["quote"][0]

        abre    = quote.get("open",   [])
        cierre  = quote.get("close",  [])
        maximo  = quote.get("high",   [])
        minimo  = quote.get("low",    [])
        volumen = quote.get("volume", [])

        filas = []

        for i in range(len(timestamps)):
            # Convertir UNIX timestamp a fecha legible (YYYY-MM-DD)
            import datetime
            fecha = datetime.datetime.utcfromtimestamp(timestamps[i]).strftime("%Y-%m-%d")

            # Algunos valores pueden ser None si no hubo cotización ese día
            fila = {
                "ticker":  ticker,
                "fecha":   fecha,
                "open":    abre[i]    if i < len(abre)    and abre[i]    is not None else "",
                "close":   cierre[i]  if i < len(cierre)  and cierre[i]  is not None else "",
                "high":    maximo[i]  if i < len(maximo)  and maximo[i]  is not None else "",
                "low":     minimo[i]  if i < len(minimo)  and minimo[i]  is not None else "",
                "volume":  volumen[i] if i < len(volumen) and volumen[i] is not None else "",
            }
            filas.append(fila)

        return filas

    except (KeyError, IndexError, TypeError) as e:
        print(f"  [ERROR] {ticker}: estructura del JSON inesperada. Detalle: {e}")
        return []


# ─────────────────────────────────────────────
# FUNCIÓN 4: Guardar los datos en un archivo CSV
# ─────────────────────────────────────────────

def guardar_csv(filas, ticker, carpeta):
    """
    Guarda la lista de filas como un archivo CSV en la carpeta indicada.

    Parámetros:
        filas   : lista de dicts con los datos
        ticker  : nombre del activo (usado para el nombre del archivo)
        carpeta : ruta de la carpeta donde se guarda
    """
    if not filas:
        print(f"  [AVISO] {ticker}: no hay datos para guardar.")
        return

    # Crear la carpeta si no existe
    os.makedirs(carpeta, exist_ok=True)

    ruta_archivo = os.path.join(carpeta, f"{ticker.replace('.', '_')}.csv")

    columnas = ["ticker", "fecha", "open", "close", "high", "low", "volume"]

    with open(ruta_archivo, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()        # Escribe la fila de encabezados
        escritor.writerows(filas)     # Escribe todas las filas de datos

    print(f"  [OK] {ticker}: {len(filas)} registros guardados en {ruta_archivo}")


# ─────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  DESCARGA DE DATOS FINANCIEROS - Yahoo Finance")
    print("=" * 55)
    print(f"  Activos a descargar : {len(ACTIVOS)}")
    print(f"  Intervalo           : {INTERVALO}")
    print(f"  Rango histórico     : {RANGO}")
    print(f"  Carpeta destino     : {CARPETA_RAW}")
    print("=" * 55)

    exitosos  = 0
    fallidos  = []

    for ticker in ACTIVOS:
        print(f"\nDescargando: {ticker}")

        # Paso 1: construir la URL
        url = construir_url(ticker, INTERVALO, RANGO)

        # Paso 2: hacer la petición HTTP
        datos_json = descargar_json(url, ticker)

        if datos_json is None:
            fallidos.append(ticker)
            continue

        # Paso 3: parsear el JSON y extraer los campos
        filas = parsear_respuesta(datos_json, ticker)

        if not filas:
            fallidos.append(ticker)
            continue

        # Paso 4: guardar en CSV
        guardar_csv(filas, ticker, CARPETA_RAW)
        exitosos += 1

        # Pausa de 1 segundo entre peticiones para no saturar el servidor
        time.sleep(1)

    # Resumen final
    print("\n" + "=" * 55)
    print(f"  Descarga completada.")
    print(f"  Exitosos : {exitosos} / {len(ACTIVOS)}")
    if fallidos:
        print(f"  Fallidos : {', '.join(fallidos)}")
    print("=" * 55)


if __name__ == "__main__":
    main()