"""
Script 4 - Generar Reportes y Visualizaciones
===============================================
Lee hallazgos.json y produce:

  - Gráficos PNG (matplotlib / seaborn):
      1. Línea de tiempo de lotes
      2. Mapa de calor de colonias
      3. Histograma de montos (ciclos cortos)
      4. Red de conexiones personas–empresas

  - Reporte HTML interactivo (sin dependencias externas)

Output: RESULTADOS/graficos/*.png
        RESULTADOS/reporte.html
"""

import json
import math
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # sin GUI, para entornos sin pantalla
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import networkx as nx
from pathlib import Path
from datetime import datetime

# ── Rutas ──────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent.parent
RESULTADOS = BASE_DIR / "RESULTADOS"
GRAFICOS   = RESULTADOS / "graficos"
GRAFICOS.mkdir(parents=True, exist_ok=True)
PROCESADOS = BASE_DIR / "datos" / "procesados"

# ── Estilo general ────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#0f0f1a",
    "axes.facecolor":   "#1a1a2e",
    "axes.edgecolor":   "#444",
    "axes.labelcolor":  "#ccc",
    "xtick.color":      "#aaa",
    "ytick.color":      "#aaa",
    "text.color":       "#eee",
    "grid.color":       "#333",
    "grid.linewidth":   0.5,
    "font.family":      "DejaVu Sans",
})
COLOR_ALERTA  = "#ff4b4b"
COLOR_NARANJA = "#ff9800"
COLOR_CYAN    = "#00bcd4"
COLOR_VERDE   = "#4caf50"

# ── Cargar datos ───────────────────────────────────────────────────────────────

def cargar_hallazgos() -> dict:
    with open(RESULTADOS / "hallazgos.json", encoding="utf-8") as f:
        return json.load(f)


# ── Gráfico 1: Línea de tiempo de lotes ──────────────────────────────────────

def grafico_lotes(hallazgos: dict) -> None:
    lotes = hallazgos["lotes_sospechosos"]
    if not lotes:
        print("  Sin lotes para graficar.")
        return

    fechas = [datetime.fromisoformat(l["fecha"]) for l in lotes]
    totales = [l["total_empresas"] for l in lotes]
    colores = [COLOR_ALERTA if l["nivel_riesgo"] == "CRITICO" else COLOR_NARANJA for l in lotes]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(fechas, totales, color=colores, width=5, zorder=3)
    ax.axhline(50, color=COLOR_CYAN, linestyle="--", linewidth=1, label="Umbral 50 empresas/día")
    ax.set_title("Lotes de empresas constituidas el mismo día", fontsize=14, pad=12)
    ax.set_xlabel("Fecha de constitución")
    ax.set_ylabel("Número de empresas")
    ax.grid(axis="y", zorder=0)

    rojo_patch   = mpatches.Patch(color=COLOR_ALERTA,  label="Crítico (≥100)")
    naran_patch  = mpatches.Patch(color=COLOR_NARANJA, label="Alto (≥50)")
    ax.legend(handles=[rojo_patch, naran_patch], loc="upper left")

    plt.tight_layout()
    ruta = GRAFICOS / "1_lotes_por_fecha.png"
    plt.savefig(ruta, dpi=150)
    plt.close()
    print(f"  ✓ {ruta.name}")


# ── Gráfico 2: Mapa de calor de colonias ─────────────────────────────────────

def grafico_mapa_calor(hallazgos: dict) -> None:
    ubicaciones = hallazgos["ubicaciones_anomalas"]
    if not ubicaciones:
        print("  Sin ubicaciones para graficar.")
        return

    # Tabla: colonia × cantidad de empresas (simulamos con colonias extraídas)
    filas = []
    for u in ubicaciones:
        for col in u["colonias"]:
            filas.append({"colonia": col[:25], "empresas": u["total_empresas"]})

    df = pd.DataFrame(filas).groupby("colonia")["empresas"].sum().reset_index()
    df = df.sort_values("empresas", ascending=False).head(15)

    pivot = df.set_index("colonia").T      # 1 fila, columnas = colonias

    fig, ax = plt.subplots(figsize=(12, 3))
    sns.heatmap(
        pivot,
        ax=ax,
        cmap="YlOrRd",
        linewidths=0.5,
        linecolor="#111",
        annot=True,
        fmt="g",
        cbar_kws={"label": "Empresas"},
    )
    ax.set_title("Concentración de empresas por colonia (top 15)", fontsize=13, pad=10)
    ax.set_yticks([])
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()

    ruta = GRAFICOS / "2_mapa_calor_colonias.png"
    plt.savefig(ruta, dpi=150)
    plt.close()
    print(f"  ✓ {ruta.name}")


