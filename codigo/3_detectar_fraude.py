"""
Script 3 - Detectar Patrones de Fraude  ← EL MÁS IMPORTANTE
==============================================================
Lee los datos limpios y aplica 5 algoritmos de detección:

  PATRÓN 1: Lotes — 50+ empresas constituidas el mismo día
  PATRÓN 2: Ubicaciones — 20+ empresas en la misma dirección
  PATRÓN 3: Ciclos cortos — contratos que duran menos de 7 días
  PATRÓN 4: Nombres fantasma — empresas con palabras genéricas
  PATRÓN 5: Fantasmas empresariales — persona dueña de 50+ empresas

Output: RESULTADOS/hallazgos.json
        datos/procesados/personas_riesgo.csv  (para la webapp)
"""

import json
import pandas as pd
from pathlib import Path

# ── Rutas ──────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent.parent
PROCESADOS = BASE_DIR / "datos" / "procesados"
RESULTADOS = BASE_DIR / "RESULTADOS"
RESULTADOS.mkdir(parents=True, exist_ok=True)

# ── Umbrales (ajusta según el caso real) ──────────────────────────────────────
UMBRAL_LOTE          = 50    # empresas por día para considerar lote sospechoso
UMBRAL_MISMA_DIR     = 20    # empresas por dirección para considerar anómalo
UMBRAL_CICLO_CORTO   = 7     # días de duración de contrato
UMBRAL_FANTASMA      = 50    # empresas por persona

PALABRAS_FANTASMA = [
    "SERVICIOS", "CONSULTORIA", "DISTRIBUIDORA", "TRADING", "HOLDING",
    "CORPORATIVO", "GRUPO", "SOLUCIONES", "COMERCIALIZADORA", "INTEGRADORA",
    "CONSTRUCTORA", "DESARROLLADORA", "OPERACIONES", "MULTISERVICIOS", "ASESORIA"
]

# ── Carga de datos ─────────────────────────────────────────────────────────────

def cargar_datos() -> tuple[pd.DataFrame, pd.DataFrame]:
    emp  = pd.read_csv(PROCESADOS / "empresas_limpias.csv",  parse_dates=["fecha_constitucion"])
    cont = pd.read_csv(PROCESADOS / "contratos_limpios.csv", parse_dates=["fecha_inicio", "fecha_fin"])
    return emp, cont


# ── PATRÓN 1: Lotes ────────────────────────────────────────────────────────────

def detectar_lotes(emp: pd.DataFrame) -> list[dict]:
    """
    Agrupa empresas por fecha_constitucion.
    Marca como sospechoso si hay >= UMBRAL_LOTE empresas en un mismo día.
    """
    por_fecha = (
        emp.groupby("fecha_constitucion")
           .agg(
               total_empresas=("rfc", "count"),
               rfcs=("rfc", list),
               representantes=("representante_legal", lambda x: list(x.unique())),
               colonias=("colonia", lambda x: list(x.unique())),
           )
           .reset_index()
    )
    sospechosos = por_fecha[por_fecha["total_empresas"] >= UMBRAL_LOTE].copy()

    resultados = []
    for _, fila in sospechosos.iterrows():
        resultados.append({
            "fecha": fila["fecha_constitucion"].date().isoformat(),
            "total_empresas": int(fila["total_empresas"]),
            "representantes_unicos": fila["representantes"],
            "colonias": fila["colonias"],
            "rfcs_muestra": fila["rfcs"][:10],      # solo 10 como muestra
            "nivel_riesgo": "CRITICO" if fila["total_empresas"] >= 100 else "ALTO",
        })

    print(f"  Patrón 1 — Lotes sospechosos   : {len(resultados)} fechas detectadas")
    return resultados


# ── PATRÓN 2: Ubicaciones anómalas ────────────────────────────────────────────

