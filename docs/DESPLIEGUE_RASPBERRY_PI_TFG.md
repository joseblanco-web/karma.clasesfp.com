# Despliegue de Karma FPGB en Raspberry Pi

La aplicación se publica en [karma.clasesfp.com](https://karma.clasesfp.com/). Uvicorn ejecuta FastAPI en la interfaz de bucle invertido, con SQLite como base de datos. Caddy recibe las peticiones del navegador, sirve la interfaz compilada y reenvía las peticiones de la API al backend. El frontend y la API comparten el mismo origen HTTPS.

## DNS dinámico y HTTPS

El registro CNAME de karma.clasesfp.com apunta a jblancov.ddns.net. El nombre DDNS permite que el dominio siga resolviendo si cambia la dirección IP del acceso a Internet. No se verificó desde qué equipo se actualiza el nombre DDNS ni cómo se configura el reenvío de puertos del router.

Se comprobó que HTTP redirige a HTTPS con estado 308 y que el certificado presentado por Caddy corresponde a karma.clasesfp.com y fue emitido por Let's Encrypt.

## Configuración de Caddy

~~~caddyfile
karma.clasesfp.com {
    encode zstd gzip

    handle /api/* {
        reverse_proxy 127.0.0.1:8000
    }

    handle {
        root * /var/www/karma-fpgb
        try_files {path} /index.html
        file_server
    }
}
~~~

La directiva try_files permite abrir rutas de la aplicación de página única. El bloque /api/* conserva esas peticiones en el backend. El servicio karma-fpgb se gestiona mediante systemd. El equipo observado es una Raspberry Pi 3 Model B Plus Rev 1.3 con Debian 12 Bookworm, Caddy 2.11.9, Python 3.11.2 y SQLite 3.40.1.

## Actualización y comprobaciones

Para desplegar v1.4.0 se preparó el código desde la etiqueta pública, correspondiente al commit 197cddb. El frontend se compiló fuera de la Raspberry Pi y se comprobó la huella del archivo transferido. Se detuvo el backend para generar una copia consistente de SQLite y aplicar las migraciones a una copia de trabajo.

| Comprobación | Resultado observado |
| --- | --- |
| Integridad de SQLite y claves foráneas | Correctas antes de activar la revisión nueva |
| Migraciones de Alembic | De 8a9b2c3d4e5f a 91d2a6e5f703 |
| Conservación de los datos | Coincidencia de las filas de las 11 tablas de la aplicación |
| Arranque del backend | Servicio systemd activo y respuesta satisfactoria de /api/health en el puerto local 8000 |
| Publicación por HTTPS | Respuesta de la página principal, del JavaScript compilado y de /api/health a través de Caddy |
| Redirección HTTP | Estado 308 hacia la URL HTTPS |

Las comprobaciones de HTTPS se hicieron contra Caddy en la propia Raspberry Pi, usando el dominio público como nombre del servidor.
