# Nuevo Enfoque: hojas de cálculo compartidas

Subir archivos Excel, abrirlos y editarlos entre varias personas en tiempo real (Collabora Online
vía WOPI). Sin login: cada persona elige el nombre con el que la ven los demás.

Límites de diseño (Railway → Rise sin cambios de código): ver la especificación del proyecto.

## Piezas

| Ruta | Qué es |
|---|---|
| `backend/server.mjs` | Servicio `app`: Angular estático + API (`/api`) + WOPI (`/wopi`) + proxy a Collabora (`/browser`, `/cool`, `/hosting`, incluido WebSocket) |
| `frontend/` | Angular 21. URLs relativas, sin APIs de contexto seguro |
| `collabora/arrancar-collabora.sh` | Configuración única de Collabora. Nativo en Rise; `--print-params` para la imagen Docker |
| `collabora/local-docker.sh` | Solo desarrollo local: Collabora en Docker (límites en `.env`: Rise 1 GB / 2 CPU, desarrollo 4 GB / 6 CPU) |
| `arrancar.sh` | Lanzador de Rise (`--build`, `--stop`, `--status`) |
| `.env.example` | Lista canónica de variables con su valor por entorno |

Datos: `STORAGE_DIR` → `files/`, `index.json`, `.secret`.

## Celdas con fórmula: siempre bloqueadas

`backend/xlsx-lock.mjs` (sin dependencias) reescribe el `.xlsx` para que **toda celda con fórmula
quede bloqueada** y su hoja protegida:

- Hoja ya protegida: se bloquean sus fórmulas; lo demás queda como lo dejó el autor (y su contraseña).
- Hoja sin proteger: fórmulas bloqueadas, todo lo demás (incluidas celdas vacías) editable, y se
  protege con `SHEET_PASSWORD` (vacía = aleatoria, nadie puede quitar la protección).
- Cuándo: al subir (los `.xls`/`.ods` se convierten antes a `.xlsx` con Collabora) y al cargar el
  documento en Collabora si hubo guardados (así las fórmulas escritas en una sesión quedan
  bloqueadas en la siguiente). Nunca se toca el archivo mientras está abierto.

## Desarrollo local (Windows)

```bash
cp .env.example .env                 # ya trae los valores locales
npm ci
npm run build                        # npm ci + build de Angular
npm run collabora:local              # Collabora en Docker (Docker Desktop encendido)
npm start                            # http://localhost:5183
```

Coedición: abre un archivo, pulsa **Compartir enlace** y ábrelo en otro navegador.

## API

| Método | Ruta | |
|---|---|---|
| GET | `/api/health` | `{ ok, collabora }` |
| GET | `/api/files` | lista |
| POST | `/api/files` | subida multipart (campo `file`, `.xlsx .xlsm .xls .ods`, `MAX_MB`) |
| GET / DELETE | `/api/files/:id` | detalle / eliminar |
| GET | `/api/files/:id/download` | descarga |
| POST | `/api/files/:id/session` | `{ userName, userId?, origin }` → URL del editor + token WOPI |
