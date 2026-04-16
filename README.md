# Transparencia MX 🔍
### Detector de Fraude Corporativo e Identidad

---

## El Problema

En México, personas pobres tienen sus identidades robadas para crear empresas fantasma que reciben dinero público del gobierno. Estos recursos son desviados o se quedan con funcionarios corruptos, mientras los ciudadanos no saben que sus nombres fueron usados fraudulentamente.

**Caso real:** La "Señora de las Hilamas" (Guanajuato, 2026) vive en precarias condiciones en una casa de lámina y madera. Sin saberlo, su identidad fue usada para constituir múltiples empresas que recibieron subsidios estatales.

---

## La Solución

Transparencia MX es un proyecto de código abierto que:

- ✅ Analiza datos públicos (SAT, Compranet, registros de empresas)
- ✅ Detecta patrones anómalos que indican fraude corporativo
- ✅ Permite a ciudadanos consultar si hay empresas fraudulentas a su nombre
- ✅ Genera reportes detallados para periodistas e investigadores
- ✅ Publica hallazgos para presión ciudadana y transparencia

---

## Cómo funciona

### 1. Análisis de datos (Scripts Python)

- Descarga datos públicos de fuentes gubernamentales
- Limpia y normaliza información
- Detecta 5 patrones principales de fraude:
  - Lotes de empresas creadas el mismo día
  - Múltiples empresas en la misma dirección (zonas pobres)
  - Ciclos cortos de dinero (entrada y salida en menos de 7 días)
  - Nombres genéricos típicos de empresas fantasma
  - Personas que aparecen como dueñas de 50+ empresas

### 2. Webapp de búsqueda

- Ciudadano ingresa: nombre + RFC
- Sistema consulta base de datos de fraudes
- Muestra alertas y recomendaciones de denuncia

### 3. Repositorio público

- Código abierto y verificable
- Datos descargables
- Metodología documentada

---

## Características

- 🔓 **100% código abierto** — Verifica el análisis
- 📊 **Datos públicos** — Usa fuentes gubernamentales
- 🎯 **Específico** — Análisis para Cuautitlán, CDMX y Estado de México
- ⚡ **Reproducible** — Otros pueden replicar en su estado
- 📱 **Accesible** — Webapp móvil-friendly
- 🚨 **Accionable** — Guías de denuncia integradas

---

## Uso rápido

```bash
git clone https://github.com/[tu-usuario]/transparencia-mx.git
cd transparencia-mx
pip install -r codigo/requirements.txt
bash codigo/run_all.sh
open app/index.html
```

---

## Estructura

```
transparencia-mx/
├── codigo/              # Scripts Python de análisis
├── datos/               # Datos públicos descargados
├── app/                 # Webapp de búsqueda ciudadana
├── RESULTADOS/          # Hallazgos y gráficos
└── docs/                # Documentación
```

---

## Patrones de fraude detectados

### Patrón 1: Lotes sospechosos
> 50+ empresas constituidas el **MISMO DÍA**

| Indicador | Imposible legalmente |
|-----------|---------------------|
| Riesgo    | RED COORDINADA DE FRAUDE |

### Patrón 2: Ubicaciones anómalas
> 20–100+ empresas en **LA MISMA DIRECCIÓN**

| Indicador | Espacialmente imposible |
|-----------|------------------------|
| Riesgo    | Oficinas fantasma en zonas pobres |

### Patrón 3: Ciclos cortos
> Dinero que entra y sale en **menos de 7 DÍAS**

| Indicador | Ciclo de lavado |
|-----------|----------------|
| Riesgo    | Desvío de recursos públicos |

### Patrón 4: Nombres genéricos
> "Servicios", "Consultoría", "Distribuidora", "Trading"

| Indicador | Fachadas típicas |
|-----------|-----------------|
| Riesgo    | Empresa fantasma obvia |

### Patrón 5: Fantasmas empresariales
> 1 persona = dueña de **50+ EMPRESAS**

| Indicador | Humanamente imposible |
|-----------|-----------------------|
| Riesgo    | Identidad robada sistemáticamente |

---

## Datos utilizados

- **SAT** — Contribuyentes registrados
- **Compranet** — Contratos públicos del gobierno
- **INEGI** — Estadísticas de constituciones
- **Registros públicos** — Empresas constituidas
- **Datos municipales** — Presupuestos y asignaciones

Todos públicos y descargables legalmente.

---

## Para periodistas

¿Investigando fraude corporativo?

1. Descarga el repositorio
2. Ejecuta los scripts en tu región
3. Revisa `RESULTADOS/hallazgos.json`
4. Cruza con registros de funcionarios
5. Publica tu investigación

**Incluye:** Metodología, código fuente, y enlace a este repo para verificación.

---

## Para desarrolladores

Contribuciones bienvenidas:

- Mejorar algoritmos de detección
- Agregar nuevas fuentes de datos
- Expandir a otros estados
- Optimizar webapp
- Traducir documentación

---

## Para ciudadanos

Si sospechas que tu identidad fue robada:

1. **Consulta la webapp:** Busca tu nombre + RFC
2. **Realiza denuncia:**
   - Fiscalía General de la República
   - Procuraduría Federal del Consumidor (PROFECO)
   - ONG anti-corrupción local
3. **Comparte:** Ayuda a difundir para que otros se protejan

Guía completa en [docs/COMO_DENUNCIAR.md](docs/COMO_DENUNCIAR.md)

---

## Limitaciones

> **Advertencia:** Este proyecto utiliza **datos públicos** disponibles

- No tiene acceso a bases de datos gubernamentales privadas
- Los patrones detectados son indicadores, no pruebas legales
- Requiere investigación adicional para confirmar fraude
- Diseñado para alertar y generar presión, no para acción legal directa

---

## Roadmap

- [x] Versión 1.0 — CDMX + Estado de México
- [ ] Integración con APIs de órganos de control
- [ ] Análisis de redes sociales de implicados
- [ ] Geolocalización interactiva
- [ ] Histórico de 10 años
- [ ] Expansión a otros estados

---

## Licencia

MIT License — Úsalo libremente, mantén créditos

---

## Agradecimientos

- Periodistas investigadores que destapan fraude
- ONG anti-corrupción
- Ciudadanía vigilante
- Comunidad de código abierto

---

> Transparencia es el primer paso hacia la justicia.

**¿Listo para empezar?** → [GUIA_RAPIDA.md](GUIA_RAPIDA.md)
