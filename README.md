# Karma FPGB

Karma FPGB es una aplicación de gestión del karma educativo. El repositorio permite continuar su desarrollo y generar un ZIP para la evaluación técnica. Ambos modos comparten el código, la API, SQLite y las migraciones de Alembic.

## 1. Requisitos

- Ubuntu 24.04 LTS, nativo o en WSL 2.
- Conexión a Internet para instalar las dependencias y acceso a `sudo` si faltan paquetes del sistema.
- Puerto TCP 8000 libre. El modo desarrollo también requiere el puerto 5173.

El instalador prepara Python 3.12 y el entorno virtual del backend. El modo desarrollo también prepara Node.js 22 y las dependencias del frontend.

## 2. Evaluación desde el ZIP

Extrae el ZIP en una carpeta nueva. Si recibiste el archivo de huella, puedes comprobar la descarga antes de extraerla con `sha256sum -c karma-fpgb-PEC3.zip.sha256`.

```bash
unzip karma-fpgb-PEC3.zip
cd karma-fpgb
bash instalar.sh
bash arrancar.sh
```

Ejecuta los scripts como usuario normal. Durante la primera instalación, indica el correo, nombre, apellidos y contraseña del administrador cuando se soliciten. Usa un correo distinto al de las cuentas de demostración y conserva tus credenciales en privado.

Evaluación es el modo predeterminado y también se puede seleccionar con `--eval`. El ZIP incluye el código fuente del frontend y su compilación en `frontend/dist/`. FastAPI sirve la aplicación y la API desde el puerto 8000. La instalación y el arranque funcionan sin Git, Node.js, npm ni Vite.

| Recurso | Dirección |
| --- | --- |
| Aplicación | http://127.0.0.1:8000/ |
| Swagger | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Estado de la API | http://127.0.0.1:8000/api/health |

Accede con la cuenta administrativa y completa el cambio obligatorio de contraseña. Para detener el servicio, pulsa `Ctrl+C` en la terminal de arranque.

## 3. Desarrollo y empaquetado

Desde un clon del repositorio o desde el código fuente incluido en el ZIP:

```bash
bash instalar.sh --dev --sin-demo
bash arrancar.sh --dev
```

Abre la [aplicación en Vite](http://127.0.0.1:5173/). Vite aplica los cambios del frontend y redirige `/api` a Uvicorn, que recarga los cambios del backend. Omite `--sin-demo` en una instalación nueva si quieres cargar los datos de demostración. La [guía de desarrollo](docs/DESARROLLO.md) explica cómo gestionar los servidores en segundo plano.

Para generar una entrega, registra los cambios en Git y ejecuta desde la raíz del repositorio:

```bash
bash tools/package_release.sh
```

El script exporta el commit actual y ejecuta `npm ci` y `npm run build` sobre esa copia. Comprueba el contenido de `karma-fpgb-PEC3.zip` y genera `karma-fpgb-PEC3.zip.sha256`. La entrega conserva los datos de demostración anonimizados y excluye las dependencias instaladas, la configuración privada y las bases locales.

## 4. Datos de demostración

La instalación predeterminada importa automáticamente los archivos `tools/karma_dades_inicials_anonimizado.xlsx` y `tools/itaca_anonimizado.xlsx`. No se deben ejecutar manualmente los importadores.

Recuentos esperados inmediatamente después de la carga inicial:

| Entidad | Registros |
| --- | ---: |
| Administradores | 1 |
| Profesores | 1 |
| Estudiantes | 17 |
| Grupos | 1 |
| Matrículas | 17 |
| Asignaciones docentes | 1 |
| Conductas | 62 |
| Movimientos de Karma | 166 |

Los movimientos comprenden 158 negativos y 8 positivos. La carga se realiza sobre una copia temporal y se conserva una copia de seguridad en `backend/private_backups/` antes de publicar los datos validados.

## 5. Comprobaciones opcionales

Con la aplicación detenida:

```bash
cd backend
source .venv/bin/activate
python -m pip check
alembic current
alembic heads
sqlite3 -readonly karma_fpgb.db 'PRAGMA integrity_check;'
sqlite3 -readonly karma_fpgb.db 'PRAGMA foreign_key_check;'
```

La revisión instalada debe coincidir con la que indique `alembic heads`. La integridad debe devolver `ok` y la comprobación de claves foráneas no debe devolver filas.

El instalador registra evidencias en `~/evidencias-reproducibilidad.XXXXXXXX`, donde el sufijo se genera automáticamente. El archivo `03_versiones.txt` registra la revisión de Git o del ZIP, cuando está disponible y `04_validacion.txt` recoge la validación final de SQLite y Alembic.

## 6. Instalaciones existentes y resolución de incidencias

Detén la aplicación antes de reinstalar dependencias o aplicar migraciones. Desde la raíz de la instalación, usa `bash instalar.sh --eval --sin-demo` para evaluación o `bash instalar.sh --dev --sin-demo` para desarrollo.

La opción `--sin-demo` omite la carga de demostración, pero instala dependencias y aplica migraciones. Realizar una copia de seguridad antes de intervenir en una instalación existente. El instalador comprueba si existen datos antes de permitir una nueva carga de demostración.

Una instalación nueva autoriza los dos orígenes locales documentados. Si la instalación procede de un ZIP anterior que solo autorizaba Vite, añade `http://127.0.0.1:8000` a la lista `KARMA_ALLOWED_ORIGINS` de `backend/.env` y reinicia el backend.

Para consultar las opciones:

```bash
bash instalar.sh --help
```

Si se produce un error, conservar el mensaje del terminal y las evidencias disponibles. No publicar contraseñas, archivos `.env`, bases de datos locales ni copias de seguridad.

## 7. Documentación técnica

- [Instalación en Ubuntu-Evaluacion](docs/WSL_EVALUACION.md) y [entorno de trabajo en Ubuntu-Desarrollo](docs/WSL_DESARROLLO.md)
- [Despliegue desde una copia local](docs/DEPLOY.md) y [servicios de desarrollo](docs/DESARROLLO.md)
- [API](docs/API.md) y [traducciones](docs/TRADUCCIONES.md)
- [Git y dependencias](docs/GUIA_GIT_Y_DEPENDENCIAS.md)
- [Tareas pendientes](docs/TODO.md)
- [Informe histórico de revisión](docs/INFORME_REVISION_KARMA_FPGB.md) y [catálogo de herramientas anteriores](pre-tools/README.md)
