# Guía Rápida — Transparencia MX

## Requisitos

- Python 3.10 o superior
- pip

## Instalación

```bash
git clone https://github.com/tu-usuario/transparencia-mx.git
cd transparencia-mx
pip install -r codigo/requirements.txt
```

## Ejecutar el pipeline completo

```bash
cd codigo
bash run_all.sh
```

O paso a paso:

```bash
cd codigo
python 1_descargar_datos.py   # Genera datos en datos/raw/
python 2_limpiar_datos.py     # Limpia → datos/procesados/
python 3_detectar_fraude.py   # Detecta → RESULTADOS/hallazgos.json
python 4_generar_reportes.py  # Gráficos → RESULTADOS/graficos/ + reporte.html
```

## Ver la webapp

```bash
# Opción A — abrir directamente (sin servidor)
start app/index.html          # Windows
open app/index.html           # macOS
xdg-open app/index.html       # Linux

# Opción B — con servidor local (recomendado)
cd app
python -m http.server 8080
# Abrir: http://localhost:8080
```

## Actualizar datos de la webapp

Después de correr los scripts, copia los datos relevantes de
`RESULTADOS/hallazgos.json` a `app/datos.json` para que la webapp
muestre los resultados reales del análisis.

## Estructura de resultados

```
RESULTADOS/
├── hallazgos.json          ← Todos los patrones detectados
├── reporte.html            ← Reporte visual (abrir en navegador)
└── graficos/
    ├── 1_lotes_por_fecha.png
    ├── 2_mapa_calor_colonias.png
    ├── 3_montos_ciclos_cortos.png
    └── 4_red_personas_empresas.png
```

## Preguntas frecuentes

**¿Por qué los datos son de ejemplo?**  
Las APIs gubernamentales no tienen endpoints públicos estables.
Los scripts generan datos sintéticos realistas para demostración.
Puedes reemplazar `datos/raw/empresas.csv` con datos reales descargados
manualmente de Compranet o del portal datos.gob.mx.

**¿Puedo usar esto en otro estado?**  
Sí. Modifica las listas `COLONIAS_RIESGO` en `1_descargar_datos.py`
y ajusta los umbrales en `3_detectar_fraude.py` según el contexto local.

**¿Cómo contribuyo?**  
Abre un issue o pull request en GitHub. Ver metodología en `docs/METODOLOGIA.md`.
