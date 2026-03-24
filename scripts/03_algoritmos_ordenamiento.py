import csv
import time
import os

ARCHIVO_ENTRADA = "data/processed/dataset_maestro.csv"
CARPETA_RESULTS = "results"

# ─────────────────────────────────────────────
# FUNCIÓN: Leer el dataset maestro
# ─────────────────────────────────────────────

def leer_dataset(ruta):
    """
    Lee el dataset maestro y retorna una lista de dicts
    con fecha como string y close como float.
    """
    filas = []
    with open(ruta, mode="r", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            filas.append({
                "ticker": fila["ticker"],
                "fecha":  fila["fecha"],
                "close":  float(fila["close"]),
                "open":   float(fila["open"])   if fila["open"]   != "" else 0.0,
                "high":   float(fila["high"])   if fila["high"]   != "" else 0.0,
                "low":    float(fila["low"])     if fila["low"]    != "" else 0.0,
                "volume": int(fila["volume"])   if fila["volume"] != "" else 0,
            })
    return filas


# ─────────────────────────────────────────────
# CLAVE DE COMPARACIÓN
# Criterio 1: fecha (string YYYY-MM-DD, comparable lexicográficamente)
# Criterio 2: close (cuando la fecha es igual)
# ─────────────────────────────────────────────

def clave(registro):
    """Retorna una tupla (fecha, close) para comparar registros."""
    return (registro["fecha"], registro["close"])

def menor_o_igual(a, b):
    """Retorna True si el registro a debe ir antes o igual que b."""
    return clave(a) <= clave(b)

def menor(a, b):
    """Retorna True si el registro a debe ir estrictamente antes que b."""
    return clave(a) < clave(b)


# ═══════════════════════════════════════════════════════
# 1. TIMSORT  —  O(n log n)
# ═══════════════════════════════════════════════════════
# Algoritmo híbrido: divide en bloques pequeños (runs),
# los ordena con inserción y los fusiona con merge sort.
# Es el algoritmo que usa Python internamente, pero aquí
# lo implementamos desde cero.

def timsort(arr):
    arr = arr[:]
    RUN = 32  # Tamaño del bloque

    def insertion_sort_run(a, izq, der):
        for i in range(izq + 1, der + 1):
            temp = a[i]
            j = i - 1
            while j >= izq and menor(temp, a[j]):
                a[j + 1] = a[j]
                j -= 1
            a[j + 1] = temp

    def merge(a, izq, mid, der):
        left  = a[izq:mid + 1]
        right = a[mid + 1:der + 1]
        i = j = 0
        k = izq
        while i < len(left) and j < len(right):
            if menor_o_igual(left[i], right[j]):
                a[k] = left[i]; i += 1
            else:
                a[k] = right[j]; j += 1
            k += 1
        while i < len(left):
            a[k] = left[i]; i += 1; k += 1
        while j < len(right):
            a[k] = right[j]; j += 1; k += 1

    n = len(arr)
    for inicio in range(0, n, RUN):
        insertion_sort_run(arr, inicio, min(inicio + RUN - 1, n - 1))

    tamaño = RUN
    while tamaño < n:
        for izq in range(0, n, 2 * tamaño):
            mid = min(izq + tamaño - 1, n - 1)
            der = min(izq + 2 * tamaño - 1, n - 1)
            if mid < der:
                merge(arr, izq, mid, der)
        tamaño *= 2

    return arr


# ═══════════════════════════════════════════════════════
# 2. COMB SORT  —  O(n² / 2^p) promedio, O(n²) peor caso
# ═══════════════════════════════════════════════════════
# Mejora de Bubble Sort: en lugar de comparar elementos
# adyacentes, usa una brecha (gap) que se reduce con un
# factor de 1.3 en cada pasada. Elimina los "tortugas"
# (elementos pequeños al final que Bubble tarda en mover).

def comb_sort(arr):
    arr = arr[:]
    n      = len(arr)
    gap    = n
    factor = 1.3
    ordenado = False

    while not ordenado:
        gap = int(gap / factor)
        if gap <= 1:
            gap = 1
            ordenado = True

        i = 0
        while i + gap < n:
            if menor(arr[i + gap], arr[i]):
                arr[i], arr[i + gap] = arr[i + gap], arr[i]
                ordenado = False
            i += 1

    return arr


# ═══════════════════════════════════════════════════════
# 3. SELECTION SORT  —  O(n²)
# ═══════════════════════════════════════════════════════
# En cada pasada busca el elemento mínimo del resto del
# arreglo y lo pone en su posición correcta. Siempre
# hace exactamente n*(n-1)/2 comparaciones.

def selection_sort(arr):
    arr = arr[:]
    n = len(arr)

    for i in range(n):
        idx_min = i
        for j in range(i + 1, n):
            if menor(arr[j], arr[idx_min]):
                idx_min = j
        arr[i], arr[idx_min] = arr[idx_min], arr[i]

    return arr


# ═══════════════════════════════════════════════════════
# 4. TREE SORT  —  O(n log n)
# ═══════════════════════════════════════════════════════
# Inserta todos los elementos en un Árbol Binario de
# Búsqueda (BST) y luego los extrae con recorrido
# in-order (izquierda → raíz → derecha), que los devuelve
# en orden ascendente.

class NodoBST:
    def __init__(self, valor):
        self.valor    = valor
        self.izquierda = None
        self.derecha   = None

def insertar_bst(raiz, valor):
    if raiz is None:
        return NodoBST(valor)
    if menor(valor, raiz.valor):
        raiz.izquierda = insertar_bst(raiz.izquierda, valor)
    else:
        raiz.derecha = insertar_bst(raiz.derecha, valor)
    return raiz

def inorder_bst(raiz, resultado):
    if raiz:
        inorder_bst(raiz.izquierda, resultado)
        resultado.append(raiz.valor)
        inorder_bst(raiz.derecha, resultado)

def tree_sort(arr):
    if not arr:
        return arr[:]

    # Para datasets grandes, BST recursivo puede causar
    # RecursionError. Aumentamos el límite temporalmente.
    import sys
    limite_original = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limite_original, len(arr) * 3))

    raiz = None
    for elem in arr:
        raiz = insertar_bst(raiz, elem)

    resultado = []
    inorder_bst(raiz, resultado)

    sys.setrecursionlimit(limite_original)
    return resultado


