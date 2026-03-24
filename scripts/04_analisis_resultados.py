import csv
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

ARCHIVO_TIEMPOS = "results/tabla_tiempos.csv"
CARPETA_RESULTS = "results"


# ─────────────────────────────────────────────
# LEER TABLA DE TIEMPOS
# ─────────────────────────────────────────────

def leer_tiempos(ruta):
    datos = []
    with open(ruta, mode="r", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            datos.append({
                "num":         int(fila["#"]),
                "nombre":      fila["Algoritmo"],
                "complejidad": fila["Complejidad"],
                "tamaño":      int(fila["Tamaño"]),
                "tiempo":      float(fila["Tiempo (s)"]),
            })
    return datos


# ─────────────────────────────────────────────
# GENERAR GRÁFICA DE BARRAS
# ─────────────────────────────────────────────

def generar_grafica(datos, ruta_salida):
    # Ordenar de menor a mayor tiempo (ascendente)
    datos_ordenados = sorted(datos, key=lambda x: x["tiempo"])

    nombres   = [f"{d['num']}. {d['nombre']}" for d in datos_ordenados]
    tiempos   = [d["tiempo"] for d in datos_ordenados]
    complejidades = [d["complejidad"] for d in datos_ordenados]

    # Colores: verde para rápidos, amarillo para medios, rojo para lentos
    def color_por_tiempo(t):
        if t < 1:
            return "#2ecc71"   # verde
        elif t < 20:
            return "#f39c12"   # naranja
        else:
            return "#e74c3c"   # rojo

    colores = [color_por_tiempo(t) for t in tiempos]

    # ── Figura ──
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor("#1e1e2e")
    ax.set_facecolor("#1e1e2e")

    barras = ax.barh(nombres, tiempos, color=colores, edgecolor="#2d2d44",
                     linewidth=0.8, height=0.65)

    # Etiquetas de tiempo al final de cada barra
    for barra, tiempo, comp in zip(barras, tiempos, complejidades):
        ancho = barra.get_width()
        ax.text(
            ancho * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{tiempo:.4f} s  [{comp}]",
            va="center", ha="left",
            color="#ecf0f1", fontsize=8.5, fontfamily="monospace"
        )

    # Escala logarítmica porque la diferencia entre 0.03s y 117s es enorme
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(
        lambda x, _: f"{x:.4f} s" if x < 1 else f"{x:.1f} s"
    ))

    # Línea vertical de referencia en 1 segundo
    ax.axvline(x=1, color="#7f8c8d", linestyle="--", linewidth=1, alpha=0.6)
    ax.text(1.05, -0.7, "1 s", color="#7f8c8d", fontsize=8)

    # Estilo de ejes
    ax.tick_params(axis="y", colors="#ecf0f1", labelsize=10)
    ax.tick_params(axis="x", colors="#a0a0b0", labelsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#3d3d5c")
    ax.spines["bottom"].set_color("#3d3d5c")

    # Grilla suave
    ax.xaxis.grid(True, linestyle=":", color="#3d3d5c", alpha=0.7)
    ax.set_axisbelow(True)

    # Títulos
    ax.set_title(
        "Comparación de Tiempos — 12 Algoritmos de Ordenamiento\n"
        f"Dataset: 25,290 registros financieros  |  Orden ascendente por tiempo",
        color="#ecf0f1", fontsize=13, fontweight="bold", pad=18
    )
    ax.set_xlabel("Tiempo de ejecución (escala logarítmica)", color="#a0a0b0", fontsize=10)

    # Leyenda de colores
    from matplotlib.patches import Patch
    leyenda = [
        Patch(color="#2ecc71", label="< 1 s  (muy rápido)"),
        Patch(color="#f39c12", label="1 s – 20 s  (moderado)"),
        Patch(color="#e74c3c", label="> 20 s  (lento)"),
    ]
    ax.legend(handles=leyenda, loc="lower right",
              facecolor="#2d2d44", edgecolor="#3d3d5c",
              labelcolor="#ecf0f1", fontsize=9)

    plt.tight_layout()
    os.makedirs(CARPETA_RESULTS, exist_ok=True)
    plt.savefig(ruta_salida, dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.show()
    print(f"  [OK] Gráfica guardada en: {ruta_salida}")


# ─────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  GRÁFICA DE TIEMPOS DE ORDENAMIENTO")
    print("=" * 55)

    if not os.path.exists(ARCHIVO_TIEMPOS):
        print(f"[ERROR] No se encontró {ARCHIVO_TIEMPOS}")
        print("  Primero corre: python scripts/03_algoritmos_ordenamiento.py")
        return

    datos = leer_tiempos(ARCHIVO_TIEMPOS)
    print(f"  Algoritmos cargados: {len(datos)}")

    ruta_grafica = os.path.join(CARPETA_RESULTS, "grafica_tiempos.png")
    generar_grafica(datos, ruta_grafica)


if __name__ == "__main__":
    main()