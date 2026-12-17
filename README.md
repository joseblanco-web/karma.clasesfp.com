# Karma FPGB

## Guía de instalación y ejecución para el equipo de evaluación

Karma FPGB es una aplicación de gestión del karma educativo. El repositorio público contiene el código fuente, los scripts de instalación y arranque y los datos anonimizados necesarios para evaluar la aplicación localmente.

Esta guía utiliza la rama `main` de [karma.clasesfp.com](https://github.com/joseblanco-web/karma.clasesfp.com).

## 1. Requisitos

- Windows con WSL 2 y Ubuntu 24.04 LTS (o una instalación nativa de Ubuntu 24.04 LTS).
- Conexión a Internet y usuario con permisos `sudo`.
- Utilidades `ss` y `flock` (paquetes `iproute2` y `util-linux`).
- Puertos TCP 8000 y 5173 disponibles.

No se requiere cuenta de GitHub ni instalar manualmente Python o Node.js.

Desde PowerShell, si no se dispone de una distribución adecuada:

```powershell
wsl --install Ubuntu-24.04 --name Ubuntu-Profesores
```

Completar la creación del usuario de Ubuntu. Para acceder posteriormente:

```powershell
wsl -d Ubuntu-Profesores
```

## 2. Instalar la aplicación

Desde Ubuntu, comprobar que se dispone de `curl`. Si no está instalado:

```bash
sudo apt update
sudo apt install -y curl ca-certificates
```

Descargar el instalador:

```bash
cd ~
curl -fsSL https://raw.githubusercontent.com/joseblanco-web/karma.clasesfp.com/main/instalar.sh -o instalar.sh
```

Para una instalación nueva, comprobar que `~/karma-fpgb` no existe. Si ya existe, consultar la sección 6.

Al clonar, el instalador ejecuta `sudo apt-get upgrade -y`, que actualiza los paquetes del sistema. También configura NVM en `~/.bashrc` y establece Node.js 22 como versión predeterminada. Revisar el archivo y comprobar su sintaxis antes de ejecutarlo.

```bash
bash -n instalar.sh && bash instalar.sh
```

No ejecutar el script completo con `sudo`. El instalador solicita privilegios únicamente para las operaciones del sistema.

El script prepara Ubuntu, instala las dependencias del sistema, Python 3.12 y, mediante NVM, Node.js 22, clona el repositorio en `~/karma-fpgb`, instala las dependencias del backend y frontend, crea la configuración local si no existe, aplica las migraciones Alembic y solicita la creación del administrador inicial. Finalmente, importa los datos anonimizados y valida SQLite y Alembic.

Introducir un correo administrativo distinto de las cuentas de demostración y facilitar nombre, apellidos y una contraseña propia cuando se soliciten. Conservar las credenciales de forma privada.

La instalación correcta termina con el mensaje `Instalación completada.` y muestra la ruta del directorio de evidencias.

## 3. Arrancar y acceder

```bash
cd ~/karma-fpgb
bash arrancar.sh
```

El [script de arranque](arrancar.sh) comprueba que existen el intérprete de `backend/.venv`, `backend/.env`, `backend/karma_fpgb.db` y el ejecutable de Vite en `frontend/node_modules/.bin/`. Si uno de los servidores termina, el script detiene el otro.

No es necesario activar manualmente NVM ni el entorno virtual Python. Mantener abierta la terminal mientras se utiliza la aplicación.

| Recurso | Dirección |
| --- | --- |
| Aplicación | http://127.0.0.1:5173 |
| Documentación de la API | http://127.0.0.1:8000/docs |
| Estado del backend | http://127.0.0.1:8000/api/health |

Acceder con la cuenta administrativa creada durante la instalación y completar el cambio obligatorio de contraseña. Las cuentas de demostración se encuentran en `tools/karma_dades_inicials_anonimizado.xlsx`; consultar sus datos de acceso y completar el cambio de contraseña cuando corresponda.

Para detener la aplicación, pulsar `Ctrl+C` en la terminal de arranque.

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
cd ~/karma-fpgb/backend
source .venv/bin/activate
python -m pip check
alembic current
alembic heads
sqlite3 -readonly karma_fpgb.db 'PRAGMA integrity_check;'
sqlite3 -readonly karma_fpgb.db 'PRAGMA foreign_key_check;'
```

La revisión instalada debe coincidir con la que indique `alembic heads`. La integridad debe devolver `ok` y la comprobación de claves foráneas no debe devolver filas.

El instalador registra evidencias en `~/evidencias-reproducibilidad.XXXXXXXX`, donde el sufijo se genera automáticamente. El archivo `03_versiones.txt` incluye la revisión Git instalada y `04_validacion.txt` recoge la validación final de SQLite y Alembic.

## 6. Instalaciones existentes y resolución de incidencias

Si ya existe `~/karma-fpgb`, no eliminarlo para repetir la instalación. Detener la aplicación y, si se necesita reinstalar dependencias conservando los datos, ejecutar desde el repositorio:

```bash
cd ~/karma-fpgb
bash instalar.sh --sin-demo
```

El [instalador](instalar.sh) usa el código de la copia local sin actualizarlo ni cambiar de rama. La opción `--rama RAMA` solo selecciona la rama al clonar y exige que el instalador descargado coincida con el de esa rama.

La opción `--sin-demo` omite la carga de demostración, pero instala dependencias y aplica migraciones. Realizar una copia de seguridad antes de intervenir en una instalación existente. El instalador comprueba si existen datos antes de permitir una nueva carga de demostración.

Para consultar las opciones:

```bash
bash instalar.sh --help
```

Si se produce un error, conservar el mensaje del terminal y las evidencias disponibles. No publicar contraseñas, archivos `.env`, bases de datos locales ni copias de seguridad.

## 7. Documentación técnica

- [Despliegue desde una copia local](docs/DEPLOY.md) y [servicios de desarrollo](docs/DESARROLLO.md)
- [API](docs/API.md) y [traducciones](docs/TRADUCCIONES.md)
- [Git y dependencias](docs/GUIA_GIT_Y_DEPENDENCIAS.md)
- [Tareas pendientes](docs/TODO.md)
- [Informe histórico de revisión](docs/INFORME_REVISION_KARMA_FPGB.md) y [catálogo de herramientas anteriores](pre-tools/README.md)
