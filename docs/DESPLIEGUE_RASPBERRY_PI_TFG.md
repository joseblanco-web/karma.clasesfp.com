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

### Despliegue inicial desde el repositorio público en v1.4.0

El 22 de diciembre de 2026 se actualizó a v1.4.0 (commit 197cddb23267a11cb39679ed9e3086182659dca4), usando código del repositorio público joseblanco-web/karma.clasesfp.com. Se verificó el entregable SHA-256 y su revisión, se preparó una instalación de staging y se transfirió el frontend compilado. Tras detener el backend se generó una copia SQLite y se migró otra copia de 8a9b2c3d4e5f a 91d2a6e5f703. Se verificaron integridad, claves foráneas y conservación de datos de las 11 tablas anteriores. Tras la publicación se comprobaron systemd, API local y entrega de HTML y JavaScript mediante HTTPS contra Caddy.

![Flujo de actualización, migración y recuperación de v1.4.0](imagenes/raspberry-pi-flujo-despliegue.png)

### Actualización a v1.5.0 y perfil de Caddy

La Raspberry Pi se actualizó a [v1.5.0](https://github.com/joseblanco-web/karma.clasesfp.com/tree/v1.5.0), commit ec4de2b36a73a4dbe5982919f89ad08eead9a2dd. El frontend se compiló en Ubuntu-Karma y se verificó la huella SHA-256 del archivo transferido. Con el backend detenido se realizó una copia consistente de SQLite y se comprobaron su integridad y sus claves foráneas. La base desplegada coincidía byte a byte con la copia antes del arranque. Alembic ya estaba en 91d2a6e5f703 y no había migraciones pendientes.

Se declaró el perfil de producción mediante una configuración adicional de systemd para el servicio del backend:

~~~ini
[Service]
Environment=KARMA_RUNTIME_MODE=caddy
~~~

El panel **Configuración → Estado del servidor** consulta el endpoint administrativo de métricas cada cinco segundos y utiliza el perfil declarado para elegir el diagrama. En ese perfil, Caddy sirve la interfaz estática y reenvía las peticiones de API a FastAPI. Los recuentos de conexiones TCP corresponden al entorno visible por el backend.

| Comprobación | Resultado |
| --- | --- |
| Arranque | Servicio systemd activo y respuesta satisfactoria de /api/health en el backend local. |
| HTTPS a través de Caddy | Se comprobó desde la Raspberry Pi la entrega del HTML, del JavaScript de v1.5.0 y de /api/health, usando el dominio público como nombre del servidor. |
| Perfil de métricas | Se verificó la variable caddy en el proceso activo y el recolector devolvió el perfil caddy en Linux. |
| Control de acceso | La ruta de métricas devolvió HTTP 401 sin sesión. La visualización con una sesión administradora quedó fuera de esa comprobación en producción. |

### Actualización a v1.6.0 e internacionalización

La Raspberry Pi se actualizó a [v1.6.0](https://github.com/joseblanco-web/karma.clasesfp.com/tree/v1.6.0), commit 1e5c7b8155d81881bd1f7022c413d8a35880d599. El frontend se compiló en Ubuntu-Karma a partir de ese commit y se transfirió a la Raspberry Pi. Antes de publicar el cambio se guardaron copias de SQLite, de la configuración y del frontend anterior. La revisión no introdujo cambios en el backend ni migraciones, por lo que la actualización se realizó con el servicio de API en marcha.

El selector permite usar la interfaz en castellano o valenciano. Para profesorado, la ampliación cubre Mis grupos, ficha del alumnado, estadísticas, registro individual y múltiple de karma, anulaciones y diálogos de exportación. Para alumnado, cubre Mi karma, su historial y evolución, y el cambio de alias. También se localizaron avisos de validación y mensajes conocidos de la API. El detalle original se conserva como respaldo para errores sin traducción. Los textos guardados y las cabeceras de los CSV generados por el servidor conservan su idioma de origen. El [documento de internacionalización](PILOTO_INTERNACIONALIZACION.md) describe la cobertura y el contrato de errores.

| Comprobación | Resultado |
| --- | --- |
| Revisión desplegada | La Raspberry Pi quedó en el commit asociado a la etiqueta v1.6.0. |
| Copia de seguridad | La copia de SQLite superó la comprobación de integridad previa a la publicación. |
| Servicios y HTTPS | Caddy y el backend estaban activos. El dominio público sirvió el HTML actualizado y /api/health devolvió estado ok por HTTPS. |
| Frontend publicado | El JavaScript descargado mediante Caddy coincidió byte a byte con el compilado. Se comprobó que incluía textos en castellano y valenciano. |
| Pruebas por rol | Los recorridos con sesiones de profesorado y alumnado se probaron en desarrollo. En producción se verificaron la API y los recursos servidos. |

## Alcance y trabajo futuro
Las comprobaciones HTTPS con resolución forzada a loopback no acreditan acceso desde una red externa. El mecanismo de rollback se incorporó al procedimiento, pero no se dispone de una prueba de recuperación controlada. Quedan pendientes la automatización de copias, la independencia del entorno virtual, la renovación TLS y las pruebas funcionales completas. No se incluyen cuentas, direcciones LAN ni rutas privadas.

## Fuentes
Registros de despliegue de v1.4.0, v1.5.0 y v1.6.0, comprobaciones en la Raspberry Pi y capturas de configuración del router aportadas para v1.4.0. [Repositorio público de Karma FPGB](https://github.com/joseblanco-web/karma.clasesfp.com).
