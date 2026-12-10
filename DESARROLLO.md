# Karma FPGB — Gestión de los servicios de desarrollo

## 1. Finalidad

El script `desarrollo.sh` permite iniciar, detener, reiniciar y supervisar los servidores del backend y del frontend de Karma FPGB en un entorno local Linux o Ubuntu WSL. Los servicios se ejecutan en segundo plano, de modo que el terminal queda disponible para otras tareas del equipo de desarrollo.

El script complementa a `instalar.sh` y `arrancar.sh`; no sustituye el procedimiento de instalación ni constituye un mecanismo de despliegue en producción.

## 2. Ubicación y requisitos previos

Situar `desarrollo.sh` en el directorio raíz del repositorio, junto a `instalar.sh` y `arrancar.sh`.

```text
karma.clasesfp.com/
├── backend/
│   ├── .venv/
│   ├── .env
│   └── karma_fpgb.db
├── frontend/
│   └── node_modules/
├── tools/
├── instalar.sh
├── arrancar.sh
├── desarrollo.sh
└── DESARROLLO.md
```

Antes de iniciar los servicios, se debe disponer de:

| Componente | Requisito |
| --- | --- |
| Sistema operativo | Linux o Ubuntu WSL, con acceso a `/proc`. |
| Shell | Bash. |
| Backend | Entorno virtual `backend/.venv`, con Python y las dependencias de `requirements.txt` instaladas. |
| Configuración | Archivo `backend/.env` existente y no vacío, con los parámetros válidos del backend. |
| Base de datos | Archivo `backend/karma_fpgb.db` existente y no vacío, con el esquema actualizado mediante Alembic. |
| Frontend | Node.js y npm compatibles con el proyecto y dependencias instaladas en `frontend/node_modules`. |
| Gestión de procesos | `nohup`, `setsid` (paquete `util-linux`), `awk`, `kill` y otras utilidades estándar de Linux. |
| Comprobaciones HTTP | `curl`, opcional. |

Para preparar una instalación nueva, consultar `DEPLOY.md` y ejecutar `bash instalar.sh` una vez instalados los requisitos del sistema operativo. `desarrollo.sh` comprueba la presencia de determinados archivos y ejecutables, pero no instala dependencias, no crea la configuración, no aplica migraciones ni valida por sí mismo el esquema SQLite.

No es necesario activar manualmente el entorno virtual Python. El script utiliza directamente `backend/.venv/bin/python`. Si npm no está disponible en `PATH`, intenta cargar NVM desde `$NVM_DIR/nvm.sh` (por defecto, `$HOME/.nvm/nvm.sh`) y seleccionar su versión predeterminada.

## 3. Preparación y ejecución

Desde el directorio raíz del proyecto:

```bash
cd ~/karma.clasesfp.com
chmod +x desarrollo.sh
bash -n desarrollo.sh
```

La última instrucción comprueba la sintaxis Bash; no arranca los servidores.

### 3.1. Comandos disponibles

| Comando | Operación |
| --- | --- |
| `./desarrollo.sh` | Iniciar ambos servicios (operación predeterminada). |
| `./desarrollo.sh start` | Iniciar los servicios que no estén activos bajo la gestión del script. |
| `./desarrollo.sh stop` | Detener ambos servicios gestionados por el script. |
| `./desarrollo.sh restart` | Detener y, si la parada finaliza correctamente, volver a iniciar ambos servicios. |
| `./desarrollo.sh status` | Mostrar el estado de los procesos y, si se dispone de `curl`, comprobar sus endpoints HTTP. |
| `./desarrollo.sh logs` | Mostrar las últimas 40 líneas de cada registro y seguir las nuevas entradas. |

### 3.2. Arranque

```bash
./desarrollo.sh start
./desarrollo.sh status
```

El script inicia primero el backend y después el frontend, con los siguientes comandos internos:

**Backend (desde `backend/`):**

```bash
.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Frontend (desde `frontend/`):**

```bash
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Uvicorn utiliza `--reload` para recargar el backend cuando se modifica el código. Vite ejecuta el frontend en modo desarrollo y `--strictPort` impide seleccionar automáticamente otro puerto si el 5173 está ocupado.

