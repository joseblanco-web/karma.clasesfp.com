# Karma TFG — Despliegue a partir del código

Guía para ejecutar la aplicación en local con Ubuntu 24.04 LTS (nativo o WSL). Necesitas Bash,
Python 3.12 con `venv` y Node.js 22.12 o posterior con npm.

## Primera instalación

Entra en la carpeta del proyecto que has clonado o descomprimido y ejecuta:

```bash
bash instalar.sh --sin-demo
```

El instalador descarga las dependencias, crea un `backend/.env` privado si
falta y aplica las migraciones a `backend/karma_fpgb.db`. En una instalación
nueva te pide el correo, el nombre, los apellidos y la contraseña inicial
del administrador. Al volver a instalar se conservan la configuración local,
la base de datos y la cuenta existente.

## Arranque

Desde la misma carpeta, ejecuta:

```bash
bash arrancar.sh
```

Abre la [aplicación](http://127.0.0.1:5173) e inicia sesión con la cuenta
administradora. La aplicación solicita cambiar la contraseña en el primer
acceso. Puedes comprobar que el backend responde en el
[endpoint de salud](http://127.0.0.1:8000/api/health).

Pulsa `Ctrl+C` en la terminal para detener ambos servidores. En los arranques
posteriores basta con ejecutar `bash arrancar.sh`.

## ZIP de entrega

Desde una copia Git del repositorio, una vez que estos archivos estén en
`main`, puedes generar un ZIP con el código y esta guía:

```bash
git fetch origin
git archive --format=zip --prefix=karma-fpgb/ \
  -o karma-fpgb.zip origin/main backend frontend instalar.sh arrancar.sh DEPLOY.md
```

El ZIP se construye con los archivos versionados de esas rutas. Las
herramientas de importación y los Excel de ejemplo de `tools/` quedan fuera.