# ═══════════════════════════════════════════════════════
# 5. PIGEONHOLE SORT  —  O(n + rango)
# ═══════════════════════════════════════════════════════
# Ordena usando "casillas" (pigeonholes). Funciona bien
# cuando el rango de valores es pequeño comparado con n.
# Aquí lo aplicamos sobre el precio de cierre * 100
# (centavos enteros) para poder usar índices enteros.
# Solo funciona con valores enteros no negativos.

def pigeonhole_sort(arr):
    arr = arr[:]
    if not arr:
        return arr

    # Convertir fecha a entero YYYYMMDD para usarla como índice
    def fecha_a_int(fecha):
        return int(fecha.replace("-", ""))

    fechas_int = [fecha_a_int(r["fecha"]) for r in arr]
    minimo = min(fechas_int)
    maximo = max(fechas_int)
    rango  = maximo - minimo + 1

    casillas = [[] for _ in range(rango)]
    for i, r in enumerate(arr):
        casillas[fechas_int[i] - minimo].append(r)

    # Dentro de cada casilla (misma fecha), ordenar por close
    resultado = []
    for casilla in casillas:
        if len(casilla) > 1:
            # Insertion sort por close dentro de la casilla
            for i in range(1, len(casilla)):
                temp = casilla[i]
                j = i - 1
                while j >= 0 and casilla[j]["close"] > temp["close"]:
                    casilla[j + 1] = casilla[j]
                    j -= 1
                casilla[j + 1] = temp
        resultado.extend(casilla)

    return resultado
 
# ═══════════════════════════════════════════════════════
# 6. BUCKET SORT  —  O(n + k) promedio
# ═══════════════════════════════════════════════════════
# Distribuye los elementos en k cubetas (buckets) según
# su valor. Cada cubeta se ordena internamente con
# insertion sort. Luego se concatenan las cubetas.
# Funciona mejor cuando los datos están distribuidos
# uniformemente.