def detectar_ubicaciones(emp: pd.DataFrame) -> list[dict]:
    """
    Agrupa por dirección_normalizada.
    Marca como sospechoso si hay >= UMBRAL_MISMA_DIR empresas.
    """
    por_dir = (
        emp.groupby("direccion_normalizada")
           .agg(
               total_empresas=("rfc", "count"),
               colonias=("colonia", lambda x: list(x.unique())),
               estados=("estado", lambda x: list(x.unique())),
               rfcs=("rfc", list),
               representantes=("representante_legal", lambda x: list(x.unique())),
           )
           .reset_index()
    )
    sospechosos = por_dir[por_dir["total_empresas"] >= UMBRAL_MISMA_DIR].copy()

    resultados = []
    for _, fila in sospechosos.iterrows():
        resultados.append({
            "direccion": fila["direccion_normalizada"],
            "total_empresas": int(fila["total_empresas"]),
            "colonias": fila["colonias"],
            "estados": fila["estados"],
            "representantes_unicos": fila["representantes"],
            "rfcs_muestra": fila["rfcs"][:10],
            "nivel_riesgo": "CRITICO" if fila["total_empresas"] >= 100 else "ALTO",
        })

    print(f"  Patrón 2 — Ubicaciones anómalas: {len(resultados)} direcciones detectadas")
    return resultados


# ── PATRÓN 3: Ciclos cortos ────────────────────────────────────────────────────

def detectar_ciclos_cortos(cont: pd.DataFrame) -> list[dict]:
    """
    Contratos con duración < UMBRAL_CICLO_CORTO días.
    Indica que el dinero entró y salió muy rápido (posible desvío).
    """
    sospechosos = cont[cont["dias_duracion"] < UMBRAL_CICLO_CORTO].copy()

    resultados = []
    for _, fila in sospechosos.iterrows():
        resultados.append({
            "contrato_id": fila["contrato_id"],
            "empresa": fila["nombre_empresa"],
            "rfc": fila["rfc_empresa"],
            "dependencia": fila["dependencia"],
            "monto": float(fila["monto"]),
            "fecha_inicio": fila["fecha_inicio"].date().isoformat(),
            "fecha_fin": fila["fecha_fin"].date().isoformat(),
            "dias": int(fila["dias_duracion"]),
            "nivel_riesgo": "CRITICO" if fila["dias_duracion"] <= 3 else "ALTO",
        })

    total_monto = sum(r["monto"] for r in resultados)
    print(f"  Patrón 3 — Ciclos cortos        : {len(resultados)} contratos  "
          f"(${total_monto:,.0f} MXN en riesgo)")
    return resultados


# ── PATRÓN 4: Nombres fantasma ────────────────────────────────────────────────

def detectar_nombres_fantasma(emp: pd.DataFrame) -> list[dict]:
    """
    Empresas cuyo nombre contiene palabras genéricas de fachada.
    """
    mascara = emp["nombre_empresa"].apply(
        lambda nombre: any(pal in nombre for pal in PALABRAS_FANTASMA)
    )
    sospechosos = emp[mascara].copy()

    def palabras_en_nombre(nombre: str) -> list[str]:
        return [p for p in PALABRAS_FANTASMA if p in nombre]

    resultados = []
    for _, fila in sospechosos.iterrows():
        resultados.append({
            "nombre_empresa": fila["nombre_empresa"],
            "rfc": fila["rfc"],
            "palabras_clave": palabras_en_nombre(fila["nombre_empresa"]),
            "representante": fila["representante_legal"],
            "fecha_constitucion": fila["fecha_constitucion"].date().isoformat(),
            "colonia": fila["colonia"],
            "estado": fila["estado"],
        })

    print(f"  Patrón 4 — Nombres fantasma     : {len(resultados)} empresas detectadas")
    return resultados


# ── PATRÓN 5: Fantasmas empresariales ─────────────────────────────────────────

def detectar_fantasmas_empresariales(emp: pd.DataFrame) -> list[dict]:
    """
    Personas físicas que aparecen como representante de >= UMBRAL_FANTASMA empresas.
    """
    por_persona = (
        emp.groupby(["representante_legal", "rfc_representante"])
           .agg(
               total_empresas=("rfc", "count"),
               rfcs_empresas=("rfc", list),
               nombres_empresas=("nombre_empresa", list),
               fechas=("fecha_constitucion", lambda x: sorted(str(d.date()) for d in x)),
               colonias=("colonia", lambda x: list(x.unique())),
           )
           .reset_index()
    )
    sospechosos = por_persona[por_persona["total_empresas"] >= UMBRAL_FANTASMA].copy()

    resultados = []
    for _, fila in sospechosos.iterrows():
        resultados.append({
            "nombre": fila["representante_legal"],
            "rfc": fila["rfc_representante"],
            "total_empresas": int(fila["total_empresas"]),
            "primera_empresa": fila["fechas"][0] if fila["fechas"] else None,
            "ultima_empresa":  fila["fechas"][-1] if fila["fechas"] else None,
            "colonias": fila["colonias"],
            "muestra_empresas": fila["nombres_empresas"][:5],
            "nivel_riesgo": "CRITICO" if fila["total_empresas"] >= 100 else "ALTO",
        })

    print(f"  Patrón 5 — Fantasmas empresar.  : {len(resultados)} personas detectadas")
    return resultados