# ── Gráfico 3: Histograma de montos (ciclos cortos) ───────────────────────────

def grafico_montos(hallazgos: dict) -> None:
    ciclos = hallazgos["ciclos_cortos"]
    if not ciclos:
        print("  Sin ciclos cortos para graficar.")
        return

    montos = [c["monto"] / 1_000_000 for c in ciclos]   # en millones MXN
    dias   = [c["dias"] for c in ciclos]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Histograma de montos
    ax1.hist(montos, bins=20, color=COLOR_ALERTA, edgecolor="#111", zorder=3)
    ax1.set_title("Distribución de montos — contratos ciclo corto", fontsize=11)
    ax1.set_xlabel("Monto (millones MXN)")
    ax1.set_ylabel("Frecuencia")
    ax1.grid(axis="y", zorder=0)

    # Distribución de días de duración
    conteo_dias = pd.Series(dias).value_counts().sort_index()
    ax2.bar(conteo_dias.index, conteo_dias.values, color=COLOR_NARANJA, edgecolor="#111", zorder=3)
    ax2.set_title("Duración de contratos sospechosos (días)", fontsize=11)
    ax2.set_xlabel("Días de duración")
    ax2.set_ylabel("Número de contratos")
    ax2.set_xticks(range(0, 8))
    ax2.grid(axis="y", zorder=0)

    plt.suptitle("Contratos con ciclo corto (<7 días)", fontsize=13, y=1.01)
    plt.tight_layout()

    ruta = GRAFICOS / "3_montos_ciclos_cortos.png"
    plt.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {ruta.name}")


# ── Gráfico 4: Red personas–empresas ──────────────────────────────────────────

def grafico_red(hallazgos: dict) -> None:
    fantasmas = hallazgos["personas_fantasma"]
    if not fantasmas:
        print("  Sin fantasmas para graficar.")
        return

    G = nx.Graph()

    for persona in fantasmas[:8]:      # limitar a 8 para legibilidad
        nodo_p = persona["nombre"][:20]
        G.add_node(nodo_p, tipo="persona", riesgo=persona["nivel_riesgo"])

        for emp in persona["muestra_empresas"]:
            nodo_e = emp[:18]
            G.add_node(nodo_e, tipo="empresa")
            G.add_edge(nodo_p, nodo_e)

    colores_nodo = []
    for n, data in G.nodes(data=True):
        if data.get("tipo") == "persona":
            colores_nodo.append(COLOR_ALERTA if data.get("riesgo") == "CRITICO" else COLOR_NARANJA)
        else:
            colores_nodo.append(COLOR_CYAN)

    tamanos = [
        500 if G.nodes[n].get("tipo") == "persona" else 200
        for n in G.nodes
    ]

    fig, ax = plt.subplots(figsize=(14, 9))
    pos = nx.spring_layout(G, seed=42, k=2)
    nx.draw_networkx(
        G, pos,
        ax=ax,
        node_color=colores_nodo,
        node_size=tamanos,
        font_size=6,
        font_color="#fff",
        edge_color="#555",
        width=0.8,
    )
    ax.set_title(
        "Red de conexiones: Personas fantasma → Empresas (muestra)",
        fontsize=13, pad=12
    )

    persona_patch = mpatches.Patch(color=COLOR_ALERTA, label="Persona (riesgo)")
    empresa_patch = mpatches.Patch(color=COLOR_CYAN,   label="Empresa")
    ax.legend(handles=[persona_patch, empresa_patch], loc="upper left")
    ax.axis("off")

    plt.tight_layout()
    ruta = GRAFICOS / "4_red_personas_empresas.png"
    plt.savefig(ruta, dpi=150)
    plt.close()
    print(f"  ✓ {ruta.name}")


