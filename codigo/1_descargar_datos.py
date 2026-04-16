"""
Script 1 - Descargar / Generar Datos
=====================================
Intenta obtener datos públicos de:
  - Compranet (contratos gubernamentales)
  - SAT (contribuyentes)
  - Registro de empresas

Si las APIs no están disponibles, genera datos de ejemplo
REALISTAS que simulan los patrones de fraude documentados.

Output: archivos CSV en datos/raw/
"""

import os
import random
import csv
import json
import datetime
import requests
from pathlib import Path

# ── Rutas ──────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR  = BASE_DIR / "datos" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# ── Semilla para reproducibilidad ─────────────────────────────────────────────
random.seed(42)

# ── Catálogos realistas ────────────────────────────────────────────────────────
PREFIJOS_FANTASMA = [
    "Servicios", "Consultoría", "Distribuidora", "Trading", "Holding",
    "Corporativo", "Grupo", "Soluciones", "Comercializadora", "Integradora",
    "Constructora", "Desarrolladora", "Operaciones", "Multiservicios", "Asesoría"
]

SUFIJOS_FANTASMA = [
    "del Norte", "Nacional", "Integral", "Profesional", "Express",
    "Global", "MX", "de México", "SA de CV", "SAPI de CV",
    "del Valle", "Metropolitana", "Plus", "Capital", "Premier"
]

NOMBRES_PERSONA = [
    "María Guadalupe Torres Hernández",
    "José Antonio López Ramírez",
    "Rosa Elvira Martínez Sánchez",
    "Pedro Alejandro García Cruz",
    "Ana Luisa Flores Mendoza",
    "Francisco Javier Reyes Gutiérrez",
    "Verónica Esperanza Jiménez Morales",
    "Roberto Carlos Vázquez Ruiz",
    "Carmen Dolores Castillo Peña",
    "Miguel Ángel Hernández Díaz",
    "Guadalupe Concepción Moreno Luna",
    "Ernesto Fidel Soto Ávila",
    "Patricia Elena Ramos Domínguez",
    "Jesús Manuel Ortega Vargas",
    "Claudia Berenice Mendoza Aguilar",
    # Posibles víctimas de robo de identidad (nombres comunes en zonas vulnerables)
    "Juana Esperanza Hilama López",
    "Concepción Refugio Vázquez Téllez",
    "Maximino Aurelio Zúñiga Pérez",
    "Dolores Amparo Cervantes Rosas",
    "Félix Edmundo Trejo Sandoval",
]

COLONIAS_RIESGO = [
    ("Cuautitlán", "Estado de México", "54800"),
    ("Cuautitlán Izcalli", "Estado de México", "54700"),
    ("Ecatepec de Morelos", "Estado de México", "55000"),
    ("Nezahualcóyotl", "Estado de México", "57000"),
    ("Chimalhuacán", "Estado de México", "56330"),
    ("Iztapalapa", "CDMX", "09010"),
    ("Gustavo A. Madero", "CDMX", "07010"),
    ("Venustiano Carranza", "CDMX", "15010"),
    ("Tláhuac", "CDMX", "13000"),
    ("Xochimilco", "CDMX", "16000"),
]

CALLES_GENERICAS = [
    "Av. Hidalgo", "Calle Juárez", "Blvd. Morelos", "Privada Allende",
    "Av. Insurgentes Norte", "Calle 5 de Mayo", "Av. de los Maestros",
    "Calle Benito Juárez", "Av. Revolución", "Calle Emiliano Zapata"
]

# ── Generadores ────────────────────────────────────────────────────────────────

def generar_rfc_empresa(nombre: str, fecha: datetime.date) -> str:
    """Genera un RFC simulado para una empresa."""
    iniciales = "".join(w[0] for w in nombre.split()[:3]).upper()[:3]
    fecha_str = fecha.strftime("%y%m%d")
    sufijo = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=3))
    return f"{iniciales}{fecha_str}{sufijo}"

def generar_rfc_persona(nombre: str) -> str:
    """Genera un RFC simulado para una persona física."""
    partes = nombre.split()
    base = (partes[-2][:2] + partes[-1][0] + partes[0][0]).upper()
    fecha = datetime.date(
        random.randint(1950, 1990),
        random.randint(1, 12),
        random.randint(1, 28)
    )
    fecha_str = fecha.strftime("%y%m%d")
    sufijo = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=2))
    return f"{base}{fecha_str}{sufijo}"

