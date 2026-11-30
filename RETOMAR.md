# Cómo retomar

## 1. Levantar el entorno local (después de reiniciar)

1. Abre **Docker Desktop** y espera a que diga que está corriendo.
2. En una terminal, dentro de `D:\test-nuevoenfoque`:

```bash
npm run collabora:local   # Collabora en Docker
npm start                 # app en http://localhost:5183
```

3. Comprueba: http://localhost:5183/api/health → `{"ok":true,"collabora":true}`
   (Collabora tarda unos 20–30 s en estar listo).

## 2. Direcciones

- Local: http://localhost:5183
- Railway: https://app-production-29235ddb.up.railway.app (siempre encendido; se redespliega con cada push a `main`)

## 3. Mensaje para retomar con Claude

Abre Claude Code en `D:\test-nuevoenfoque` y pega:

> Retomemos el proyecto Nuevo Enfoque. Lee RETOMAR.md y tu memoria. Ya reinicié: levanta el entorno local y comprueba que funcione. Luego seguimos con la decisión pendiente sobre la lentitud (opción 2: servidor en Sudamérica, u opción 3: editor que dibuja en el navegador).

## 4. Dónde lo dejamos

**Hecho:**
- Subida de Excel (.xlsx, .xlsm; .xls y .ods se convierten a .xlsx).
- Edición y coedición en tiempo real con guardado automático.
- Celdas con fórmula bloqueadas siempre.
- Desplegado en Railway (Virginia, Collabora con 4 vCPU / 4 GB).
- Interfaz compacta sin panel lateral, para reducir tráfico.

**Pendiente: decidir cómo resolver la lentitud.**
- La causa es la distancia Perú ↔ EE. UU. multiplicada por la forma de trabajar de Collabora, que dibuja en el servidor. No es la RAM.
- **Rise está en Phoenix, EE. UU.**, así que migrar ahí no lo soluciona.
- Opción 2: un servidor en Sudamérica (São Paulo o Lima).
- Opción 3: cambiar a un editor que dibuje en el navegador, como Google Sheets (por ejemplo Univer). Es un cambio grande.

**Para Rise:** pedir al administrador al menos 2 GB de RAM solo para Collabora (usa ~1.2–1.5 GB con el EBR abierto).

## Asistente de llenado FTE EBR (30/11/2026)
- Base de conocimiento en `conocimiento/`: `fuentes/` (PDF/Excel/Word oficiales MEF y MINEDU), `texto/` (texto extraído),
  `catalogo.json` (qué es cada documento y para qué numeral sirve), `ficha-ebr/` (generado).
- Regenerar `ficha-ebr/` tras cambiar el formato o el instructivo: `python -I conocimiento/herramientas/construir_base.py`
  (y reiniciar el servidor: la base se carga al arrancar).
- Backend: `backend/guia.mjs` (guía + buscador BM25 sobre las normas), `backend/ia.mjs` (proveedores de IA).
  Rutas: `GET /api/guia/ficha-ebr`, `GET /api/guia/ficha-ebr/seccion/:id`, `POST /api/chat` (SSE).
- Chat: `IA_PROVEEDOR=claude-cli` usa Claude Code con la cuenta Pro del usuario (solo local, consume su límite).
  Pendiente: proveedores `anthropic` y `openai` con API key (stubs en `ia.mjs`).
- Pendientes de descarga manual (bloquean bots): R.V.M. 068-2025-MINEDU (gob.pe) y Directiva 001-2019-EF/63.01 consolidada (MEF).
