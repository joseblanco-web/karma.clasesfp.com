# Karma FPGB — Instalación desde una copia local

Para instalar el ZIP de evaluación, sigue el [README](../README.md). Esta guía parte de un repositorio ya clonado en Ubuntu 24.04 LTS.

Desde la raíz del repositorio, con los puertos 8000 y 5173 libres, ejecuta:

```bash
bash instalar.sh --dev --sin-demo
bash arrancar.sh --dev
```

El instalador prepara Python 3.12 y Node.js 22, crea `backend/.env` si falta y aplica las migraciones. Si no hay administrador, solicita sus datos. La opción `--sin-demo` omite las importaciones y conserva los datos existentes. Para cargar datos de demostración en una instalación nueva, usa `bash instalar.sh --dev`.

Abre la [aplicación](http://127.0.0.1:5173) y comprueba el [estado del backend](http://127.0.0.1:8000/api/health). Pulsa `Ctrl+C` para detener ambos servidores. Para trabajar en segundo plano, consulta la [guía de desarrollo](DESARROLLO.md).