def nombre_empresa_fantasma() -> str:
    return f"{random.choice(PREFIJOS_FANTASMA)} {random.choice(SUFIJOS_FANTASMA)}"

def generar_empresas(n: int = 500) -> list[dict]:
    """
    Genera el catálogo principal de empresas.

    Incluye intencionalmente:
    - Lotes constituidos el mismo día
    - Múltiples empresas en la misma dirección
    - Representantes con muchas empresas
    """
    empresas = []

    # --- Bloque fraudulento 1: 80 empresas constituidas el mismo día --------
    fecha_lote_1 = datetime.date(2023, 3, 15)
    for _ in range(80):
        nombre = nombre_empresa_fantasma()
        col = random.choice(COLONIAS_RIESGO[:3])       # zonas pobres
        calle = "Av. Hidalgo 24"                        # misma dirección
        rep = "José Antonio López Ramírez"              # mismo representante
        empresas.append({
            "nombre_empresa": nombre,
            "rfc": generar_rfc_empresa(nombre, fecha_lote_1),
            "fecha_constitucion": fecha_lote_1.isoformat(),
            "representante_legal": rep,
            "rfc_representante": generar_rfc_persona(rep),
            "calle": calle,
            "colonia": col[0],
            "estado": col[1],
            "cp": col[2],
        })

    # --- Bloque fraudulento 2: 60 empresas constituidas otro mismo día ------
    fecha_lote_2 = datetime.date(2023, 7, 22)
    for _ in range(60):
        nombre = nombre_empresa_fantasma()
        col = random.choice(COLONIAS_RIESGO[3:6])
        calle = "Calle Juárez 100 Int. 3"
        rep = "Juana Esperanza Hilama López"            # posible víctima
        empresas.append({
            "nombre_empresa": nombre,
            "rfc": generar_rfc_empresa(nombre, fecha_lote_2),
            "fecha_constitucion": fecha_lote_2.isoformat(),
            "representante_legal": rep,
            "rfc_representante": generar_rfc_persona(rep),
            "calle": calle,
            "colonia": col[0],
            "estado": col[1],
            "cp": col[2],
        })

    # --- Bloque fraudulento 3: 100 empresas en LA MISMA dirección -----------
    for _ in range(100):
        nombre = nombre_empresa_fantasma()
        col = COLONIAS_RIESGO[0]
        calle = "Blvd. Morelos 555"                     # dirección masificada
        fecha = datetime.date(2022, random.randint(1, 12), random.randint(1, 28))
        rep = random.choice(NOMBRES_PERSONA[5:10])
        empresas.append({
            "nombre_empresa": nombre,
            "rfc": generar_rfc_empresa(nombre, fecha),
            "fecha_constitucion": fecha.isoformat(),
            "representante_legal": rep,
            "rfc_representante": generar_rfc_persona(rep),
            "calle": calle,
            "colonia": col[0],
            "estado": col[1],
            "cp": col[2],
        })

    # --- Empresas normales para dar contexto --------------------------------
    while len(empresas) < n:
        nombre = nombre_empresa_fantasma()
        col = random.choice(COLONIAS_RIESGO)
        calle = f"{random.choice(CALLES_GENERICAS)} {random.randint(1, 999)}"
        fecha = datetime.date(
            random.randint(2018, 2024),
            random.randint(1, 12),
            random.randint(1, 28)
        )
        rep = random.choice(NOMBRES_PERSONA)
        empresas.append({
            "nombre_empresa": nombre,
            "rfc": generar_rfc_empresa(nombre, fecha),
            "fecha_constitucion": fecha.isoformat(),
            "representante_legal": rep,
            "rfc_representante": generar_rfc_persona(rep),
            "calle": calle,
            "colonia": col[0],
            "estado": col[1],
            "cp": col[2],
        })

    return empresas


