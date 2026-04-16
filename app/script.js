/**
 * Transparencia MX — Lógica de búsqueda ciudadana
 *
 * Carga datos.json, normaliza el input del usuario y busca
 * coincidencias por nombre o RFC en la base de fraudes detectados.
 */

let BASE_DATOS = null;   // se carga al inicio

// ── Cargar datos ──────────────────────────────────────────────────────────────
async function cargarDatos() {
  try {
    const resp = await fetch("datos.json");
    BASE_DATOS = await resp.json();
    actualizarEstadisticas();
  } catch (err) {
    console.warn("No se pudo cargar datos.json:", err);
    BASE_DATOS = { personas: [] };
  }
}

// ── Normalizar texto para comparación ─────────────────────────────────────────
function normalizar(texto) {
  return texto
    .toUpperCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")   // quita acentos
    .replace(/[^A-Z0-9 ]/g, "")        // solo alfanumérico
    .trim()
    .replace(/\s+/g, " ");
}

// ── Búsqueda principal ────────────────────────────────────────────────────────
function buscar() {
  const nombre = document.getElementById("inp-nombre").value.trim();
  const rfc    = document.getElementById("inp-rfc").value.trim();

  if (!nombre && !rfc) {
    alert("Por favor ingresa al menos tu nombre o RFC.");
    return;
  }

  if (!BASE_DATOS) {
    alert("Los datos aún se están cargando. Intenta en un momento.");
    return;
  }

  // Mostrar spinner brevemente para simular "búsqueda"
  const spinner = document.getElementById("spinner");
  const btn = document.getElementById("btn-buscar");
  spinner.style.display = "block";
  btn.disabled = true;

  setTimeout(() => {
    spinner.style.display = "none";
    btn.disabled = false;
    const resultado = encontrarPersona(nombre, rfc);
    mostrarResultado(resultado);
  }, 600);
}

// ── Algoritmo de matching ─────────────────────────────────────────────────────
function encontrarPersona(nombre, rfc) {
  const normNombre = normalizar(nombre);
  const normRFC    = normalizar(rfc);

  for (const persona of BASE_DATOS.personas) {
    const dbNombre = normalizar(persona.nombre);
    const dbRFC    = normalizar(persona.rfc);

    // Coincidencia exacta de RFC
    if (normRFC && normRFC.length >= 10 && dbRFC === normRFC) {
      return persona;
    }

    // Nombre completo: todas las palabras del input aparecen en el registro
    if (normNombre.length >= 4) {
      const palabrasInput = normNombre.split(" ").filter(p => p.length > 2);
      const coinciden = palabrasInput.filter(p => dbNombre.includes(p));
      if (palabrasInput.length >= 2 && coinciden.length >= palabrasInput.length) {
        return persona;
      }
    }
  }

  return null;
}

// ── Renderizar resultados ──────────────────────────────────────────────────────
function mostrarResultado(persona) {
  const contenedor = document.getElementById("resultado");
  contenedor.style.display = "block";
  contenedor.scrollIntoView({ behavior: "smooth", block: "start" });

  if (!persona) {
    contenedor.innerHTML = htmlSeguro();
    return;
  }

  contenedor.innerHTML = htmlAlerta(persona);
}

function htmlSeguro() {
  return `
    <div class="resultado-seguro">
      <div class="icono">✅</div>
      <h3>Tu identidad parece estar segura</h3>
      <p>No encontramos coincidencias en nuestra base de datos de fraudes detectados.</p>
      <p style="margin-top:.8rem">
        <strong style="color:#aaa">¿Quieres mayor certeza?</strong><br>
        Consulta también en el SAT (<a href="https://www.sat.gob.mx" target="_blank" style="color:#00bcd4">sat.gob.mx</a>)
        y verifica que no haya empresas activas a tu nombre.
      </p>
      <p style="margin-top:.8rem;font-size:.8rem;color:#555">
        Esta herramienta usa datos de demostración.
        Ejecuta los scripts de análisis para obtener datos reales.
      </p>
    </div>`;
}