# ── Reporte HTML ───────────────────────────────────────────────────────────────

def generar_html(hallazgos: dict) -> None:
    r = hallazgos["resumen"]
    fecha_gen = datetime.now().strftime("%d/%m/%Y %H:%M")

    def tabla_lotes() -> str:
        filas = ""
        for l in hallazgos["lotes_sospechosos"]:
            nivel_class = "critico" if l["nivel_riesgo"] == "CRITICO" else "alto"
            filas += f"""
            <tr>
              <td>{l['fecha']}</td>
              <td>{l['total_empresas']}</td>
              <td>{', '.join(l['representantes_unicos'][:2])}</td>
              <td><span class="badge {nivel_class}">{l['nivel_riesgo']}</span></td>
            </tr>"""
        return filas

    def tabla_ciclos() -> str:
        filas = ""
        for c in hallazgos["ciclos_cortos"][:20]:
            nivel_class = "critico" if c["nivel_riesgo"] == "CRITICO" else "alto"
            filas += f"""
            <tr>
              <td>{c['empresa'][:30]}</td>
              <td>{c['dependencia']}</td>
              <td>${c['monto']:,.0f}</td>
              <td>{c['dias']} días</td>
              <td><span class="badge {nivel_class}">{c['nivel_riesgo']}</span></td>
            </tr>"""
        return filas

    def tabla_fantasmas() -> str:
        filas = ""
        for p in hallazgos["personas_fantasma"]:
            nivel_class = "critico" if p["nivel_riesgo"] == "CRITICO" else "alto"
            filas += f"""
            <tr>
              <td>{p['nombre']}</td>
              <td>{p['total_empresas']}</td>
              <td>{p['primera_empresa']} — {p['ultima_empresa']}</td>
              <td><span class="badge {nivel_class}">{p['nivel_riesgo']}</span></td>
            </tr>"""
        return filas

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Transparencia MX — Reporte de Hallazgos</title>
  <style>
    :root {{
      --rojo: #ff4b4b; --naranja: #ff9800; --cyan: #00bcd4;
      --bg: #0f0f1a; --card: #1a1a2e; --borde: #2d2d4e;
      --texto: #e0e0e0; --gris: #888;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', sans-serif; background: var(--bg); color: var(--texto); line-height: 1.6; }}
    header {{ background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 2rem; text-align: center; border-bottom: 2px solid var(--rojo); }}
    header h1 {{ font-size: 2rem; color: #fff; }}
    header p  {{ color: var(--gris); margin-top: .5rem; }}
    .container {{ max-width: 1100px; margin: 0 auto; padding: 2rem 1rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 1rem; margin-bottom: 2.5rem; }}
    .kpi {{ background: var(--card); border: 1px solid var(--borde); border-radius: 10px; padding: 1.2rem; text-align: center; }}
    .kpi .num {{ font-size: 2.2rem; font-weight: 700; color: var(--rojo); }}
    .kpi .lbl {{ font-size: .75rem; color: var(--gris); margin-top: .3rem; text-transform: uppercase; }}
    .card {{ background: var(--card); border: 1px solid var(--borde); border-radius: 10px; padding: 1.5rem; margin-bottom: 1.5rem; }}
    .card h2 {{ font-size: 1.1rem; margin-bottom: 1rem; color: var(--cyan); display: flex; align-items: center; gap: .5rem; }}
    table {{ width: 100%; border-collapse: collapse; font-size: .85rem; }}
    th {{ background: #0d0d1f; padding: .6rem .8rem; text-align: left; color: var(--gris); font-weight: 500; }}
    td {{ padding: .55rem .8rem; border-bottom: 1px solid var(--borde); }}
    tr:hover td {{ background: #1e1e38; }}
    .badge {{ padding: .2rem .6rem; border-radius: 4px; font-size: .75rem; font-weight: 600; }}
    .badge.critico {{ background: rgba(255,75,75,.2); color: var(--rojo); border: 1px solid var(--rojo); }}
    .badge.alto     {{ background: rgba(255,152,0,.2); color: var(--naranja); border: 1px solid var(--naranja); }}
    .grafico {{ width: 100%; border-radius: 8px; margin-top: .8rem; }}
    footer {{ text-align: center; padding: 2rem; color: var(--gris); font-size: .8rem; border-top: 1px solid var(--borde); margin-top: 2rem; }}
  </style>
</head>
<body>
<header>
  <h1>Transparencia MX — Reporte de Hallazgos</h1>
  <p>Análisis de fraude corporativo | Generado: {fecha_gen}</p>
</header>

<div class="container">

  <!-- KPIs -->
  <div class="kpis">
    <div class="kpi"><div class="num">{r['total_lotes']}</div><div class="lbl">Fechas sospechosas</div></div>
    <div class="kpi"><div class="num">{r['total_ubicaciones']}</div><div class="lbl">Dirs. anómalas</div></div>
    <div class="kpi"><div class="num">{r['total_ciclos_cortos']}</div><div class="lbl">Contratos ciclo corto</div></div>
    <div class="kpi"><div class="num">{r['total_nombres_fantasma']}</div><div class="lbl">Nombres fantasma</div></div>
    <div class="kpi"><div class="num">{r['total_personas_fantasma']}</div><div class="lbl">Personas fantasma</div></div>
    <div class="kpi"><div class="num">${r['monto_en_riesgo']/1e6:.1f}M</div><div class="lbl">MXN en riesgo</div></div>
  </div>

  <!-- Lotes -->
  <div class="card">
    <h2>📅 Patrón 1 — Lotes de empresas por fecha</h2>
    <img src="graficos/1_lotes_por_fecha.png" class="grafico" alt="Lotes por fecha">
    <table>
      <thead><tr><th>Fecha</th><th>Empresas</th><th>Representantes (muestra)</th><th>Riesgo</th></tr></thead>
      <tbody>{tabla_lotes()}</tbody>
    </table>
  </div>

  <!-- Ciclos cortos -->
  <div class="card">
    <h2>⚡ Patrón 3 — Contratos con ciclo corto (&lt;7 días)</h2>
    <img src="graficos/3_montos_ciclos_cortos.png" class="grafico" alt="Montos ciclos cortos">
    <table>
      <thead><tr><th>Empresa</th><th>Dependencia</th><th>Monto</th><th>Duración</th><th>Riesgo</th></tr></thead>
      <tbody>{tabla_ciclos()}</tbody>
    </table>
  </div>

  <!-- Red -->
  <div class="card">
    <h2>🕸️ Patrón 5 — Fantasmas empresariales</h2>
    <img src="graficos/4_red_personas_empresas.png" class="grafico" alt="Red personas-empresas">
    <table>
      <thead><tr><th>Nombre</th><th>Empresas</th><th>Período</th><th>Riesgo</th></tr></thead>
      <tbody>{tabla_fantasmas()}</tbody>
    </table>
  </div>

  <!-- Calor -->
  <div class="card">
    <h2>🗺️ Patrón 2 — Concentración geográfica</h2>
    <img src="graficos/2_mapa_calor_colonias.png" class="grafico" alt="Mapa de calor colonias">
  </div>

</div>

<footer>
  Transparencia MX · Código abierto · Datos públicos · {fecha_gen}
</footer>
</body>
</html>"""

    ruta = RESULTADOS / "reporte.html"
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  ✓ {ruta.name}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Paso 4: Generando reportes y gráficos...\n")

    hallazgos = cargar_hallazgos()

    grafico_lotes(hallazgos)
    grafico_mapa_calor(hallazgos)
    grafico_montos(hallazgos)
    grafico_red(hallazgos)
    generar_html(hallazgos)

    print(f"\n  Todos los archivos guardados en: {RESULTADOS}")
    print("  Abre RESULTADOS/reporte.html en tu navegador.")


if __name__ == "__main__":
    main()