def bucket_sort(arr):
    arr = arr[:]
    n = len(arr)
    if n == 0:
        return arr

    # Ordenar por fecha usando cubetas, luego por close dentro de cada cubeta
    def fecha_a_int(fecha):
        return int(fecha.replace("-", ""))

    fechas_int = [fecha_a_int(r["fecha"]) for r in arr]
    minimo = min(fechas_int)
    maximo = max(fechas_int)
    rango  = maximo - minimo

    k = max(1, n // 10)
    cubetas = [[] for _ in range(k)]

    for i, r in enumerate(arr):
        if rango == 0:
            idx = 0
        else:
            idx = int((fechas_int[i] - minimo) / rango * (k - 1))
        cubetas[idx].append(r)

    def insertion_sort_bucket(b):
        for i in range(1, len(b)):
            temp = b[i]
            j = i - 1
            while j >= 0 and menor(temp, b[j]):
                b[j + 1] = b[j]
                j -= 1
            b[j + 1] = temp
        return b

    resultado = []
    for cubeta in cubetas:
        resultado.extend(insertion_sort_bucket(cubeta))

    return resultado

# ═══════════════════════════════════════════════════════
# 7. QUICKSORT  —  O(n log n) promedio, O(n²) peor caso
# ═══════════════════════════════════════════════════════
# Elige un pivote, divide el arreglo en elementos menores
# y mayores al pivote, y aplica recursión. Usamos el
# elemento del medio como pivote para evitar el peor caso
# en arreglos ya ordenados.

def quicksort(arr):
    arr = arr[:]

    def _quicksort(a, izq, der):
        if izq < der:
            p = particionar(a, izq, der)
            _quicksort(a, izq, p - 1)
            _quicksort(a, p + 1, der)

    def particionar(a, izq, der):
        # Pivote = elemento del medio (evita peor caso)
        mid = (izq + der) // 2
        a[mid], a[der] = a[der], a[mid]
        pivote = a[der]
        i = izq - 1
        for j in range(izq, der):
            if menor_o_igual(a[j], pivote):
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i + 1], a[der] = a[der], a[i + 1]
        return i + 1

    import sys
    sys.setrecursionlimit(max(sys.getrecursionlimit(), len(arr) * 3))
    _quicksort(arr, 0, len(arr) - 1)
    return arr


# ═══════════════════════════════════════════════════════
# 8. HEAPSORT  —  O(n log n)
# ═══════════════════════════════════════════════════════
# Construye un max-heap con todos los elementos. Luego
# extrae el máximo repetidamente y lo coloca al final.
# Garantiza O(n log n) en todos los casos.

def heapsort(arr):
    arr = arr[:]
    n   = len(arr)

    def heapify(a, n, i):
        mayor = i
        izq   = 2 * i + 1
        der   = 2 * i + 2
        if izq < n and menor(a[mayor], a[izq]):
            mayor = izq
        if der < n and menor(a[mayor], a[der]):
            mayor = der
        if mayor != i:
            a[i], a[mayor] = a[mayor], a[i]
            heapify(a, n, mayor)

    # Construir el heap
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)

    # Extraer elementos del heap
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0)

    return arr


# ═══════════════════════════════════════════════════════
# 9. BITONIC SORT  —  O(n log² n)
# ═══════════════════════════════════════════════════════
# Algoritmo paralelizable basado en redes de ordenamiento.
# Construye secuencias bitónicas (primero creciente, luego
# decreciente) y las fusiona. Requiere que n sea potencia
# de 2; si no, rellenamos con un elemento "infinito".

