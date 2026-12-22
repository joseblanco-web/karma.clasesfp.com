# Piloto de internacionalización de Karma FPGB

## Texto propuesto para la memoria

### 3.8.1 Internacionalización de la interfaz

Karma FPGB incorpora un piloto de internacionalización con castellano y valenciano en el inicio de sesión, incluida la pantalla de cambio obligatorio de contraseña, el menú de navegación y la gestión de grupos y asignaciones docentes. La interfaz React utiliza i18next y su integración react-i18next para resolver textos mediante claves estables en catálogos JSON. El selector aplica el idioma de forma inmediata y recuerda la preferencia en el navegador. El castellano se utiliza como idioma inicial y como respaldo si falta una traducción [50].

El idioma valenciano se identifica mediante la etiqueta ca-valencia. El registro de subtags lingüísticos de IANA reconoce valencia como variante con prefijo ca [51]. El atributo lang del documento se actualiza al seleccionar el idioma.

Los errores de negocio del piloto se identifican con códigos estables, como GROUP_HAS_DEPENDENCIES. FastAPI conserva el mensaje en castellano en el contrato de error existente y React presenta la traducción asociada al código. El piloto no requiere migraciones SQLite. Los nombres, las conductas almacenadas y los movimientos históricos conservan su contenido original. La traducción de los catálogos editables queda como una ampliación posterior.

### Referencias bibliográficas

Numeración a partir de la referencia [49] de la versión 9.01 de la memoria.

- **[50]** i18next, «useTranslation (hook)», documentación oficial de react-i18next. [Consulta en línea](https://www.i18next.com/react/latest/usetranslation-hook).
- **[51]** Internet Assigned Numbers Authority (IANA), «Language Subtag Registry», entrada de la variante valencia. [Consulta en línea](https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry).

### Texto breve para 3.9 Pruebas y validación del sistema

El piloto se verificó en Ubuntu-Karma con bases SQLite temporales. Las comprobaciones incluyeron el cambio de idioma, la persistencia de la preferencia en el navegador, el atributo lang, el renderizado de los formularios y la asociación de errores de negocio con el catálogo de traducciones. Pasaron 196 pruebas del backend y se compiló el frontend. La base local conservó la misma huella SHA-256.