function htmlAlerta(p) {
  const nivelClass = p.nivel_riesgo === "CRITICO" ? "critico" : "alto";
  const nivelEmoji = p.nivel_riesgo === "CRITICO" ? "🚨" : "⚠️";

  const empresasHTML = (p.empresas_muestra || [])
    .map(e => `<li>${e}</li>`)
    .join("");

  const dependenciasHTML = (p.dependencias_involucradas || [])
    .join(", ");

  const monto = p.monto_estimado
    ? `$${(p.monto_estimado / 1_000_000).toFixed(1)}M MXN`
    : "Sin datos";

  return `
    <div class="resultado-alerta">
      <div class="alerta-header">
        <div class="icono">${nivelEmoji}</div>
        <div>
          <h3>ALERTA: Se encontraron coincidencias</h3>
          <p>Tu nombre o RFC aparece en registros de posible fraude corporativo</p>
        </div>
      </div>

      <span class="badge ${nivelClass}">RIESGO ${p.nivel_riesgo}</span>

      <div class="detalle-grid">
        <div class="detalle-item">
          <div class="etiqueta">Empresas detectadas</div>
          <div class="valor">${p.total_empresas}</div>
        </div>
        <div class="detalle-item">
          <div class="etiqueta">Monto estimado</div>
          <div class="valor">${monto}</div>
        </div>
        <div class="detalle-item">
          <div class="etiqueta">Primera empresa</div>
          <div class="valor">${p.primera_empresa || "—"}</div>
        </div>
        <div class="detalle-item">
          <div class="etiqueta">Última empresa</div>
          <div class="valor">${p.ultima_empresa || "—"}</div>
        </div>
        <div class="detalle-item">
          <div class="etiqueta">Colonias registradas</div>
          <div class="valor" style="font-size:.8rem">${p.colonias || "—"}</div>
        </div>
        <div class="detalle-item">
          <div class="etiqueta">Dependencias involucradas</div>
          <div class="valor" style="font-size:.8rem">${dependenciasHTML || "—"}</div>
        </div>
      </div>

      <div class="patron-box">
        ⚡ Patrón detectado: ${p.patron}
      </div>

      <div class="empresas-lista">
        <h4>Muestra de empresas a tu nombre</h4>
        <ul>${empresasHTML}</ul>
      </div>

      <button class="btn-denunciar" onclick="abrirModal()">
        🚨 Iniciar proceso de denuncia
      </button>
    </div>`;
}

// ── Estadísticas en header ─────────────────────────────────────────────────────
function actualizarEstadisticas() {
  if (!BASE_DATOS) return;

  const total     = BASE_DATOS.personas.length;
  const criticos  = BASE_DATOS.personas.filter(p => p.nivel_riesgo === "CRITICO").length;
  const montoTotal = BASE_DATOS.personas.reduce((s, p) => s + (p.monto_estimado || 0), 0);

  const el = (id) => document.getElementById(id);
  if (el("stat-personas"))  el("stat-personas").textContent  = total;
  if (el("stat-criticos"))  el("stat-criticos").textContent  = criticos;
  if (el("stat-monto"))     el("stat-monto").textContent     = `$${(montoTotal / 1e6).toFixed(0)}M`;
}

// ── Modal de denuncia ──────────────────────────────────────────────────────────
function abrirModal()  { document.getElementById("modal").classList.add("visible"); }
function cerrarModal() { document.getElementById("modal").classList.remove("visible"); }

// Cerrar modal al hacer clic fuera
document.addEventListener("click", (e) => {
  const modal = document.getElementById("modal");
  if (e.target === modal) cerrarModal();
});

// Buscar con Enter en los inputs
document.addEventListener("DOMContentLoaded", () => {
  cargarDatos();

  ["inp-nombre", "inp-rfc"].forEach(id => {
    document.getElementById(id)?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") buscar();
    });
  });
});
