# Evaluación de Karma FPGB en Ubuntu-Evaluacion

Esta instalación ejecuta el ZIP de evaluación en Ubuntu 24.04 sobre WSL 2. La aplicación, la API y su documentación estarán disponibles en el puerto 8000 de Windows.

Si los puertos predeterminados están ocupados, consulta [cómo elegir puertos alternativos](../README.md#puertos-alternativos).

## Crear la distribución

En PowerShell, con WSL ya instalado:

```powershell
wsl --install Ubuntu-24.04 --name Ubuntu-Evaluacion --version 2 --no-launch --web-download
wsl -l -v
wsl -d Ubuntu-Evaluacion
```

Ejecuta la primera orden una sola vez. En el primer inicio, crea el usuario de Ubuntu y su contraseña cuando te lo pida. Esa contraseña se usa con `sudo`. [Instalación de WSL y alta de usuario](https://learn.microsoft.com/windows/wsl/install)

## Copiar y verificar el ZIP

Descarga la última entrega publicada desde la [carpeta evaluacion del repositorio](https://github.com/joseblanco-web/karma.clasesfp.com/tree/main/evaluacion). En cada publicación se sustituyen juntos el ZIP y su huella, conservando los nombres de ambos archivos.

En el portátil de evaluación, guarda juntos los dos archivos de la entrega, el ZIP y su huella. Por ejemplo, copia ambos en la carpeta Windows «C:/Users/Public/KarmaFPGB/evaluacion». Desde Ubuntu-Evaluacion, prepara una carpeta nueva para la entrega y verifica el archivo.

~~~bash
sudo apt-get update
sudo apt-get install -y unzip
mkdir ~/karma-entrega-0b961fb
cd ~/karma-entrega-0b961fb
cp /mnt/c/Users/Public/KarmaFPGB/evaluacion/karma-fpgb-PEC3.zip{,.sha256} .
sha256sum -c karma-fpgb-PEC3.zip.sha256
~~~

El resultado debe ser `karma-fpgb-PEC3.zip: OK`. Si falla, vuelve a copiar ambos archivos antes de extraerlos. Para la entrega de ejemplo de esta guía, generada desde 0b961fb, la huella es:

~~~text
32e64ad8c22838c5a8a0f0f83e859088b6648ba8a6fd5019fca9df83acb8f396
~~~

Después de verificar la huella, extrae el ZIP y consulta su archivo de revisión.

~~~bash
unzip karma-fpgb-PEC3.zip
cd karma-fpgb
cat REVISION
~~~

Si estás probando la entrega de ejemplo, debe mostrar `0b961fbc5f00e52b1c60da3221610cf8571da634`. Incluye la guía pública de despliegue actualizada. Si has descargado una entrega posterior, verifica la huella con el archivo que venía junto al ZIP y contrasta REVISION con el commit anunciado para esa entrega.

## Instalar y arrancar

Antes de arrancar la evaluación, detén los servidores de Karma en otras distribuciones. Si están gestionados por `desarrollo.sh`, entra en su repositorio y ejecuta `bash desarrollo.sh stop`. Si se ejecutan en primer plano, pulsa `Ctrl+C` en su terminal. De este modo, Windows dirige el puerto 8000 al entorno que quieres probar.

En Ubuntu-Evaluacion, ejecuta la instalación inicial desde la carpeta del proyecto:

```bash
cd ~/karma-entrega-0b961fb/karma-fpgb
bash instalar.sh --eval
```

Ejecuta el instalador como usuario normal. En la primera instalación, indica el correo, nombre, apellidos y contraseña del administrador de Karma. Usa un correo distinto al de las cuentas de demostración y una contraseña de al menos 12 caracteres. La instalación crea la base SQLite, aplica las migraciones e importa los datos de demostración automáticamente. Para cargar la demo, ejecuta el comando tal como aparece arriba, con solo la opción `--eval`. Espera al mensaje «Instalación completada».

### Arrancar desde la carpeta del proyecto

Una vez instalado, ejecuta este comando desde `~/karma-entrega-0b961fb/karma-fpgb` cada vez que quieras iniciar la evaluación:

```bash
bash arrancar.sh --eval
```

Los registros aparecen en la misma terminal de Ubuntu. Pulsa **Ctrl+C en esa terminal** para detener Karma.

Abre la [aplicación](http://127.0.0.1:8000/) desde Windows. También están disponibles [Swagger](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) y el [estado de la API](http://127.0.0.1:8000/api/health). Entra con la cuenta administrativa y completa el cambio de contraseña. El instalador autoriza el origen local `http://127.0.0.1:8000` en instalaciones nuevas.

Para comprobar la carga inicial, abre **Académico** y verifica que hay **1 grupo, 17 estudiantes y 17 matrículas**. La demo incluye **166 movimientos de karma**. Comprueba también que el estado de la API devuelve `status: ok`.

### Arrancar desde PowerShell en una ventana aparte

Con Karma ya instalado, ejecuta esta orden en PowerShell. Si tu usuario de Ubuntu es distinto, sustituye `falken` por su nombre en la ruta.

```powershell
Start-Process wsl.exe -ArgumentList "-d Ubuntu-Evaluacion --cd /home/falken/karma-entrega-0b961fb/karma-fpgb -- bash arrancar.sh --eval"
```

La ventana nueva muestra los registros de Uvicorn y mantiene el servidor en primer plano. Para detenerlo, pulsa **Ctrl+C en la ventana nueva donde ves los registros**.

## Continuar el desarrollo desde el ZIP

El ZIP también incluye el código fuente del backend y del frontend. Si quieres modificarlo desde Ubuntu-Evaluacion, detén primero el servidor de evaluación con **Ctrl+C**. Desde la misma carpeta del proyecto, ejecuta:

```bash
bash instalar.sh --dev --sin-demo
bash arrancar.sh --dev
```

La primera orden prepara Node.js y las dependencias de desarrollo. `--sin-demo` omite la importación de datos de demostración. La segunda inicia Uvicorn y Vite. Abre [Karma en el puerto 5173](http://127.0.0.1:5173/) y pulsa **Ctrl+C en la terminal de arranque** para detener ambos servidores.

**Evaluación y desarrollo usan la misma base SQLite** (`backend/karma_fpgb.db`) cuando arrancas desde esta carpeta. Los cambios en los datos realizados en un modo se verán al volver al otro. Para regresar a evaluación, detén desarrollo y ejecuta `bash arrancar.sh --eval`. Si prefieres trabajar con Git y una base separada, sigue la [guía de Ubuntu-Desarrollo](WSL_DESARROLLO.md).

## Cargar los datos de demostración después de instalar

Aplica este paso solo si instalaste con `--sin-demo` y la base de evaluación sigue vacía de datos de trabajo. El instalador conserva la cuenta administradora y bloquea la carga si detecta usuarios o datos de trabajo.

Detén Karma y repite la [instalación inicial](#instalar-y-arrancar) desde la carpeta del proyecto. Si prefieres lanzar solo esa instalación desde PowerShell, ajusta el nombre del usuario de Ubuntu en esta orden:

~~~powershell
wsl -d Ubuntu-Evaluacion --cd /home/falken/karma-entrega-0b961fb/karma-fpgb -- bash instalar.sh --eval
~~~

Cuando termine, sigue cualquiera de los dos métodos de arranque descritos arriba.
