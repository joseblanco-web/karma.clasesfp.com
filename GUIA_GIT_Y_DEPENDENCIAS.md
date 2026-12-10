# Karma FPGB — Guía de Git y gestión de dependencias

Manual técnico de consulta para el equipo de desarrollo, mantenimiento y evaluación. El entorno de referencia es Ubuntu bajo WSL, con un backend Python y un frontend Node.js.

## Índice

- [1. Control de versiones con Git](#1-control-de-versiones-con-git)
- [2. Gestión de paquetes y dependencias](#2-gestión-de-paquetes-y-dependencias)
- [3. Instalación desde cero](#3-instalación-desde-cero)
- [4. Procedimientos de mantenimiento](#4-procedimientos-de-mantenimiento)
- [5. Precauciones y errores habituales](#5-precauciones-y-errores-habituales)
- [6. Referencias y alcance](#6-referencias-y-alcance)

## 1. Control de versiones con Git

Ejecutar los comandos desde la raíz del repositorio, salvo indicación contraria:

```bash
cd ~/karma-fpgb
```

El flujo de trabajo registrado utiliza `main` como rama principal, `develop` como rama de desarrollo y ramas auxiliares para cambios específicos. El remoto habitual es `origin`.

### 1.1. Estado, ramas y referencias remotas

| Comando | Finalidad |
| --- | --- |
| `git status` | Mostrar el estado completo del directorio de trabajo y del área de preparación. |
| `git status -sb` | Mostrar el estado resumido, la rama activa y su relación con la rama de seguimiento. |
| `git status --short --branch` | Equivalente a `git status -sb`. |
| `git status --short` | Mostrar los cambios en formato abreviado. |
| `git status --untracked-files=all` | Enumerar individualmente los archivos no versionados. |
| `git remote -v` | Mostrar las URL de descarga y publicación de los remotos. |
| `git branch` | Enumerar las ramas locales. |
| `git branch -a` | Enumerar las ramas locales y referencias de seguimiento remoto. |
| `git branch -vv` | Mostrar ramas, commits y relaciones de seguimiento. |
| `git branch --show-current` | Mostrar la rama activa; no muestra nombre en estado HEAD separado. |
| `git fetch origin` | Descargar objetos y actualizar las referencias de seguimiento de `origin`, sin integrar cambios en la rama activa. |
| `git fetch --prune` | Actualizar el remoto seleccionado y eliminar referencias de seguimiento obsoletas. |
| `git fetch --prune origin` | Realizar esa operación expresamente sobre `origin`. |
| `git fetch --all && git status -sb` | Actualizar los remotos configurados y mostrar el estado si la descarga tiene éxito. |

### 1.2. Historial e identificación de versiones

| Comando | Finalidad |
| --- | --- |
| `git log -1 --oneline` | Mostrar el último commit de forma resumida. |
| `git log -3 --oneline` | Mostrar hasta tres commits. |
| `git log -5 --oneline --decorate` | Mostrar hasta cinco commits y sus referencias. |
| `git log origin/develop -10 --oneline --decorate` | Consultar hasta diez commits de la referencia remota de desarrollo. |
| `git log origin/develop -100 --oneline --decorate` | Consultar hasta cien commits de dicha referencia. |
| `git rev-parse --short HEAD` | Obtener el identificador abreviado del commit activo. |
| `git rev-parse --short origin/develop` | Obtener el identificador abreviado de la referencia remota de desarrollo. |

### 1.3. Sincronización local y remota

```bash
git fetch origin
git rev-list --left-right --count HEAD...origin/develop
```

El primer número indica los commits exclusivos de `HEAD`; el segundo, los exclusivos de `origin/develop`.

| Ejemplo de resultado | Interpretación |
| --- | --- |
| `0 0` | No existen commits exclusivos en ninguna de las dos referencias. |
| `2 0` | La referencia local está adelantada dos commits. |
| `0 3` | La referencia remota está adelantada tres commits. |
| `2 3` | Los historiales han divergido. |

Estos valores son ilustrativos. Un resultado `0 0` no garantiza que el directorio de trabajo esté limpio; comprobar también `git status -sb`.

Para comparar las ramas principales:

```bash
git rev-list --left-right --count origin/main...origin/develop
```

### 1.4. Revisión de diferencias

| Comando | Finalidad |
| --- | --- |
| `git diff --stat` | Resumir los cambios no preparados. |
| `git diff -- requirements.txt` | Revisar cambios no preparados del archivo, desde `backend`. |
| `git diff backend/requirements.txt` | Revisar cambios no preparados de las dependencias desde la raíz. |
| `git diff HEAD -- backend/requirements.txt` | Comparar el archivo de trabajo con el commit activo. |
| `git diff --stat origin/develop HEAD` | Comparar el contenido de ambas referencias. |
| `git diff --stat origin/main origin/develop` | Comparar el contenido de las ramas remotas principales. |
| `git diff --stat 5ecd99c main` | Comparar el contenido del commit histórico indicado con `main`. |
| `git diff --cached --stat` | Resumir los cambios preparados. |
| `git diff --cached -- tools/RESETKARMA.sh` | Revisar los cambios preparados del script indicado. |
| `git diff --cached --quiet` | Comprobar silenciosamente las diferencias preparadas: 0 si no existen, 1 si existen; otros códigos pueden indicar errores. |

### 1.5. Cambio, creación y actualización de ramas

```bash
git switch develop
git pull --ff-only origin develop
```

```bash
git switch main
git pull --ff-only
```

`git pull --ff-only` descarga e integra cambios mediante avance rápido, utilizando la rama de seguimiento cuando no se especifica otra. Si existe divergencia, rechaza la integración. Comprobar previamente la rama activa y el estado del directorio de trabajo.

Crear una rama desde `develop` actualizado:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feature/teacher-group-ux
git push -u origin feature/teacher-group-ux
```

La opción `-u` establece la relación de seguimiento. Para crear una rama local a partir de una rama remota existente:

```bash
git fetch origin
git switch --track origin/feature/student-home-gamification
```

Si la rama local ya existe, utilizar `git switch` sin `--track`. Los nombres de ramas históricas pueden haber dejado de existir.

### 1.6. Preparación, registro y publicación de cambios

| Comando | Finalidad |
| --- | --- |
| `git add backend/requirements.txt` | Preparar el archivo de dependencias. |
| `git add backend/openapi.json frontend/src/api/schema.d.ts` | Preparar los contratos de la API. |
| `git add -- tools/RESETKARMA.sh` | Preparar el script de reinicialización. |
| `git add -- API.md TRADUCCIONES.md` | Preparar los archivos de documentación. |
| `git add -u` | Preparar modificaciones y eliminaciones de archivos ya versionados; no añade archivos nuevos. |
| `git push origin develop` | Publicar la rama local `develop` en `origin`. |
| `git push origin datos-iniciales` | Publicar la rama local indicada. |

Ejemplo histórico de registro y publicación:

```bash
git status --short --branch
git diff --stat
git add -u
git add -- API.md TRADUCCIONES.md
git diff --cached --stat
git commit -m "Traduce la aplicación al castellano y documenta la API"
git push origin develop
git status --short --branch
```

El commit registra cambios localmente; el push los publica. No se debe ejecutar `git add -u` sin comprobar qué archivos se incluirán.

### 1.7. Integración de ramas

Secuencia histórica para incorporar `main` en `develop`:

```bash
git fetch origin
git switch main
git merge --ff-only origin/main
git switch develop
git merge --ff-only main
git push origin develop
```

Esta secuencia no fusiona `develop` en `main`. Si el avance rápido no es posible, detener el procedimiento y revisar la divergencia. Para incorporar cambios a la rama principal, seguir el proceso de revisión y fusión establecido para el repositorio.

### 1.8. Eliminación de ramas

Ejemplo histórico:

```bash
git branch -D feature/teacher-group-ux
git push origin --delete feature/teacher-group-ux
git fetch --prune
git branch -a
```

- `git branch -D`: eliminación local forzada, incluso con commits no fusionados.
- `git push origin --delete`: eliminación de la rama remota.
- `git fetch --prune`: limpieza de referencias remotas obsoletas.

**Advertencia:** comprobar la incorporación de los cambios y la ausencia de trabajo pendiente antes de eliminar una rama. Como alternativa conservadora, utilizar `git branch -d <rama>`; este comando complementario puede rechazar la eliminación de ramas no fusionadas (por ejemplo, después de una fusión squash).

### 1.9. Restauración y almacenamiento temporal

```bash
git restore frontend/src/components/RoleDashboard.tsx
```

Restaurar el archivo de trabajo desde el área de preparación. Se pierden sus modificaciones no preparadas.

Secuencia histórica para conservar temporalmente un script antes de cambiar de rama:

```bash
git stash push -u -m "Conservar RESETKARMA.sh" -- tools/RESETKARMA.sh
git switch develop
git pull --ff-only
git stash pop
git switch -c herramientas-reset-karma
git add -- tools/RESETKARMA.sh
git diff --cached -- tools/RESETKARMA.sh
git commit -m "Añade un script auxiliar para reinicializar Karma" -- tools/RESETKARMA.sh
git push -u origin herramientas-reset-karma
```

`-u` incluye archivos no versionados; la ruta limita el almacenamiento al script. `git stash pop` recupera los cambios y elimina la entrada si la aplicación tiene éxito. En caso de conflicto, revisar el estado antes de continuar.

### 1.10. Exclusión de archivos privados

```bash
git check-ignore backend/private_backups/copia.db
```

Comprobar si la ruta está cubierta por reglas de ignorado. No modifica `.gitignore` ni elimina archivos previamente versionados. No publicar bases de datos reales, credenciales, exportaciones del alumnado ni copias privadas.

### 1.11. Exportación de código fuente

Exportación completa del contenido versionado de `develop`:

```bash
git archive --format=zip --output="$HOME/karma-fpgb-develop.zip" develop
```

Paquete selectivo de pruebas:

```bash
git archive --format=zip --prefix=karma-fpgb/ \
  -o karma-fpgb-prueba.zip develop \
  backend frontend instalar.sh arrancar.sh DEPLOY.md
```

Paquete selectivo de distribución:

```bash
git archive --format=zip --prefix=karma-fpgb/ \
  -o karma-fpgb.zip origin/main \
  backend frontend instalar.sh arrancar.sh DEPLOY.md
```

`--format=zip` establece el formato, `--prefix` añade el directorio raíz y `-o`/`--output` selecciona el archivo de salida. Las rutas finales limitan el contenido exportado. Actualizar previamente la referencia remota con `git fetch origin`.

`git archive` no contiene el historial Git ni los cambios sin confirmar. Puede incluir información sensible si está versionada. Revisar siempre el ZIP antes de distribuirlo. Esta guía no se incluye en el paquete selectivo anterior salvo que se añada expresamente `GUIA_GIT_Y_DEPENDENCIAS.md` a sus rutas.

### 1.12. Inventario histórico de operaciones específicas por rama

Las siguientes instrucciones completan las variantes concretas identificadas en el historial. Son referencias documentales, no una secuencia que deba ejecutarse íntegramente.


Cambiar a una rama existente, crearla con `-c` o establecer seguimiento con `--track`.

```bash
git switch develop
git switch feature/cu20-settings-concurrency-20261024
git switch feature/cu17-assignment-integrity-20261024
git switch --track origin/feature/teacher-students-surname-order
git switch --track origin/feature/student-home-gamification
git switch --track origin/feature/admin-level-interval-ux
git switch -c feature/teacher-group-ux
git switch --track origin/comentarios-castellano-develop-9aa2245
git switch main
git switch --track origin/datos-iniciales
git switch -c herramientas-reset-karma
```

Integrar la referencia indicada en la rama activa mediante avance rápido.

```bash
git pull --ff-only origin develop
git pull --ff-only origin feature/cu20-settings-concurrency-20261024
git pull --ff-only origin feature/cu17-assignment-integrity-20261024
git pull --ff-only origin feature/teacher-group-ux
git pull --ff-only origin feature/teacher-students-surname-order
git pull --ff-only origin feature/student-home-gamification
git pull --ff-only
```

Publicar ramas, establecer seguimiento con `-u` o eliminar ramas remotas con `--delete`.

```bash
git push origin feature/cu15-group-activation-20261024
git push origin feature/cu20-settings-concurrency-20261024
git push origin feature/cu17-assignment-integrity-20261024
git push origin --delete feature/teacher-group-ux
git push origin --delete feature/teacher-students-surname-order
git push origin --delete feature/student-home-gamification
git push origin --delete feature/admin-level-interval-ux
git push -u origin feature/teacher-group-ux
git push origin datos-iniciales
git push -u origin herramientas-reset-karma
git push origin develop
```

Eliminar forzosamente ramas locales; comprobar antes la integración.

```bash
git branch -D feature/teacher-group-ux
git branch -D feature/teacher-students-surname-order
git branch -D feature/student-home-gamification
git branch -D feature/admin-level-interval-ux
```

Crear un commit si la comprobación devuelve un estado distinto de cero; también puede activarse ante un error, por lo que se recomienda revisar antes las diferencias.

```bash
git diff --cached --quiet || git commit -m "chore(cu15): sync OpenAPI and TypeScript contracts"
git diff --cached --quiet || git commit -m "chore(cu20): sync API contracts"
git diff --cached --quiet || git commit -m "chore(cu17): sync API contracts"
```

Registrar los cambios seleccionados. Con una ruta explícita, el commit se limita a esa ruta versionada.

```bash
git commit -m "Añade las dependencias de la carga de datos iniciales"
git commit -m "Añade un script auxiliar para reinicializar Karma" -- tools/RESETKARMA.sh
git commit -m "Traduce la aplicación al castellano y documenta la API"
```

## 2. Gestión de paquetes y dependencias

| Nivel | Herramienta | Archivo o ubicación |
| --- | --- | --- |
| Sistema operativo | APT | Repositorios configurados de Ubuntu |
| Backend | Python / pip | `backend/requirements.txt`, `backend/.venv/` |
| Frontend | Node.js / npm | `frontend/package.json`, `frontend/package-lock.json`, `frontend/node_modules/` |

### 2.1. Paquetes de Ubuntu

```bash
sudo apt update
sudo apt upgrade
sudo apt install ripgrep
```

- `apt update`: actualizar índices de paquetes, sin instalar las nuevas versiones.
- `apt upgrade`: actualizar los paquetes instalados según las dependencias y políticas de APT.
- `apt install ripgrep`: instalar la herramienta de búsqueda `rg`.

La actualización del sistema afecta a Ubuntu en su conjunto. Se debe revisar la propuesta de instalación antes de confirmarla.

Búsqueda de referencias a una biblioteca desde `backend`:

```bash
rg -n 'openpyxl' app tests
```

Mostrar coincidencias con números de línea. La búsqueda se limita a `app` y `tests`, por lo que no demuestra que la biblioteca no se utilice en otros directorios.

### 2.2. Entorno virtual Python

Desde la raíz del repositorio:

```bash
source backend/.venv/bin/activate
```

Desde el backend:

```bash
cd ~/karma-fpgb/backend
source .venv/bin/activate
```

La activación selecciona preferentemente el intérprete y las herramientas del entorno virtual para la sesión actual. No crea el entorno ni instala paquetes.

### 2.3. Instalación y comprobación de paquetes Python

Comando histórico para instalar la biblioteca de lectura y escritura de archivos Excel `.xlsx`:

```bash
pip install openpyxl
```

Como variante recomendada, utilizar `python -m pip install openpyxl` para vincular pip al intérprete seleccionado.

| Comando | Finalidad |
| --- | --- |
| `python -m pip freeze` | Enumerar distribuciones instaladas y sus versiones, con las exclusiones predeterminadas de pip. |
| `cat requirements.txt` | Consultar las dependencias declaradas. |
| `cat requirements.txt \| wc -l` | Contar las líneas del archivo de dependencias. |
| `python -m pip freeze \| wc -l` | Contar las líneas de la salida de pip. |
| `python -m pip check` | Detectar dependencias instaladas ausentes o incompatibles. |
| `python -m pip freeze > requirements.txt` | Sobrescribir el archivo de dependencias con la salida de pip. |

La igualdad de los recuentos no demuestra que los paquetes coincidan. El mensaje esperado de `pip check` cuando no encuentra incompatibilidades es `No broken requirements found.`; no se dispone del resultado real de aquella ejecución.

### 2.4. Registro de nuevas dependencias

Procedimiento recomendado a partir de las operaciones históricas:

```bash
cd ~/karma-fpgb/backend
source .venv/bin/activate
python -m pip check
python -m pip freeze > requirements.txt
git diff -- requirements.txt
```

`pip freeze` puede incluir bibliotecas transitivas y herramientas auxiliares. Revisar el archivo antes del commit; no sustituye un análisis de dependencias directas ni constituye por sí solo un bloqueo universal de dependencias para todas las plataformas.

Ejemplo histórico de publicación en la rama `datos-iniciales`:

```bash
cd ~/karma-fpgb
git fetch origin
git switch --track origin/datos-iniciales
git status -sb
git diff HEAD -- backend/requirements.txt
git add backend/requirements.txt
git commit -m "Añade las dependencias de la carga de datos iniciales"
git push origin datos-iniciales
```

Comprobar la rama y las modificaciones antes de preparar el archivo; este ejemplo no implica que la rama siga disponible.

### 2.5. Dependencias del frontend

```bash
cd ~/karma-fpgb/frontend
npm ci
```

Realizar una instalación limpia conforme al archivo de bloqueo. `npm ci` requiere un archivo de bloqueo compatible con `package.json`, elimina previamente `node_modules` si existe y no actualiza los manifiestos de dependencias. Mantener versionado `package-lock.json`. Si el archivo de bloqueo se generó con opciones especiales de resolución de dependencias, conservar también la configuración correspondiente.

Comandos complementarios, que ejecutan scripts y no constituyen instalaciones de paquetes:

| Comando | Finalidad |
| --- | --- |
| `npm run build` | Ejecutar el script de compilación. |
| `npm run lint` | Ejecutar el script de análisis estático. |
| `npm run api:types` | Generar los tipos de la API según el script del proyecto. |
| `npm run dev` | Iniciar el servidor de desarrollo. |
| `npm run dev -- --host 0.0.0.0 --port 5173` | Iniciar Vite escuchando en todas las interfaces, en el puerto 5173. |

La exposición de Vite en la red debe limitarse a entornos de desarrollo autorizados; no constituye un despliegue de producción.

## 3. Instalación desde cero

Los comandos de esta sección son complementarios: no aparecen como tales en el historial analizado. No sustituyen las instrucciones de `DEPLOY.md` ni el procedimiento oficial de `instalar.sh`.

### 3.1. Herramientas básicas

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip
```

Instalar Node.js y npm en versiones compatibles con el frontend. Consultar los requisitos del proyecto antes de seleccionar las versiones; el historial no permite determinar las versiones exactas utilizadas.

### 3.2. Obtención del repositorio

```bash
cd ~
git clone https://github.com/joseblanco-web/karma-fpgb.git
cd karma-fpgb
```

El acceso depende de la visibilidad y permisos del repositorio. Seleccionar la rama apropiada para desarrollo o distribución.

### 3.3. Dependencias del backend

```bash
cd ~/karma-fpgb/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

La actualización de pip mediante `python -m pip install --upgrade pip` es opcional, siempre que resulte compatible con el entorno. Utilizar `deactivate` para salir del entorno virtual.

### 3.4. Dependencias del frontend

```bash
cd ~/karma-fpgb/frontend
npm ci
npm run build
npm run lint
```

### 3.5. Registro de versiones de herramientas

```bash
git --version
python3 --version
python -m pip --version
node --version
npm --version
```

Ejecutar la comprobación de pip con el entorno virtual activo para identificar la instalación correspondiente. Registrar las versiones utilizadas en las pruebas de reproducibilidad.

## 4. Procedimientos de mantenimiento

Los siguientes bloques reorganizan los comandos históricos e incorporan, cuando corresponde, comprobaciones complementarias. Detener cada procedimiento si un paso falla; no ejecutar el siguiente bloque de forma automática.

### 4.1. Sincronización del entorno local

```bash
cd ~/karma-fpgb
git fetch --prune origin
git remote -v
git branch -vv
git status -sb
git rev-parse --short HEAD
git rev-parse --short origin/develop
git rev-list --left-right --count HEAD...origin/develop
```

Verificar que la rama activa es `develop`, que los cambios locales están controlados y que el recuento es `0 0` cuando se pretende una sincronización completa.

### 4.2. Actualización del código y de las dependencias

```bash
cd ~/karma-fpgb
git switch develop
git pull --ff-only origin develop
cd backend
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
cd ../frontend
npm ci
npm run build
npm run lint
```

La instalación sobre un entorno virtual existente no elimina necesariamente paquetes sobrantes. Para una prueba de instalación limpia, utilizar un entorno virtual nuevo. Las migraciones de base de datos se gestionan por separado conforme a la documentación de despliegue.

### 4.3. Pruebas y contratos de la API

```bash
cd ~/karma-fpgb/backend
source .venv/bin/activate
python -m pytest -q --tb=short -x
python -m app.scripts.export_openapi
cd ../frontend
npm run api:types
npm run build
npm run lint
cd ..
bash tools/check_api_contracts.sh
git status -sb
```

`pytest` ejecuta las pruebas con salida reducida, trazas breves y detención ante el primer fallo. La exportación OpenAPI y la generación de tipos permiten mantener los contratos de comunicación entre Python y TypeScript. Revisar y preparar los cambios de `backend/openapi.json` y `frontend/src/api/schema.d.ts` si corresponde. No reutilizar automáticamente los mensajes históricos de commit para cambios distintos.

### 4.4. Comprobación tras una Pull Request

```bash
cd ~/karma-fpgb
git fetch origin
git switch develop
git pull --ff-only origin develop
git status -sb
git log -1 --oneline
git rev-list --left-right --count HEAD...origin/develop
```

Comprobar adicionalmente que la Pull Request se ha fusionado en la rama de destino correcta. La sincronización `0 0` por sí sola no acredita que una Pull Request concreta esté fusionada.

### 4.5. Lista de comprobación para distribución

- [ ] Actualizar las referencias remotas y comprobar el commit seleccionado.
- [ ] Verificar el estado del repositorio y las dependencias declaradas.
- [ ] Ejecutar las pruebas del backend y las comprobaciones del frontend.
- [ ] Generar el ZIP desde la referencia de distribución (véase §1.11).
- [ ] Revisar que no se incluyen datos personales, credenciales ni copias privadas.
- [ ] Comprobar la instalación en un entorno limpio según `DEPLOY.md`.

## 5. Precauciones y errores habituales

| Situación | Corrección o medida preventiva |
| --- | --- |
| `it pull --ff-only` | Error tipográfico registrado. Utilizar `git pull --ff-only`. |
| `cat requirements.txt \| wc-l` | Error tipográfico registrado. Utilizar `cat requirements.txt \| wc -l`. |
| `source .venv/bin/activate` desde la raíz | Activar `backend/.venv/bin/activate` o acceder antes a `backend`. |
| `git branch -D` | Verificar que los cambios se han integrado antes de eliminar. |
| `git restore` | Conservar previamente las modificaciones que no se deban perder. |
| `git pull --ff-only origin <rama>` | Comprobar que la rama activa es la de destino prevista. |
| `git status -sb` sin `fetch` previo | Las referencias remotas locales pueden estar desactualizadas. |
| `pip freeze > requirements.txt` | Sobrescribe el archivo; revisar las diferencias. |
| `npm ci` | Elimina la instalación anterior de `node_modules`. |
| `git archive` | No es una copia completa del repositorio ni de su historial. |
| `git check-ignore` | No demuestra que un archivo no haya sido versionado previamente. |

## 6. Referencias y alcance

Documentación oficial para consultas adicionales:

- [Git — manual de referencia](https://git-scm.com/docs)
- [GitHub — documentación](https://docs.github.com/es)
- [Ubuntu — gestión de paquetes](https://documentation.ubuntu.com/server/how-to/software/package-management/)
- [Python — entornos virtuales](https://docs.python.org/3/library/venv.html)
- [pip — documentación](https://pip.pypa.io/en/stable/)
- [npm — documentación](https://docs.npmjs.com/)
- [Vite — interfaz de línea de comandos](https://vite.dev/guide/cli)

**Fuente primaria:** historial del terminal de desarrollo facilitado para la elaboración de esta guía (`historial.txt`, entradas 938–1937). Se han agrupado comandos repetidos y conservado los nombres históricos de ramas, archivos y mensajes de commit. No se incluye el historial completo, dado que contiene operaciones ajenas al alcance de esta guía.

**Comprobaciones realizadas:** revisión documental del historial y clasificación de comandos. Las variantes complementarias y los procedimientos reorganizados se identifican como tales. No se han ejecutado los comandos sobre el repositorio, comprobado la disponibilidad actual de las ramas, validado una instalación limpia ni consultado en línea los manuales enlazados durante la elaboración de esta guía. Las pruebas funcionales y de despliegue quedan pendientes de ejecución conforme a la versión que se distribuya.