| Servicio | Dirección local |
| --- | --- |
| Aplicación | <http://127.0.0.1:5173> |
| Backend | <http://127.0.0.1:8000> |
| Swagger UI | <http://127.0.0.1:8000/docs> |
| Endpoint de salud | <http://127.0.0.1:8000/api/health> |

Los servicios se vinculan a la interfaz de loopback (`127.0.0.1`), no a todas las interfaces de red.

### 3.3. Estado y registros

```bash
./desarrollo.sh status
./desarrollo.sh logs
```

Pulsar `Ctrl+C` para dejar de visualizar los registros. Esta acción no detiene los servidores iniciados en segundo plano.

Para consultar cada registro de forma independiente:

```bash
tail -n 40 -F .dev-runtime/backend.log
tail -n 40 -F .dev-runtime/frontend.log
```

Ejecutar cada comando por separado. Para consultar únicamente las últimas líneas sin seguimiento continuo, omitir `-F`.

El estado de un proceso activo no garantiza que la aplicación haya completado su inicialización. Si `curl` está disponible, `status` comprueba el endpoint de salud del backend y la página raíz del frontend, con un límite de dos segundos por petición. Revisar la respuesta HTTP y los registros antes de iniciar las pruebas funcionales.

### 3.4. Parada y reinicio

```bash
./desarrollo.sh stop
```

Para reiniciar ambos servicios:

```bash
./desarrollo.sh restart
```

Se envía la señal `SIGTERM` al grupo de procesos de cada servicio, primero al frontend y después al backend. El script espera hasta aproximadamente cinco segundos por servicio para comprobar la desaparición del grupo. Si este permanece activo, informa de la incidencia y no fuerza su terminación mediante `SIGKILL`.

## 4. Funcionamiento interno

El directorio raíz se obtiene a partir de la ubicación de `desarrollo.sh`, no del directorio de trabajo desde el que se invoca. Se emplean `nohup` y `setsid` para iniciar los servidores en segundo plano, en sesiones independientes, con la entrada estándar desconectada y las salidas redirigidas a archivos de registro.

El script genera el siguiente directorio local:

```text
.dev-runtime/
├── backend.pid
├── backend.log
├── frontend.pid
└── frontend.log
```

Los archivos `.pid` almacenan el PID y el instante de inicio del proceso obtenido de `/proc`. Antes de considerar activo un proceso o enviarle señales, el script contrasta estos valores y comprueba su grupo de procesos, reduciendo el riesgo de actuar sobre un PID reutilizado.

Los archivos `.log` reciben la salida estándar y la salida de error de cada servidor. Las nuevas ejecuciones añaden información a los registros existentes; no se realiza rotación automática. El script establece `umask 077` para restringir los permisos de los archivos que crea.

## 5. Operaciones de mantenimiento

Para realizar la reinicialización de la base de datos o la importación de datos iniciales e incidencias de ITACA:

1. Ejecutar `./desarrollo.sh stop` y comprobar el estado de los servicios.
2. Verificar que no queda ningún otro proceso escribiendo en `backend/karma_fpgb.db`.
3. Realizar una copia de seguridad y ejecutar el procedimiento de importación correspondiente.
4. Comprobar la integridad de la base de datos y el resultado de la importación.
5. Ejecutar `./desarrollo.sh start` y `./desarrollo.sh status`.
6. Acceder a la aplicación y verificar su funcionamiento.

El script no realiza por sí mismo copias de seguridad, importaciones ni operaciones de mantenimiento de SQLite.

## 6. Control de versiones

Incorporar `desarrollo.sh` y este documento al repositorio Git. Añadir la siguiente regla a `.gitignore` si todavía no existe:

```gitignore
# Procesos y registros del entorno de desarrollo
.dev-runtime/
```

Comprobar la exclusión de los archivos generados:

```bash
git check-ignore -v .dev-runtime/backend.log
```

Una vez realizadas las pruebas locales, incorporar los archivos a la rama `develop`:

```bash
git switch develop
git add desarrollo.sh DESARROLLO.md .gitignore
git diff --cached --check
git commit -m "Añade gestión de servicios de desarrollo en segundo plano"
git push origin develop
```

