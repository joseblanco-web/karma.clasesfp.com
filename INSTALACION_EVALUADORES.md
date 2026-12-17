# Karma FPGB — Instalación para el equipo de evaluación

> **Versión de trabajo:** procedimiento previsto para el instalador unificado. No publicar como guía definitiva hasta fusionar y validar los cambios en una WSL limpia. La instalación anterior mediante tres scripts sí se ha probado satisfactoriamente.

## 1. Requisitos

Windows con WSL 2, Ubuntu 24.04 LTS, conexión a Internet, usuario con permisos `sudo` y puertos TCP 8000 y 5173 libres. No se requiere cuenta de GitHub para descargar el repositorio público.

Desde PowerShell:

```powershell
wsl --install Ubuntu-24.04 --name Ubuntu-Profesores
```

Completar la creación del usuario. Para abrir la distribución posteriormente:

```powershell
wsl -d Ubuntu-Profesores
```

## 2. Instalación unificada

Desde Ubuntu, una vez publicada la nueva versión en `main`:

```bash
cd ~
curl -fsSL https://raw.githubusercontent.com/joseblanco-web/karma.clasesfp.com/main/instalar.sh -o instalar.sh
bash -n instalar.sh
bash instalar.sh
```

Revisar el contenido descargado antes de ejecutarlo. Si falta `curl`, instalarlo mediante `sudo apt update && sudo apt install -y curl`. No ejecutar el instalador completo con `sudo`.

El instalador deberá actualizar Ubuntu, instalar Git, Python 3.12, pip, SQLite y herramientas auxiliares mediante APT; instalar Node.js 22 y npm mediante NVM; clonar `main` en `~/karma-fpgb` si procede; preparar `backend/.venv`, instalar dependencias Python y Node.js, crear `.env` sin sobrescribirlo, aplicar las migraciones Alembic y crear el administrador inicial. Finalmente, deberá cargar los datos anonimizados y registrar versiones, revisión Git y resultados de las comprobaciones.

Introducir los datos del administrador cuando se soliciten. Utilizar una contraseña propia y un correo distinto de los usuarios de los Excel. No se distribuye una contraseña administrativa fija.

Modalidades previstas:

| Comando | Finalidad |
| --- | --- |
| `bash instalar.sh` | Instalación completa con datos de demostración |
| `bash instalar.sh --sin-demo` | Instalación sin datos de demostración |
| `bash instalar.sh --help` | Ayuda |

No borrar un directorio existente ni reinicializar una base de datos de uso ordinario para resolver un error. El instalador deberá conservar las credenciales y rechazar cargas destructivas repetidas.

## 3. Datos de demostración

La carga se integra en `instalar.sh`, sin llamadas manuales a los importadores. Se utilizarán `tools/reset_and_import.py` con `karma_dades_inicials_anonimizado.xlsx` y `tools/import_itaca.py` con `itaca_anonimizado.xlsx`. Ambas importaciones deberán simularse y ejecutarse sobre una copia temporal, con copia de seguridad permanente y publicación solo tras validar el resultado. Detener cualquier proceso que escriba en SQLite antes de la carga.

El argumento interno `--demo` permite atribuir movimientos históricos a un profesor activo pendiente de cambiar su contraseña, sin modificar sus credenciales ni eliminar la obligación de cambio en el primer acceso.

Recuentos esperados para los Excel actuales y un administrador: 19 usuarios (1 administrador, 1 profesor y 17 estudiantes), 1 grupo, 17 matrículas, 1 asignación docente, 62 conductas y 166 movimientos (158 negativos y 8 positivos).

## 4. Arranque y evaluación

```bash
cd ~/karma-fpgb
bash arrancar.sh
```

El arranque deberá localizar Node.js mediante NVM incluso en una nueva terminal; esta adaptación está pendiente de validación.

| Recurso | Dirección |
| --- | --- |
| Aplicación | http://127.0.0.1:5173 |
| API OpenAPI | http://127.0.0.1:8000/docs |
| Estado del backend | http://127.0.0.1:8000/api/health |

Acceder como administrador y completar el cambio obligatorio de contraseña. Comprobar posteriormente el acceso docente y del alumnado, las matrículas, el catálogo y los movimientos. Detener con `Ctrl+C`.

## 5. Comprobaciones técnicas adicionales

```bash
cd ~/karma-fpgb/backend
source .venv/bin/activate
python -m pip check
alembic current
alembic heads
sqlite3 karma_fpgb.db 'PRAGMA integrity_check;'
sqlite3 karma_fpgb.db 'PRAGMA foreign_key_check;'
```

La revisión instalada debe coincidir con `head` (referencia anterior: `8a9b2c3d4e5f`). La integridad debe devolver `ok` y las claves foráneas no deben devolver filas. Para una copia adicional, con la aplicación detenida: `python -m app.scripts.backup_database`.

## 6. Organización prevista

```text
karma-fpgb/
├── README.md
├── INSTALACION_EVALUADORES.md
├── instalar.sh
├── arrancar.sh
├── desarrollo.sh
├── backend/
├── frontend/
└── tools/
    ├── reset_and_import.py
    ├── import_itaca.py
    ├── check_api_contracts.sh
    ├── karma_dades_inicials_anonimizado.xlsx
    └── itaca_anonimizado.xlsx
```

`desarrollo.sh` se reserva para desarrollo; `check_api_contracts.sh` comprueba los contratos OpenAPI y TypeScript. Los scripts independientes de requisitos y datos de demostración se retirarán solo después de validar su integración. `RESETKARMA.sh` no forma parte del procedimiento de evaluación.

## 7. Alcance de la validación

Se ha comunicado el éxito de la instalación anterior en WSL, el acceso administrativo, el cambio de contraseña y la carga de demostración. Quedan pendientes la publicación del instalador unificado, una instalación limpia completa, la protección frente a una segunda ejecución y las pruebas funcionales de profesor y estudiante. Registrar la revisión Git exacta y conservar las evidencias sin publicar credenciales, archivos `.env`, bases privadas ni copias de seguridad.

Para validar antes de fusionar, descargar el instalador de la rama y ejecutar `bash instalar.sh --rama refactor/instalacion-unificada` en una WSL limpia. Desde una copia existente, utilizar `bash instalar.sh --sin-demo` para conservar los datos. La actualización general de Ubuntu se realiza únicamente al clonar.
