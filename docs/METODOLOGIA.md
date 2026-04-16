# Metodología de Detección de Fraude

## Fundamento

Este proyecto detecta **indicadores estadísticos de fraude corporativo**, no pruebas legales.
Los patrones identificados requieren investigación adicional para confirmar irregularidades.

---

## Patrón 1 — Lotes de empresas por fecha

**Qué detecta:** 50 o más empresas constituidas exactamente el mismo día.

**Por qué es sospechoso:**  
Constituir una empresa requiere tiempo, documentación e intervención notarial.
Que decenas de empresas aparezcan el mismo día sugiere registro masivo y automatizado,
típico de redes de fraude coordinado.

**Umbral:** ≥ 50 empresas/día → ALTO | ≥ 100 empresas/día → CRÍTICO

---

## Patrón 2 — Concentración geográfica

**Qué detecta:** 20 o más empresas registradas en la misma dirección.

**Por qué es sospechoso:**  
Un domicilio fiscal no puede albergar físicamente decenas de empresas activas.
Cuando esto ocurre en zonas de alta marginación (colonias pobres), es indicador
de que personas vulnerables prestaron su nombre o fueron víctimas de robo de identidad.

**Umbral:** ≥ 20 empresas/dirección → ALTO | ≥ 100 empresas/dirección → CRÍTICO

---

## Patrón 3 — Ciclos cortos de contratos

**Qué detecta:** Contratos gubernamentales con duración menor a 7 días.

**Por qué es sospechoso:**  
Un contrato de obra, suministro o servicio legítimo requiere tiempo de ejecución.
Contratos que "cierran" en 1-6 días sugieren que el dinero fue liberado sin entrega
real del bien o servicio: el dinero entra a la empresa y sale inmediatamente.

**Umbral:** < 7 días → ALTO | ≤ 3 días → CRÍTICO

---

## Patrón 4 — Nombres genéricos

**Qué detecta:** Empresas cuyos nombres contienen palabras típicas de empresas fachada.

**Palabras clave monitoreadas:**
`Servicios`, `Consultoría`, `Distribuidora`, `Trading`, `Holding`,
`Corporativo`, `Soluciones`, `Comercializadora`, `Integradora`, `Constructora`

**Por qué es sospechoso:**  
Las empresas fantasma usan nombres vagos que parecen abarcar cualquier actividad,
lo que dificulta verificar si realmente prestaron el servicio contratado.

**Nota:** Este patrón por sí solo no es concluyente; se usa en combinación con otros.

---

## Patrón 5 — Fantasmas empresariales

**Qué detecta:** Personas físicas que aparecen como representantes legales de 50+ empresas.

**Por qué es sospechoso:**  
Una persona no puede dirigir operacionalmente 50 empresas simultáneas.
Cuando una sola persona aparece en decenas de empresas, especialmente si esa persona
vive en zonas de alta marginación, es probable que su identidad haya sido robada
o que haya "prestado" su nombre a cambio de una pequeña compensación.

**Umbral:** ≥ 50 empresas/persona → ALTO | ≥ 100 empresas/persona → CRÍTICO

---

## Limitaciones importantes

1. **Datos sintéticos:** La versión actual usa datos de ejemplo. Para análisis real,
   ejecutar los scripts con datos descargados de Compranet y registros públicos.

2. **Indicadores, no pruebas:** Los patrones detectados son señales estadísticas.
   La confirmación de fraude requiere investigación periodística o legal.

3. **Cobertura parcial:** El análisis cubre solo los datos disponibles públicamente.
   Hay esquemas de fraude que no dejan huella en estas fuentes.

4. **Actualización de datos:** Los registros públicos no se actualizan en tiempo real.
   Ejecutar los scripts periódicamente para mantener la base actualizada.

---

## Fuentes de datos utilizadas

| Fuente | Contenido | URL |
|--------|-----------|-----|
| Compranet | Contratos públicos federales | compranet.hacienda.gob.mx |
| SAT | RFC y situación fiscal | sat.gob.mx |
| datos.gob.mx | Portal de datos abiertos | datos.gob.mx |
| INEGI | Estadísticas empresariales | inegi.org.mx |

---

## Reproducibilidad

Todos los scripts están diseñados para ser ejecutados en secuencia:

```bash
python 1_descargar_datos.py   # genera datos (sintéticos o reales)
python 2_limpiar_datos.py     # normaliza y limpia
python 3_detectar_fraude.py   # aplica los 5 patrones
python 4_generar_reportes.py  # produce gráficos y HTML
```

Los resultados se guardan en `RESULTADOS/hallazgos.json` con estructura documentada
para que cualquier investigador pueda verificar y replicar el análisis.