No publicar los PID, registros de ejecución, secretos de sesión ni archivos de configuración privada.

## 7. Diferencias respecto a los scripts existentes

| Funcionalidad | `instalar.sh` | `arrancar.sh` | `desarrollo.sh` |
| --- | --- | --- | --- |
| Instalación de dependencias de la aplicación | Sí | No | No |
| Generación de configuración inicial | Sí | No | No |
| Migraciones Alembic y creación del administrador | Sí | No | No |
| Arranque de ambos servidores | No | Sí | Sí |
| Ejecución en segundo plano | No | No | Sí |
| Recarga automática del backend | No | No | Sí |
| Consulta del estado y registros propios | No | No | Sí |
| Parada y reinicio mediante comandos | No | No | Sí |

`arrancar.sh` se mantiene como mecanismo sencillo de ejecución para el equipo de evaluación. `desarrollo.sh` está destinado al trabajo cotidiano del equipo de desarrollo.

## 8. Diagnóstico de incidencias y limitaciones

| Incidencia | Actuación |
| --- | --- |
| `Falta backend/.venv. Ejecutar instalar.sh.` | Comprobar la creación del entorno virtual y la instalación de dependencias. |
| `Falta la configuración o la base de datos. Ejecutar instalar.sh.` | Comprobar `backend/.env` y `backend/karma_fpgb.db`. |
| `Falta Node.js/npm en PATH.` | Comprobar Node.js, npm y la configuración de NVM. |
| `Faltan dependencias del frontend. Ejecutar npm ci.` | Ejecutar `npm ci --engine-strict` desde `frontend/`. |
| `Falta setsid (util-linux).` | Comprobar la disponibilidad de `setsid`. |
| Proceso activo, pero HTTP no disponible | Consultar `./desarrollo.sh logs` y comprobar la configuración y los puertos. |
| Puerto ocupado | Identificar el proceso con `ss -ltnp` y detenerlo mediante su mecanismo de gestión correspondiente. |

Limitaciones de la implementación actual:

- Solo gestiona los procesos iniciados por el propio script. Los servidores arrancados manualmente o mediante `arrancar.sh` deben detenerse por separado.
- No garantiza un arranque atómico: si el frontend falla después de iniciar el backend, este puede permanecer activo. Comprobar el estado y, si procede, ejecutar `stop` antes de repetir el arranque.
- La comprobación inicial de PID no equivale a una comprobación de disponibilidad HTTP; `status` informa del resultado HTTP pero no devuelve necesariamente un código de error cuando un servicio no responde.
- No incorpora bloqueo para invocaciones concurrentes, rotación de registros ni supervisión continua con reinicio automático tras fallos.
- Los procesos no sobreviven a la detención de la distribución WSL. No se trata de un servicio persistente de producción.

## 9. Verificación y estado de las pruebas

La documentación se ha elaborado a partir del contenido de `desarrollo.sh`. La revisión de la sintaxis y del funcionamiento interno no equivale a una prueba real de los servicios de Karma FPGB en Ubuntu WSL.

Registrar los resultados de las siguientes pruebas en el nuevo entorno antes de incorporar el script a la rama principal:

- [ ] Ejecutar `bash -n desarrollo.sh`.
- [ ] Ejecutar `./desarrollo.sh start` y comprobar que el terminal queda libre.
- [ ] Verificar mediante `status` la respuesta HTTP de ambos servicios.
- [ ] Iniciar sesión en la aplicación.
- [ ] Repetir `start` y comprobar que no se duplican los procesos gestionados.
- [ ] Comprobar `logs` y salir mediante `Ctrl+C` sin detener los servicios.
- [ ] Verificar la recarga automática del backend y del frontend al editar código.
- [ ] Ejecutar `restart` y verificar la disponibilidad de ambos servicios.
- [ ] Ejecutar `stop` y comprobar que los puertos 8000 y 5173 quedan libres, si no existen otros procesos utilizándolos.
- [ ] Comprobar que `.dev-runtime/` queda excluido de Git.

Estas comprobaciones permiten documentar el funcionamiento del mecanismo de gestión de servicios como parte del estudio de reproducibilidad de Karma FPGB.
