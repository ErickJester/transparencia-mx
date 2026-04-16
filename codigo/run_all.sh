#!/bin/bash
# Ejecuta el pipeline completo de análisis de fraude
set -e

echo "================================================"
echo "  TRANSPARENCIA MX - Pipeline de Análisis"
echo "================================================"

echo ""
echo "[1/4] Descargando / generando datos..."
python 1_descargar_datos.py

echo ""
echo "[2/4] Limpiando y normalizando datos..."
python 2_limpiar_datos.py

echo ""
echo "[3/4] Detectando patrones de fraude..."
python 3_detectar_fraude.py

echo ""
echo "[4/4] Generando reportes y gráficos..."
python 4_generar_reportes.py

echo ""
echo "================================================"
echo "  COMPLETADO. Revisa RESULTADOS/"
echo "================================================"