def bitonic_sort(arr):
    arr = arr[:]

    # Rellenar hasta la siguiente potencia de 2
    n = len(arr)
    pot2 = 1
    while pot2 < n:
        pot2 *= 2

    # Elemento "infinito" para relleno
    INFINITO = {"ticker": "", "fecha": "9999-99-99", "close": float('inf'),
                "open": 0.0, "high": 0.0, "low": 0.0, "volume": 0}
    while len(arr) < pot2:
        arr.append(INFINITO)

    def comparar_intercambiar(a, i, j, ascendente):
        if ascendente == menor(a[j], a[i]):
            a[i], a[j] = a[j], a[i]

    def bitonic_merge(a, izq, n, ascendente):
        if n > 1:
            mid = n // 2
            for i in range(izq, izq + mid):
                comparar_intercambiar(a, i, i + mid, ascendente)
            bitonic_merge(a, izq, mid, ascendente)
            bitonic_merge(a, izq + mid, mid, ascendente)

    def bitonic_sort_rec(a, izq, n, ascendente):
        if n > 1:
            mid = n // 2
            bitonic_sort_rec(a, izq, mid, True)
            bitonic_sort_rec(a, izq + mid, mid, False)
            bitonic_merge(a, izq, n, ascendente)

    import sys
    sys.setrecursionlimit(max(sys.getrecursionlimit(), pot2 * 3))
    bitonic_sort_rec(arr, 0, pot2, True)

    # Quitar el relleno
    return [r for r in arr if r["fecha"] != "9999-99-99"]


# ═══════════════════════════════════════════════════════
# 10. GNOME SORT  —  O(n²)
# ═══════════════════════════════════════════════════════
# Similar a Insertion Sort pero más simple: avanza hacia
# adelante cuando el elemento actual está en orden, y
# retrocede intercambiando cuando no lo está.
# El nombre viene del comportamiento de un gnomo
# ordenando macetas.

def gnome_sort(arr):
    arr = arr[:]
    n = len(arr)
    i = 0

    while i < n:
        if i == 0 or menor_o_igual(arr[i - 1], arr[i]):
            i += 1
        else:
            arr[i], arr[i - 1] = arr[i - 1], arr[i]
            i -= 1

    return arr


# ═══════════════════════════════════════════════════════
# 11. BINARY INSERTION SORT  —  O(n log n) comparaciones, O(n²) movimientos
# ═══════════════════════════════════════════════════════
# Mejora de Insertion Sort: en lugar de buscar la posición
# de inserción con búsqueda lineal, usa búsqueda binaria.
# Reduce las comparaciones a O(n log n) pero los
# desplazamientos siguen siendo O(n²).

def binary_insertion_sort(arr):
    arr = arr[:]

    def busqueda_binaria(a, temp, izq, der):
        """Busca la posición de inserción de temp en a[izq..der]."""
        while izq < der:
            mid = (izq + der) // 2
            if menor(temp, a[mid]):
                der = mid
            else:
                izq = mid + 1
        return izq

    for i in range(1, len(arr)):
        temp = arr[i]
        pos  = busqueda_binaria(arr, temp, 0, i)
        # Desplazar elementos para hacer espacio
        j = i
        while j > pos:
            arr[j] = arr[j - 1]
            j -= 1
        arr[pos] = temp

    return arr


# ═══════════════════════════════════════════════════════
# 12. RADIX SORT  —  O(n * d) donde d = número de dígitos
# ═══════════════════════════════════════════════════════
# Ordena por dígitos, de menos significativo a más
# significativo (LSD). Usa Counting Sort como subrutina.
# Aquí lo aplicamos sobre la fecha en formato YYYYMMDD
# convertida a entero, lo que permite ordenar
# lexicográficamente las fechas de forma eficiente.

