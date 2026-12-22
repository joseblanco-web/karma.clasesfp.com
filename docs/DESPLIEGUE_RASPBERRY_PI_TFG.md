# Despliegue de Karma FPGB en Raspberry Pi
## Contexto y arquitectura
Karma FPGB se ha desplegado sobre una Raspberry Pi 3 Model B+ con Debian 12 y arquitectura ARM de 64 bits. El backend utiliza Python 3.11.2, FastAPI y Uvicorn; la persistencia se realiza con SQLite y las migraciones se gestionan mediante Alembic. systemd mantiene el proceso del backend, que escucha exclusivamente en 127.0.0.1:8000. Caddy sirve el frontend React compilado, reenvía las peticiones /api/* y proporciona HTTPS bajo un mismo origen. Las rutas de navegación SPA recurren a index.html cuando no existe el archivo solicitado.

![Arquitectura de producción desde el navegador hasta SQLite](imagenes/raspberry-pi-arquitectura.png)

### Configuración de Caddy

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

## Red y seguridad
El CNAME de karma.clasesfp.com apunta a jblancov.ddns.net, un nombre DDNS de No-IP. El cliente DDNS está configurado en el router DIGI. Las reglas NAT activadas trasladan los puertos 80 TCP y 443 TCP/UDP al servidor. UFW controla el tráfico. Se observó una redirección HTTP 308 y un certificado Let's Encrypt (YE2), válido desde el 26 de octubre de 2026 hasta el 24 de enero de 2027. La renovación posterior no se ha verificado. El puerto interno del backend no se expone directamente. Pi-hole y OpenVPN coexisten como servicios independientes.

## Separación de entornos
Desarrollo: Ubuntu sobre WSL, Vite en 5173 y backend en 8000. Evaluación: Ubuntu 24.04, Python 3.12 y frontend compilado servido por FastAPI. Producción: Debian 12, Python 3.11.2, frontend estático servido por Caddy y backend gestionado por systemd. La compilación se realiza en Ubuntu-Karma, no en la Raspberry Pi durante la actualización documentada.

## Actualización y validación
El 22 de diciembre de 2026 se actualizó a v1.4.0 (commit 197cddb23267a11cb39679ed9e3086182659dca4), usando código del repositorio público joseblanco-web/karma.clasesfp.com. Se verificó el entregable SHA-256 y su revisión, se preparó una instalación de staging y se transfirió el frontend compilado. Tras detener el backend se generó una copia SQLite y se migró otra copia de 8a9b2c3d4e5f a 91d2a6e5f703. Se verificaron integridad, claves foráneas y conservación de datos de las 11 tablas anteriores. Tras la publicación se comprobaron systemd, API local y entrega de HTML y JavaScript mediante HTTPS contra Caddy.

![Flujo de actualización, validación y recuperación](imagenes/raspberry-pi-flujo-despliegue.png)

## Alcance y trabajo futuro
Las comprobaciones HTTPS con resolución forzada a loopback no acreditan acceso desde una red externa. El mecanismo de rollback se incorporó al procedimiento, pero no se dispone de una prueba de recuperación controlada. Quedan pendientes la automatización de copias, la independencia del entorno virtual, la renovación TLS y las pruebas funcionales completas. No se incluyen cuentas, direcciones LAN ni rutas privadas.

## Fuentes
Registro del despliegue v1.4.0, inventario del servidor y capturas de configuración del router aportados el 22/12/2026. Repositorio: https://github.com/joseblanco-web/karma.clasesfp.com . La redacción refleja las evidencias aportadas; no se ha ejecutado una nueva verificación.