def generar_contratos(empresas: list[dict], n: int = 300) -> list[dict]:
    """
    Genera contratos gubernamentales (tipo Compranet).

    Incluye contratos con ciclos cortos (dinero que entra y sale en <7 días).
    """
    contratos = []
    dependencias = [
        "SEDESOL", "IMSS", "ISSSTE", "SEP", "SEMARNAT",
        "SEDATU", "SCT", "CONAGUA", "PEMEX", "CFE"
    ]
    conceptos = [
        "Servicios de consultoría",
        "Suministro de materiales de oficina",
        "Obra pública — pavimentación",
        "Servicios de limpieza",
        "Mantenimiento de equipo de cómputo",
        "Distribución de víveres",
        "Asesoría técnica especializada",
        "Servicios profesionales",
    ]

    # --- Contratos con ciclos cortos (sospechosos) ---------------------------
    empresas_fraude = [e for e in empresas if e["colonia"] in ["Cuautitlán", "Ecatepec de Morelos"]]
    for emp in empresas_fraude[:60]:
        fecha_inicio = datetime.date(
            random.randint(2021, 2024),
            random.randint(1, 12),
            random.randint(1, 25)
        )
        # Ciclo corto: fin entre 1 y 6 días después
        dias = random.randint(1, 6)
        fecha_fin = fecha_inicio + datetime.timedelta(days=dias)
        monto = random.randint(500_000, 10_000_000)
        contratos.append({
            "contrato_id": f"COMP-{random.randint(10000,99999)}",
            "rfc_empresa": emp["rfc"],
            "nombre_empresa": emp["nombre_empresa"],
            "dependencia": random.choice(dependencias),
            "concepto": random.choice(conceptos),
            "monto": monto,
            "fecha_inicio": fecha_inicio.isoformat(),
            "fecha_fin": fecha_fin.isoformat(),
            "dias_duracion": dias,
        })

    # --- Contratos normales --------------------------------------------------
    while len(contratos) < n:
        emp = random.choice(empresas)
        fecha_inicio = datetime.date(
            random.randint(2020, 2024),
            random.randint(1, 12),
            random.randint(1, 25)
        )
        dias = random.randint(30, 365)
        fecha_fin = fecha_inicio + datetime.timedelta(days=dias)
        monto = random.randint(100_000, 50_000_000)
        contratos.append({
            "contrato_id": f"COMP-{random.randint(10000,99999)}",
            "rfc_empresa": emp["rfc"],
            "nombre_empresa": emp["nombre_empresa"],
            "dependencia": random.choice(dependencias),
            "concepto": random.choice(conceptos),
            "monto": monto,
            "fecha_inicio": fecha_inicio.isoformat(),
            "fecha_fin": fecha_fin.isoformat(),
            "dias_duracion": dias,
        })

    return contratos


def guardar_csv(datos: list[dict], ruta: Path) -> None:
    if not datos:
        return
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=datos[0].keys())
        writer.writeheader()
        writer.writerows(datos)
    print(f"  ✓ Guardado: {ruta.name}  ({len(datos)} registros)")


# ── Intentar descargar datos reales de Compranet ──────────────────────────────

def intentar_descarga_compranet() -> bool:
    """
    Intenta descargar datos del portal de Compranet.
    Retorna True si tuvo éxito, False si hay que usar datos sintéticos.

    Nota: Compranet ofrece datos en:
    https://compranet.hacienda.gob.mx/esop/toolkit/opportunity/opportunityDetail.do
    pero no tiene una API REST pública estable, por lo que en la mayoría
    de los casos esta función retornará False y usaremos datos sintéticos.
    """
    try:
        url = "https://datos.gob.mx/busca/api/3/action/package_search?q=compranet&rows=1"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            print("  ℹ️  Portal datos.gob.mx accesible — descarga manual recomendada.")
            print("     URL: https://datos.gob.mx/busca/dataset?q=compranet")
        return False   # sin API directa, usamos sintéticos
    except Exception:
        return False


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Paso 1: Generando datos de ejemplo realistas...")

    intentar_descarga_compranet()

    empresas  = generar_empresas(500)
    contratos = generar_contratos(empresas, 300)

    guardar_csv(empresas,  RAW_DIR / "empresas.csv")
    guardar_csv(contratos, RAW_DIR / "contratos.csv")

    # Metadatos de la generación
    meta = {
        "generado_en": datetime.datetime.now().isoformat(),
        "total_empresas": len(empresas),
        "total_contratos": len(contratos),
        "nota": "Datos sintéticos para demostración. Patrones de fraude incrustados.",
        "patrones_incluidos": [
            "Lote 1: 80 empresas en 2023-03-15, mismo representante, misma dirección",
            "Lote 2: 60 empresas en 2023-07-22, posible víctima de robo de identidad",
            "100 empresas en Blvd. Morelos 555, múltiples representantes",
            "60 contratos con ciclos de 1-6 días (desvío rápido)",
        ]
    }
    with open(RAW_DIR / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"\n  Datos guardados en: {RAW_DIR}")
    print("  Archivos generados:")
    print("    - empresas.csv")
    print("    - contratos.csv")
    print("    - metadata.json")


if __name__ == "__main__":
    main()