def radix_sort(arr):
    arr = arr[:]
    if not arr:
        return arr

    def fecha_a_int(fecha):
        return int(fecha.replace("-", ""))

    def counting_sort_por_digito(a, exp):
        n      = len(a)
        salida = [None] * n
        conteo = [0] * 10

        for r in a:
            digito = (fecha_a_int(r["fecha"]) // exp) % 10
            conteo[digito] += 1

        for i in range(1, 10):
            conteo[i] += conteo[i - 1]

        for i in range(n - 1, -1, -1):
            digito = (fecha_a_int(a[i]["fecha"]) // exp) % 10
            salida[conteo[digito] - 1] = a[i]
            conteo[digito] -= 1

        for i in range(n):
            a[i] = salida[i]

    # Paso 1: ordenar por fecha con Radix
    maximo = max(fecha_a_int(r["fecha"]) for r in arr)
    exp    = 1
    while maximo // exp > 0:
        counting_sort_por_digito(arr, exp)
        exp *= 10

    # Paso 2: ordenar por close dentro de grupos de misma fecha
    # (Insertion sort estable por close, respeta el orden de fecha ya establecido)
    i = 0
    while i < len(arr):
        j = i + 1
        while j < len(arr) and arr[j]["fecha"] == arr[i]["fecha"]:
            j += 1
        # arr[i:j] son registros con la misma fecha — ordenar por close
        grupo = arr[i:j]
        for x in range(1, len(grupo)):
            temp = grupo[x]
            y = x - 1
            while y >= 0 and grupo[y]["close"] > temp["close"]:
                grupo[y + 1] = grupo[y]
                y -= 1
            grupo[y + 1] = temp
        arr[i:j] = grupo
        i = j

    return arr

# ─────────────────────────────────────────────
# MEDIR TIEMPO DE CADA ALGORITMO
# ─────────────────────────────────────────────

def medir_tiempo(algoritmo, datos):
    """
    Ejecuta el algoritmo y mide el tiempo en segundos.

    Parámetros:
        algoritmo : función de ordenamiento
        datos     : lista de registros a ordenar

    Retorna:
        (resultado_ordenado, tiempo_en_segundos)
    """
    inicio    = time.perf_counter()
    resultado = algoritmo(datos)
    fin       = time.perf_counter()
    return resultado, round(fin - inicio, 6)


# ─────────────────────────────────────────────
# VERIFICAR CORRECTITUD
# ─────────────────────────────────────────────

def verificar_orden(arr, nombre):
    """
    Verifica que el arreglo esté correctamente ordenado.
    Imprime OK o ERROR.
    """
    for i in range(len(arr) - 1):
        if menor(arr[i + 1], arr[i]):
            print(f"  [ERROR] {nombre}: orden incorrecto en posición {i}")
            return False
    print(f"  [OK] {nombre}: orden verificado correctamente")
    return True


# ─────────────────────────────────────────────
# GUARDAR TABLA DE RESULTADOS
# ─────────────────────────────────────────────

def guardar_tabla(resultados, ruta):
    """Guarda la tabla de tiempos en un CSV."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, mode="w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["#", "Algoritmo", "Complejidad", "Tamaño", "Tiempo (s)"])
        for r in resultados:
            escritor.writerow([r["num"], r["nombre"], r["complejidad"],
                                r["tamaño"], r["tiempo"]])
    print(f"\n  [OK] Tabla guardada en: {ruta}")


# ─────────────────────────────────────────────
# GUARDAR RESULTADO ORDENADO: TOP 15 MAYOR VOLUMEN
# ─────────────────────────────────────────────

def top15_mayor_volumen(datos_ordenados):
    """
    Ordena los datos por volumen de forma descendente
    y retorna los 15 primeros (mayor volumen).
    Usa Selection Sort sobre una copia pequeña para
    encontrar el top 15 sin librerías de alto nivel.
    """
    copia = datos_ordenados[:]

    # Selection Sort descendente por volumen (solo necesitamos top 15)
    for i in range(min(15, len(copia))):
        idx_max = i
        for j in range(i + 1, len(copia)):
            if copia[j]["volume"] > copia[idx_max]["volume"]:
                idx_max = j
        copia[i], copia[idx_max] = copia[idx_max], copia[i]

    return copia[:15]


# ─────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  REQUERIMIENTO 2 - ALGORITMOS DE ORDENAMIENTO")
    print("=" * 60)

    # Leer el dataset
    print("\nCargando dataset maestro...")
    datos = leer_dataset(ARCHIVO_ENTRADA)
    print(f"  Registros cargados: {len(datos)}")

    # Definir los 12 algoritmos con su complejidad
    algoritmos = [
        {"num": 1,  "nombre": "TimSort",              "complejidad": "O(n log n)",     "func": timsort},
        {"num": 2,  "nombre": "Comb Sort",             "complejidad": "O(n²/2^p)",      "func": comb_sort},
        {"num": 3,  "nombre": "Selection Sort",        "complejidad": "O(n²)",          "func": selection_sort},
        {"num": 4,  "nombre": "Tree Sort",             "complejidad": "O(n log n)",     "func": tree_sort},
        {"num": 5,  "nombre": "Pigeonhole Sort",       "complejidad": "O(n + rango)",   "func": pigeonhole_sort},
        {"num": 6,  "nombre": "Bucket Sort",           "complejidad": "O(n + k)",       "func": bucket_sort},
        {"num": 7,  "nombre": "QuickSort",             "complejidad": "O(n log n)",     "func": quicksort},
        {"num": 8,  "nombre": "HeapSort",              "complejidad": "O(n log n)",     "func": heapsort},
        {"num": 9,  "nombre": "Bitonic Sort",          "complejidad": "O(n log² n)",    "func": bitonic_sort},
        {"num": 10, "nombre": "Gnome Sort",            "complejidad": "O(n²)",          "func": gnome_sort},
        {"num": 11, "nombre": "Binary Insertion Sort", "complejidad": "O(n log n) comp","func": binary_insertion_sort},
        {"num": 12, "nombre": "Radix Sort",            "complejidad": "O(n * d)",       "func": radix_sort},
    ]

    # Advertencia para algoritmos lentos con dataset completo
    print(f"\n  AVISO: Selection Sort, Gnome Sort y Binary Insertion Sort")
    print(f"  son O(n²). Con {len(datos)} registros pueden tardar varios minutos.")
    print(f"  Los demás deberían terminar en segundos.\n")

    resultados = []
    datos_ordenados_timsort = None  # Guardaremos el resultado de TimSort

    print(f"  {'#':<4} {'Algoritmo':<25} {'Complejidad':<20} {'Tiempo (s)':>12}")
    print(f"  {'-'*65}")

    for alg in algoritmos:
        print(f"  Ejecutando {alg['nombre']}...", end=" ", flush=True)
        resultado, tiempo = medir_tiempo(alg["func"], datos)
        print(f"{tiempo:.6f} s")

        # Guardar resultado de TimSort para usarlo después
        if alg["num"] == 1:
            datos_ordenados_timsort = resultado

        resultados.append({
            "num":         alg["num"],
            "nombre":      alg["nombre"],
            "complejidad": alg["complejidad"],
            "tamaño":      len(datos),
            "tiempo":      tiempo,
            "resultado":   resultado
        })

    # Verificar correctitud de cada algoritmo
    print("\n  VERIFICACIÓN DE CORRECTITUD:")
    print(f"  {'-'*40}")
    for r in resultados:
        verificar_orden(r["resultado"], r["nombre"])

    # Guardar tabla de tiempos
    tabla_ruta = os.path.join(CARPETA_RESULTS, "tabla_tiempos.csv")
    guardar_tabla(resultados, tabla_ruta)

    # Top 15 días con mayor volumen
    print("\n  TOP 15 DÍAS CON MAYOR VOLUMEN DE NEGOCIACIÓN:")
    print(f"  {'-'*65}")
    print(f"  {'#':<4} {'Ticker':<15} {'Fecha':<12} {'Volumen':>15} {'Close':>12}")
    print(f"  {'-'*65}")

    top15 = top15_mayor_volumen(datos_ordenados_timsort)
    for i, r in enumerate(top15, 1):
        print(f"  {i:<4} {r['ticker']:<15} {r['fecha']:<12} {r['volume']:>15,} {r['close']:>12.2f}")

    # Guardar top 15 en CSV
    top15_ruta = os.path.join(CARPETA_RESULTS, "top15_volumen.csv")
    os.makedirs(CARPETA_RESULTS, exist_ok=True)
    with open(top15_ruta, mode="w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=["ticker","fecha","open","close","high","low","volume"])
        escritor.writeheader()
        escritor.writerows(top15)
    print(f"\n  [OK] Top 15 guardado en: {top15_ruta}")

    # Resumen final
    print("\n" + "=" * 60)
    print("  TABLA RESUMEN - TIEMPOS DE ORDENAMIENTO")
    print("=" * 60)
    print(f"  {'#':<4} {'Algoritmo':<25} {'Complejidad':<22} {'Tiempo (s)':>10}")
    print(f"  {'-'*65}")
    for r in sorted(resultados, key=lambda x: x["tiempo"]):
        print(f"  {r['num']:<4} {r['nombre']:<25} {r['complejidad']:<22} {r['tiempo']:>10.6f}")
    print("=" * 60)
    print("\nListo. Ahora corre 04_analisis_resultados.py para generar la gráfica.")


if __name__ == "__main__":
    main()