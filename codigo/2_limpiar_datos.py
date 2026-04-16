"""
Script 2 - Limpiar y Normalizar Datos
=======================================
Lee los CSV de datos/raw/ y produce una versión limpia en datos/procesados/.

Acciones:
  - Eliminar duplicados
  - Normalizar texto (mayúsculas, sin acentos en campos clave)
  - Normalizar RFC (mayúsculas, sin espacios)
  - Validar y parsear fechas
  - Agregar columna dirección_normalizada (para comparar direcciones)

Output: datos/procesados/empresas_limpias.csv
        datos/procesados/contratos_limpios.csv
"""

import re
import unicodedata
import pandas as pd
from pathlib import Path

# ── Rutas ──────────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent
RAW_DIR       = BASE_DIR / "datos" / "raw"
PROCESADOS    = BASE_DIR / "datos" / "procesados"
PROCESADOS.mkdir(parents=True, exist_ok=True)

# ── Helpers ────────────────────────────────────────────────────────────────────

def quitar_acentos(texto: str) -> str:
    """Convierte 'Ú' → 'U', 'ñ' → 'N', etc."""
    nfkd = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def normalizar_texto(serie: pd.Series) -> pd.Series:
    """Limpia una columna de texto: strip, upper, sin doble espacio."""
    return (
        serie.astype(str)
             .str.strip()
             .str.upper()
             .str.replace(r"\s+", " ", regex=True)
    )


def normalizar_rfc(serie: pd.Series) -> pd.Series:
    """RFC: mayúsculas, sin espacios ni guiones."""
    return (
        serie.astype(str)
             .str.strip()
             .str.upper()
             .str.replace(r"[\s\-]", "", regex=True)
    )


def normalizar_direccion(df: pd.DataFrame) -> pd.Series:
    """
    Crea una dirección normalizada uniendo calle + colonia + CP.
    Quita acentos y caracteres especiales para comparación exacta.
    """
    campos = df["calle"].fillna("") + " " + df["colonia"].fillna("") + " " + df["cp"].astype(str).fillna("")
    sin_acentos = campos.apply(quitar_acentos)
    return (
        sin_acentos
        .str.upper()
        .str.replace(r"[^A-Z0-9 ]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def parsear_fecha(serie: pd.Series) -> pd.Series:
    """Convierte columna de fecha a datetime, invalida valores incorrectos."""
    return pd.to_datetime(serie, errors="coerce")


# ── Limpieza de empresas ───────────────────────────────────────────────────────

def limpiar_empresas() -> pd.DataFrame:
    ruta = RAW_DIR / "empresas.csv"
    print(f"  Leyendo: {ruta.name}")

    df = pd.read_csv(ruta, dtype=str)
    n_original = len(df)

    # 1. Normalizar columnas de texto
    df["nombre_empresa"]      = normalizar_texto(df["nombre_empresa"])
    df["representante_legal"] = normalizar_texto(df["representante_legal"])
    df["colonia"]             = normalizar_texto(df["colonia"])
    df["estado"]              = normalizar_texto(df["estado"])
    df["calle"]               = normalizar_texto(df["calle"])

    # 2. Normalizar RFC
    df["rfc"]               = normalizar_rfc(df["rfc"])
    df["rfc_representante"] = normalizar_rfc(df["rfc_representante"])

    # 3. Parsear fecha
    df["fecha_constitucion"] = parsear_fecha(df["fecha_constitucion"])

    # 4. Dirección normalizada (para detectar duplicados por ubicación)
    df["direccion_normalizada"] = normalizar_direccion(df)

    # 5. Eliminar duplicados por RFC (una empresa = un RFC)
    antes_dup = len(df)
    df = df.drop_duplicates(subset=["rfc"])
    n_dup = antes_dup - len(df)

    # 6. Descartar filas con fecha inválida
    n_fecha_invalida = df["fecha_constitucion"].isna().sum()
    df = df.dropna(subset=["fecha_constitucion"])

    print(f"    Registros originales  : {n_original}")
    print(f"    Duplicados eliminados : {n_dup}")
    print(f"    Fechas inválidas      : {n_fecha_invalida}")
    print(f"    Registros finales     : {len(df)}")

    return df


# ── Limpieza de contratos ──────────────────────────────────────────────────────

def limpiar_contratos() -> pd.DataFrame:
    ruta = RAW_DIR / "contratos.csv"
    print(f"  Leyendo: {ruta.name}")

    df = pd.read_csv(ruta, dtype=str)
    n_original = len(df)

    # 1. Normalizar texto
    df["nombre_empresa"] = normalizar_texto(df["nombre_empresa"])
    df["dependencia"]    = normalizar_texto(df["dependencia"])
    df["concepto"]       = normalizar_texto(df["concepto"])

    # 2. Normalizar RFC
    df["rfc_empresa"] = normalizar_rfc(df["rfc_empresa"])

    # 3. Parsear fechas
    df["fecha_inicio"] = parsear_fecha(df["fecha_inicio"])
    df["fecha_fin"]    = parsear_fecha(df["fecha_fin"])

    # 4. Monto como número
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")

    # 5. Recalcular días de duración (fuente de verdad)
    df["dias_duracion"] = (df["fecha_fin"] - df["fecha_inicio"]).dt.days

    # 6. Eliminar duplicados por ID de contrato
    antes_dup = len(df)
    df = df.drop_duplicates(subset=["contrato_id"])
    n_dup = antes_dup - len(df)

    # 7. Descartar filas con fechas o montos inválidos
    df = df.dropna(subset=["fecha_inicio", "fecha_fin", "monto"])

    print(f"    Registros originales  : {n_original}")
    print(f"    Duplicados eliminados : {n_dup}")
    print(f"    Registros finales     : {len(df)}")

    return df


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Paso 2: Limpiando y normalizando datos...\n")

    empresas  = limpiar_empresas()
    contratos = limpiar_contratos()

    # Guardar con fechas como string ISO para compatibilidad
    emp_ruta  = PROCESADOS / "empresas_limpias.csv"
    cont_ruta = PROCESADOS / "contratos_limpios.csv"

    empresas.to_csv(emp_ruta,  index=False, date_format="%Y-%m-%d")
    contratos.to_csv(cont_ruta, index=False, date_format="%Y-%m-%d")

    print(f"\n  ✓ {emp_ruta.name}")
    print(f"  ✓ {cont_ruta.name}")
    print(f"\n  Datos listos en: {PROCESADOS}")


if __name__ == "__main__":
    main()
