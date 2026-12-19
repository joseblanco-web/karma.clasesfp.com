# Desarrollo de Karma FPGB en Ubuntu-Desarrollo

Esta instalación utiliza Ubuntu 24.04 sobre WSL 2, Vite en el puerto 5173 y FastAPI en el 8000. El repositorio, el entorno Python y la base SQLite residen en el sistema de archivos de Ubuntu-Desarrollo.

## Crear la distribución

En PowerShell, con WSL ya instalado:

```powershell
wsl --install Ubuntu-24.04 --name Ubuntu-Desarrollo --version 2 --no-launch --web-download
wsl -l -v
wsl -d Ubuntu-Desarrollo
```

Ejecuta la primera orden una sola vez. En el primer inicio, crea el usuario de Ubuntu y su contraseña para `sudo`. [Instalación de WSL y alta de usuario](https://learn.microsoft.com/windows/wsl/install)

## Obtener el código

En Ubuntu-Desarrollo:

```bash
sudo apt-get update
sudo apt-get install -y git
cd ~
git clone https://github.com/joseblanco-web/karma.clasesfp.com.git karma-fpgb
cd karma-fpgb
git log -1 --oneline
```

Si los commits que quieres instalar están solo en Ubuntu-Karma, transfiérelos mediante un bundle. En PowerShell, crea una carpeta de intercambio y exporta la rama `main` del repositorio local:

```powershell
New-Item -ItemType Directory -Force C:\Users\Public\KarmaFPGB | Out-Null
wsl -d Ubuntu-Karma --cd /home/falken/karma-fpgb -- git bundle create /mnt/c/Users/Public/KarmaFPGB/karma-main.bundle main
```

Después, desde Ubuntu-Desarrollo, clona el bundle en una carpeta nueva y configura el remoto del proyecto:

```bash
cd ~
git clone --branch main /mnt/c/Users/Public/KarmaFPGB/karma-main.bundle karma-fpgb
cd karma-fpgb
git remote set-url origin https://github.com/joseblanco-web/karma.clasesfp.com.git
git log -1 --oneline
```

Elige una de las dos formas de clonar. El bundle incluye los commits de `main`. Se generan un nuevo entorno y una nueva base de datos en la instalación de desarrollo.

## Instalar y arrancar

Detén primero la evaluación con `Ctrl+C` en su terminal. Detén también cualquier otra copia de Karma que ocupe los puertos 8000 o 5173 en Windows.

Desde `~/karma-fpgb`:

```bash
bash instalar.sh --dev --sin-demo
bash arrancar.sh --dev
```

El instalador configura Python 3.12 y Node.js 22, instala dependencias y solicita los datos de la primera cuenta administradora. Usa una contraseña de al menos 12 caracteres. Para cargar datos de demostración en una instalación nueva, ejecuta `bash instalar.sh --dev` sin `--sin-demo`. Uvicorn y Vite recargan cambios en el código durante el desarrollo.

Abre la [aplicación](http://127.0.0.1:5173/) desde Windows. Vite reenvía `/api` a FastAPI. Puedes comprobarlo en el [endpoint de salud a través de Vite](http://127.0.0.1:5173/api/health). [Swagger](http://127.0.0.1:8000/docs) está en el puerto del backend.

### Arrancar desde PowerShell en una ventana aparte

Con Karma ya instalado, ejecuta estas órdenes en PowerShell. La primera detiene los servidores si los habías iniciado en segundo plano. Si tu usuario de Ubuntu es distinto, sustituye `falken` por su nombre en ambas rutas.

```powershell
wsl -d Ubuntu-Desarrollo --cd /home/falken/karma-fpgb -- bash desarrollo.sh stop
Start-Process wsl.exe -ArgumentList "-d Ubuntu-Desarrollo --cd /home/falken/karma-fpgb -- bash arrancar.sh --dev"
```

La ventana nueva muestra los registros de Uvicorn y Vite y mantiene ambos servidores en primer plano. Abre [Karma en el puerto 5173](http://127.0.0.1:5173/). Para detenerlos, pulsa **Ctrl+C en la ventana nueva donde ves los registros**.

Para gestionar los servidores en segundo plano usa `bash desarrollo.sh start`, `bash desarrollo.sh status` y `bash desarrollo.sh stop`. Consulta la [guía de desarrollo](DESARROLLO.md) para ver cómo revisar sus registros.