# ── Guardar personas en riesgo (para la webapp) ───────────────────────────────

def exportar_personas_riesgo(hallazgos: dict) -> None:
    """
    Construye lista de personas en riesgo y la guarda en CSV
    para que la webapp pueda buscar por nombre o RFC.
    """
    personas = {}

    # Del patrón 5 (representantes con muchas empresas)
    for p in hallazgos["personas_fantasma"]:
        key = p["rfc"]
        personas[key] = {
            "nombre": p["nombre"],
            "rfc": p["rfc"],
            "total_empresas": p["total_empresas"],
            "nivel_riesgo": p["nivel_riesgo"],
            "colonias": "; ".join(p["colonias"]),
            "primera_empresa": p["primera_empresa"],
            "ultima_empresa":  p["ultima_empresa"],
            "patron": "Representante legal de múltiples empresas",
        }

    # Del patrón 1 (lotes): agregar representantes únicos
    for lote in hallazgos["lotes_sospechosos"]:
        for rep in lote["representantes_unicos"]:
            if rep not in personas:
                personas[rep] = {
                    "nombre": rep,
                    "rfc": "DESCONOCIDO",
                    "total_empresas": lote["total_empresas"],
                    "nivel_riesgo": lote["nivel_riesgo"],
                    "colonias": "; ".join(lote["colonias"]),
                    "primera_empresa": lote["fecha"],
                    "ultima_empresa": lote["fecha"],
                    "patron": f"Lote de empresas en {lote['fecha']}",
                }

    rows = list(personas.values())
    if rows:
        df = pd.DataFrame(rows)
        ruta = PROCESADOS / "personas_riesgo.csv"
        df.to_csv(ruta, index=False)
        print(f"\n  ✓ Personas en riesgo exportadas: {ruta.name}  ({len(rows)} personas)")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Paso 3: Detectando patrones de fraude...\n")

    emp, cont = cargar_datos()

    hallazgos = {
        "lotes_sospechosos":    detectar_lotes(emp),
        "ubicaciones_anomalas": detectar_ubicaciones(emp),
        "ciclos_cortos":        detectar_ciclos_cortos(cont),
        "nombres_fantasma":     detectar_nombres_fantasma(emp),
        "personas_fantasma":    detectar_fantasmas_empresariales(emp),
    }

    # Resumen ejecutivo
    hallazgos["resumen"] = {
        "total_lotes":          len(hallazgos["lotes_sospechosos"]),
        "total_ubicaciones":    len(hallazgos["ubicaciones_anomalas"]),
        "total_ciclos_cortos":  len(hallazgos["ciclos_cortos"]),
        "total_nombres_fantasma": len(hallazgos["nombres_fantasma"]),
        "total_personas_fantasma": len(hallazgos["personas_fantasma"]),
        "monto_en_riesgo": sum(c["monto"] for c in hallazgos["ciclos_cortos"]),
    }

    # Guardar JSON completo
    ruta_json = RESULTADOS / "hallazgos.json"
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(hallazgos, f, ensure_ascii=False, indent=2, default=str)

    print(f"\n  ✓ Hallazgos guardados en: {ruta_json.name}")

    # Exportar personas en riesgo para la webapp
    exportar_personas_riesgo(hallazgos)

    print("\n  RESUMEN:")
    r = hallazgos["resumen"]
    print(f"    Fechas con lotes sospechosos : {r['total_lotes']}")
    print(f"    Direcciones anómalas         : {r['total_ubicaciones']}")
    print(f"    Contratos ciclo corto        : {r['total_ciclos_cortos']}")
    print(f"    Empresas con nombre fantasma : {r['total_nombres_fantasma']}")
    print(f"    Personas con 50+ empresas    : {r['total_personas_fantasma']}")
    print(f"    Monto estimado en riesgo     : ${r['monto_en_riesgo']:,.0f} MXN")


if __name__ == "__main__":
    main()
