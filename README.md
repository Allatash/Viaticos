# Sistema de Liquidación de Viáticos y Gastos

FastAPI (Python) + HTML/Tailwind/JS + Supabase (PostgreSQL) + Google Drive o Supabase Storage + Gemini Vision (OCR).
Todo en planes gratuitos. **Las fotos nunca se guardan en la base de datos ni son públicas.**

## Cómo funciona una liquidación
1. **Se abre** una liquidación (un viaje/comisión): la abre Contabilidad para un trabajador, o el trabajador la suya. Recibe un código `LIQ-0001`.
2. **Abonos:** Contabilidad registra el dinero entregado (queda *confirmado*), o el trabajador registra lo que recibió (queda *por confirmar* hasta que Contabilidad lo confirme; mientras tanto no cuenta en el saldo).
3. **Gastos:** el trabajador sube la foto de la factura/boleta → el OCR llena los datos → los revisa y guarda (**Sustentado**). Sin comprobante queda **Pendiente de Sustentar** y luego usa el botón **Sustentar**.
4. **Cierre** (botón *Cerrar liquidación*):
   - Todo sustentado y abonos confirmados → **Cerrada**.
   - Falta algo → **Pendiente de cierre**; se cierra sola apenas se sustenta lo último (o se confirma el último abono).
   - Contabilidad puede **Reabrir** una liquidación cerrada. Una liquidación cerrada no admite nuevos gastos ni abonos.
5. **Saldo** = Asignado confirmado − (Sustentado + Pendiente). Negativo → *Reembolsar S/ X* al trabajador. Positivo → *Disponible* (o *A devolver* si ya está cerrada).

**Contabilidad** ve todas las liquidaciones, abre cada comprobante en pantalla (**Ver**), lo descarga (**Descargar**), descarga todos juntos (**ZIP**), aprueba u observa gastos y baja el Excel. El **trabajador** solo ve lo suyo.

## 1. Configuración gratuita

### A. Supabase (base de datos)
1. supabase.com → **New project**. Luego **SQL Editor** → pega `sql/schema.sql` → **Run**.
2. **Project Settings → Database → Connection string → Transaction pooler** → copia la URL (reemplaza la contraseña) → `DATABASE_URL`.

### B. Dónde guardar las fotos (elige UNA)

**Opción 1 — Tu Google Drive (15 GB gratis).** `STORAGE_BACKEND=drive`
1. console.cloud.google.com → crea un proyecto → **APIs y servicios → Biblioteca** → activa **Google Drive API**.
2. **Pantalla de consentimiento OAuth** (Google Auth Platform): tipo *Externo*, nombre de la app, añade el alcance `.../auth/drive.file` y **publica la app (“En producción”)**.
   ⚠ Si la dejas en modo *Prueba*, el token caduca a los 7 días y las subidas empezarán a fallar.
   Al autorizar verás “Google no ha verificado esta app”: *Avanzado → Ir a la app* (es tu propia app, solo tú la autorizas).
3. **Credenciales → Crear credenciales → ID de cliente OAuth → Aplicación de escritorio** → copia `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET`.
4. En tu PC: `python obtener_token_drive.py <CLIENT_ID> <CLIENT_SECRET>` → acepta el permiso → copia el `GOOGLE_REFRESH_TOKEN` que imprime.
5. Al subir el primer comprobante, se crea sola la carpeta `Viaticos_Comprobantes/LIQ-0001/…` en tu Drive (queda además como respaldo). El personal de Contabilidad **no necesita acceso a tu Drive**: ve y descarga todo desde la web.

**Opción 2 — Supabase Storage (1 GB gratis, más simple).** `STORAGE_BACKEND=supabase`
1. En Supabase: **Storage → New bucket** llamado `comprobantes`, **privado** (sin marcar “Public”).
2. `SUPABASE_URL` = URL del proyecto; `SUPABASE_SERVICE_KEY` = clave `service_role` (Project Settings → API). Nunca la pongas en el frontend.
3. Con fotos reducidas (~200–400 KB) caben unos miles de comprobantes. Revisa los límites vigentes del plan gratuito.

### C. Gemini (OCR)
https://aistudio.google.com/apikey → crea la clave → `GEMINI_API_KEY`. (Si el modelo cambia, ajusta `GEMINI_MODEL`.)

### D. Probar en tu PC
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # llena los valores
uvicorn app.main:app --reload
```
Abre http://localhost:8000 → ingresa con `ADMIN_EMAIL` / `ADMIN_PASSWORD` → en **Usuarios** crea trabajadores y más personal de Contabilidad.

### E. Desplegar en Render (gratis)
1. Sube la carpeta a GitHub (el `.env` no se sube).
2. render.com → **New → Blueprint** (usa `render.yaml`) o **New → Web Service** con
   Build `pip install -r requirements.txt` y Start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Carga en **Environment** las variables de `.env.example` (pon `APP_URL` con la URL que te dé Render).
El plan gratuito de Render duerme el servicio tras un rato sin uso (la primera visita tarda) y Supabase puede pausar proyectos gratuitos inactivos. Verifica los límites vigentes.

## 2. Estructura
```
viaticos/
├── app/  main.py · auth.py · db.py · servicios.py · almacenamiento.py · ocr.py · excel.py
├── static/  index.html · app.js
├── sql/schema.sql
├── obtener_token_drive.py
└── requirements.txt · .env.example · render.yaml
```

## 3. Notas
- Archivos: JPG/PNG/WEBP/PDF hasta 4 MB (las fotos se reducen en el navegador antes de subir).
- No se permite registrar dos veces el mismo comprobante (mismo RUC + serie-correlativo).
- Los enlaces “Ver comprobante” del Excel abren la web (piden iniciar sesión) y requieren `APP_URL`.
- Si ya habías ejecutado el esquema anterior: `drop table gastos, asignaciones, usuarios cascade;` y vuelve a ejecutar el nuevo.
