# Karma FPGB — Despliegue desde una copia local

Para instalar desde GitHub con los datos de evaluación, sigue el [README](../README.md). Esta guía parte de un repositorio ya clonado en Ubuntu 24.04 LTS. Ejecuta los comandos desde la raíz del proyecto con un usuario normal con acceso a `sudo`.

## Instalación sin datos de demostración

Detén los servicios y haz una copia de seguridad si ya hay datos. Deja libres los puertos 8000 y 5173.

```bash
bash instalar.sh --sin-demo
```

El [instalador](../instalar.sh) prepara Python 3.12 y Node.js 22 (mínimo 22.12), instala las dependencias, crea `backend/.env` si falta y aplica migraciones. Si no hay administrador, solicita sus datos. La opción `--sin-demo` omite las importaciones y conserva los datos de demostración que ya existan.

Para una copia nueva con datos de evaluación, usa `bash instalar.sh` en lugar del comando anterior. Requiere los importadores y ambos libros de cálculo de `tools/`.

## Arranque

```bash
bash arrancar.sh
```

Abre la [aplicación](http://127.0.0.1:5173) y comprueba el [estado del backend](http://127.0.0.1:8000/api/health). Pulsa `Ctrl+C` para detener ambos servidores. Para trabajar en segundo plano, consulta la [guía de desarrollo](DESARROLLO.md).

## Archivos ZIP

Un ZIP de código permite revisar una revisión concreta. Para completar la instalación utiliza un clon de Git. El instalador ejecuta `git rev-parse HEAD` al registrar las evidencias y un ZIP carece del historial necesario.
