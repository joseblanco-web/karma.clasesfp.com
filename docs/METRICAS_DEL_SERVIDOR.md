# Métricas del servidor en Administración

En **Configuración**, la tarjeta **Estado del servidor** consulta cada cinco segundos el endpoint administrativo /api/admin/system-settings/metrics. El sondeo se pausa cuando la pestaña queda oculta y se cancela al salir de la vista. Las últimas 36 muestras se guardan en memoria en el navegador. El sondeo no renueva la sesión.

FastAPI lee métricas agregadas de /proc en Linux, incluidas las máquinas virtuales Linux, WSL 2 y Raspberry Pi OS o Debian. La primera muestra de CPU establece la referencia. Los valores que no pueden leerse aparecen como no disponibles. Se cuentan procesos visibles y sockets TCP por estado, sin publicar direcciones, puertos remotos ni argumentos. Los recuentos corresponden al espacio de red visible del backend, no a las peticiones externas recibidas por Caddy.

## Selección del diagrama

- **Desarrollo.** arrancar.sh --dev y desarrollo.sh declaran Vite como servidor de desarrollo y proxy de la API.
- **Evaluación.** KARMA_SERVE_FRONTEND=1 indica que FastAPI sirve también la interfaz compilada.
- **Raspberry Pi con Caddy.** Si Caddy sirve el frontend y actúa de proxy, declara KARMA_RUNTIME_MODE=caddy en el entorno del servicio systemd del backend, por ejemplo con Environment=KARMA_RUNTIME_MODE=caddy en un drop-in bajo [Service].
- **Backend sin perfil declarado.** La vista muestra el recorrido genérico de la API y SQLite. El diagrama describe la configuración declarada, sin sondear procesos externos.
