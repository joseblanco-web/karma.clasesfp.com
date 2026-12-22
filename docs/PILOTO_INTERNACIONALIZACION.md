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

## Cobertura comprobada tras la ampliación del panel

La interfaz compartida de acceso y navegación, las vistas revisadas de Administración y la clasificación de grupo usan los catálogos de React en castellano y valenciano. La preferencia se guarda en el navegador. El nombre de un grupo, los alias, los niveles, las conductas y las observaciones proceden de los datos guardados y se muestran en su idioma original.

| Rol | Vistas cubiertas por el catálogo |
|---|---|
| Profesorado | Mis grupos, listado y ficha del alumnado, estadísticas, registro individual y múltiple de karma, anulación y diálogos de exportación. |
| Alumnado | Resumen de inicio, Mi karma, historial, evolución y cambio de alias. |
| Ambos | La vista compartida de clasificación tiene textos localizados, incluido el modo proyector. |

La auditoría de cada flujo debe incluir los textos JSX, los atributos de accesibilidad y de ayuda, los formatos de fechas y números, los estados vacíos, la validación y los avisos después de las operaciones. Los CSV que genera el servidor merecen una comprobación propia, porque sus cabeceras no pasan por React.

## Contrato de errores e idioma

FastAPI proporciona ⟨error.code, error.message⟩ y mantiene el campo detail por compatibilidad. React traduce los códigos de negocio que tienen una entrada en el catálogo, como GROUP_HAS_DEPENDENCIES y ASSIGNMENT_HAS_ACTIVITY. La cobertura de errores es parcial. Las vistas traducen los mensajes de la API conocidos por el catálogo y muestran el detalle original para los demás. Un error 422 puede incluir el tipo de error por campo y el texto generado por Pydantic.

El idioma se decide en React. FastAPI emite códigos y mensajes de respaldo, sin negociación de idioma ni catálogos bilingües en el servidor. Para ampliar la cobertura conviene asignar códigos de negocio específicos, trasladarlos hasta la vista y resolverlos en el catálogo. Las pruebas deben comprobar el mensaje visible en ambos idiomas, además del estado HTTP y del código.
