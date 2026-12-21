# Arranque, versión y modo de desarrollo

**Estado:** disponible desde v1.10.0. No es el modo debug de Flask ni cambia el servidor local.

## Fuente única y detección

`gelm/version.txt` contiene la versión base de la entrega. No se escribe el sufijo de desarrollo en ese archivo ni se reescribe al cambiar de rama. En ejecución desde Python, GELM consulta una vez al arrancar el checkout que contiene su propio código, no el directorio desde donde se lanzó el comando. No consulta ningún servidor Git; funciona igual con Bitbucket. La tabla usa la base 1.10.0 como ejemplo; con la base 1.10.1 una rama de desarrollo muestra **1.10.1-dev**.

| Origen | Versión visible | Modo y vista previa por defecto |
|---|---|---|
| Rama distinta de `main` | `1.10.0-dev` | Desarrollo; vista previa activa. |
| `main` sin cambios en archivos versionados | `1.10.0` | Estable; vista previa desactivada. |
| `main` con cambios versionados sin confirmar | `1.10.0-dev` | Desarrollo; identifica los cambios y activa la vista previa. |
| HEAD separado en el tag exacto `v1.10.0`, sin cambios | `1.10.0` | Estable; identifica tag y commit. |
| HEAD separado sin ese tag | `1.10.0-dev` | Desarrollo; identifica HEAD separado y commit. |
| Código fuente sin metadatos Git, Git ausente o consulta fallida | `1.10.0-dev` | Desarrollo; indica origen sin información o sin verificar y registra un aviso. No presupone que sea estable. |
| Ejecutable empaquetado | Versión base incluida en el paquete | No consulta Git ni depende de ramas del equipo. Vista previa desactivada. |

Una versión base de candidata, como `1.10.0-rc.1`, se identifica como **Prelanzamiento**, no como estable. Una rama de desarrollo sobre esa base muestra `1.10.0-rc.1.dev`.

Los archivos no versionados no convierten un `main` limpio en desarrollo. Esto evita que carpetas privadas locales alteren la identificación; no se leen ni se publican sus contenidos. La detección sirve para identificar la ejecución, no certifica que un tag se haya publicado en el remoto ni que existan ejecutables. Si se cambia de rama o se actualiza el código, hay que reiniciar GELM.

## Arrancar desde la shell

En Windows, desde el repositorio:

```powershell
.\venv\Scripts\python.exe -m gelm
```

La consola indica la versión con su sufijo, **Desarrollo**, **Estable** o **Prelanzamiento**, origen, rama/tag y commit cuando están disponibles, existencia de cambios sin confirmar, estado de la vista previa, URL y ruta de datos.

La misma información de versión y origen aparece al pie de la barra lateral y en **Configuración → Versión y actualizaciones**. Las nuevas copias completas registran la versión de ejecución, incluido el sufijo de desarrollo; las copias anteriores conservan su metadato original.

**El modo desarrollo no aísla los datos.** Si no se indica `--datos`, se abre el almacén habitual y las acciones ordinarias siguen guardando cambios. Para pruebas aisladas:

```powershell
.\venv\Scripts\python.exe -m gelm --datos "C:\ruta\GELM-pruebas"
```

La aplicación aplica las migraciones habituales al almacén elegido. Para probar una rama con migraciones sobre datos propios, cerrar GELM y guardar primero una copia completa.

## Avanzar de día

En desarrollo aparece automáticamente **Avanzar un día** en Focus Now. En `main` o con el ejecutable puede habilitarse expresamente:

```powershell
.\venv\Scripts\python.exe -m gelm --vista-previa
```

La vista previa muestra las señales de la fecha seleccionada sobre los datos existentes. **Es solo lectura**: no cambia el reloj real, no guarda el avance, no crea ocurrencias futuras de Tareas automáticas ni realiza acciones sobre las tareas. **Volver a hoy** vuelve a la fecha local real. La interfaz la identifica como **Vista previa · Solo lectura**.

Por tanto, avanzar tres meses no sirve para materializar nuevas tareas automáticas: estas se generan por el día real al utilizar las páginas ordinarias. Las pruebas de calendario usan relojes controlados y bases temporales, no alteran el reloj del equipo ni los datos personales.

## Integración y release

Integrar una rama mediante PR conserva la versión base prevista en `main`; al arrancar ese checkout limpio se ve automáticamente como **Estable**, por ejemplo **1.10.0 · Estable**. No se crea una release por cambiar de rama ni por arrancar la aplicación.

La publicación se hace cuando la solicite el usuario, siguiendo el [flujo de versionado y publicación](../WORKFLOW.md#versionado-y-publicación), mediante tag remoto en Bitbucket. No requiere ejecutables ni GitHub Release. Los enlaces a GitHub en Configuración conservan el acceso a ejecutables históricos, no comprueban las nuevas versiones de código.

El [filtro de pendientes de la lista de comprobación](tareas/filtrar-lista-comprobacion.md) está disponible desde v1.10.1.
