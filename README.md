# GELM

GELM es una herramienta personal para dirigir la atención sobre trabajo, objetivos, compromisos y personas.

> ¿Qué requiere mi atención ahora?

**Versión: v1.15.0**, con [Personas y agenda unificada](docs/05_modules/personas.md), corpus funcional consolidado y proceso documental proporcional. Entrega de código mediante tag en Bitbucket y, como cierre excepcional, una [última release con ejecutables en GitHub](https://github.com/jorgeas80/gelm/releases/tag/v1.15.0).

**Repositorio principal:** `ssh://git@nav-bitbucket.gmv.com:7999/gelm/gelm.git`. Después de la última publicación excepcional v1.15.0 en GitHub, el desarrollo continúa en Bitbucket y las versiones nuevas no requieren ejecutables. GitHub conserva el histórico. [Acuerdo y resultado del traslado](docs/WORKFLOW.md#repositorio-y-migración).

## Qué puedes hacer

| Capacidad | Uso y referencia |
|---|---|
| Tareas y Focus Now | Compromiso, prioridad, estado, elementos y motivos de atención. [Reglas y recorridos](docs/02_discovery/features/FEAT-01-tareas-focus-now/feature.md), [casos de uso](docs/05_modules/tareas/casos-de-uso/README.md). |
| Lista de comprobación | Previsiones, requisitos, completado y retirada; [filtrar pendientes](docs/05_modules/tareas/filtrar-lista-comprobacion.md). |
| Seguimiento | Asunto abierto sin prioridad ni vencimiento. **Añadir nota**, con próxima revisión opcional, o cerrar sin nota. No tiene controles aislados de aplazamiento, fecha o estado de trabajo. [Contrato vigente](docs/05_modules/seguimiento.md). |
| Fichas organizadas | Detalle conserva lo esencial y la lista; el contexto está en pestañas. [Navegación](docs/05_modules/seguimiento.md#pestañas-de-tareas-y-seguimientos). |
| Relaciones | Varias [personas de referencia](docs/05_modules/personas-referencia.md), [eventos](docs/05_modules/seguimiento.md#eventos-desde-la-tarea-o-el-seguimiento--v1121), [Memoria](docs/05_modules/memoria-vinculos.md) y [objetivo opcional](docs/05_modules/tareas/vinculos-objetivos.md), sin duplicar registros. |
| Reapertura | [Retomar tareas y seguimientos](docs/05_modules/tareas/reabrir-tareas-seguimientos.md) conservando cierres, marcados y relaciones, sin reactivar avisos antiguos. |
| Recordatorios | Atención, cambio de fecha, descarte e historial compartidos. Fecha opcional con persona y sin tarea como destino. [Reglas](docs/05_modules/recordatorios.md). |
| Personas, desde v1.15.0 | Un único tema/recordatorio por intención: **Qué quieres hablar** y **Recordarme el**, opcional. Sin listas redundantes de tareas y seguimientos. [Recorridos y migración](docs/05_modules/personas.md). |
| Objetivos, métricas y eventos | Estados manuales, mediciones numéricas o Sí/No, revisiones y relaciones temporales. [Modelo vigente](docs/05_modules/modelo-dominio.md#objetivos-métricas-y-eventos). |
| Memoria opcional | Referencias, recursos, notas, etiquetas y revisiones independientes, sin inventar tareas. Desactivado por defecto. [Reglas y vínculos](docs/05_modules/memoria-vinculos.md). |
| Etiquetas | Catálogo común, selección y creación durante las altas admitidas, chips y color opcional. [Reglas](docs/02_discovery/features/FEAT-04-etiquetas-agiles/feature.md). |
| Tareas automáticas | Altas independientes por días semanales o cada N meses, ajuste de próxima aparición y pausa. [Reglas](docs/02_discovery/features/FEAT-05-tareas-automaticas/feature.md). |
| Adjuntos y capturas | Varios archivos de hasta 20 MB cada uno, también imágenes pegadas, incluidos en las copias. [Entidades admitidas y límites](docs/05_modules/adjuntos-y-capturas.md). |
| Eliminaciones y copias | Confirmación y archivo histórico, sin deshacer individual. [Eliminaciones](docs/05_modules/eliminaciones.md), [copias y restauración](docs/02_discovery/features/FEAT-02-copias-seguridad/feature.md). |

El [índice del corpus](docs/README.md) distingue referencias vigentes, candidatas, Discovery, documentación histórica y funciones suspendidas. Hitos sigue suspendido; Teams, directorio corporativo y agenda automática de 1:1 no son funciones disponibles.

## Personas: agenda unificada

1. En **Personas**, crea o abre una persona. Conserva sus etiquetas y adjuntos.
2. Escribe **Qué quieres hablar** y deja **Recordarme el** vacío o elige una fecha. **Vincular contexto** permite aportar una tarea o seguimiento sin ligar el cierre de la conversación al de ese asunto.
3. Sin fecha, el pendiente queda en su agenda. Con fecha aparece además en Focus Now desde ese día, incluso si pasan varios días sin abrir GELM.
4. Atiéndelo con nota opcional, cambia/quita su fecha o descártalo. Personas, Recordatorios y Focus Now actúan sobre la misma identidad y conservan el historial.

Todos los recordatorios con persona participan en su agenda, también los que antes no se compartían. Las personas de referencia siguen gestionándose desde tareas y seguimientos; sus listas recíprocas desaparecen de la ficha de persona. Eliminar una persona conserva los recordatorios: antes hay que resolver, fechar o reasignar los pendientes sin fecha. [Contrato completo](docs/05_modules/personas.md).

La fecha de un recordatorio no es un vencimiento ni una reunión. No hay alarmas del sistema ni notificaciones con GELM cerrado. Los recordatorios sin persona y los destinados a una tarea/elemento requieren fecha.

## Ejecutar GELM

Con Python 3.12 en Linux, desde la raíz:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m gelm
```

En Windows, crea el entorno si todavía no existe y después instala las dependencias:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.lock
.\venv\Scripts\python.exe -m gelm --datos RUTA_DE_PRUEBA
```

Desde código fuente se abre [el navegador local](http://127.0.0.1:8765/); Ctrl+C detiene el servidor. El primer arranque crea un almacén vacío. Los paquetes abren ventana nativa en Windows/macOS y navegador en Linux.

Los datos están en `%LOCALAPPDATA%\GELM` en Windows, `~/Library/Application Support/GELM` en macOS y `$XDG_DATA_HOME/gelm/` o `~/.local/share/gelm/` en Linux. `--datos` permite elegir otro directorio. **El modo desarrollo no aísla los datos:** usa un directorio diferente para probar una rama.

La consola y el pie de la aplicación muestran versión, modo y origen. Las ramas añaden `-dev`; **Avanzar un día** habilita una proyección de solo lectura, no cambia el reloj ni genera futuras tareas automáticas. En estable requiere `--vista-previa`. [Arranque y versiones](docs/05_modules/arranque-y-versiones.md).

## Uso y actualización

En una tarea puedes renegociar el compromiso revisando conjuntamente las previsiones pendientes. El contexto está en pestañas; las URLs guardadas se hacen pinchables sin transformar el texto original ni consultar servicios externos.

Para un seguimiento, **Añadir nota** guarda texto y próxima revisión juntos; dejarla vacía retira la programación, sin cerrar el asunto. **Cerrar seguimiento** es independiente y respeta los requisitos pendientes. Activarlo como tarea exige prioridad y compromiso compatibles con sus previsiones.

Memoria se activa en Configuración. Desactivarla oculta sus pantallas, relaciones y señales, pero no borra información. No hay LLM, conectores externos ni carga de plugins.

**Antes de actualizar o probar una rama con migraciones, cierra GELM y guarda una copia completa.** El arranque actualiza automáticamente y crea además una copia previa a migrar. Para volver a un ejecutable anterior necesitas la copia anterior en otro directorio; no lo abras sobre una base ya migrada.

La **v1.15.0 añade la migración 026**: unifica asuntos y recordatorios, preservando estados, etiquetas, contextos y fechas conocidas, sin inventar avisos ni fusionar textos parecidos. Conserva los adjuntos de v1.14.0 (migración 025) y el formato `.gelm` 1. **v1.14.0 y anteriores no pueden abrir una base de esquema 026.** Las copias compatibles más antiguas reciben las migraciones intermedias al restaurarse.

La reapertura se implementó con el tag v1.12.0, pero no tuvo una release independiente con ejecutables: se publicó dentro de v1.12.1. El [historial de releases de GitHub](https://github.com/jorgeas80/gelm/releases) identifica los ejecutables históricos, no las futuras versiones de código.

## Copias de seguridad

En **Configuración → Gestionar copias de seguridad** puedes crear y descargar una copia completa `.gelm`, cambiar la carpeta y restaurar otra. Se crea una automática al primer uso de cada día; se conservan las siete últimas diarias y una por semana de las cuatro últimas semanas con copias. Las manuales y previas a migrar/restaurar no se eliminan automáticamente.

Restaurar exige confirmación, comprueba integridad y compatibilidad y conserva una copia de los datos sustituidos. Si falla, mantiene los actuales. Hay que volver a abrir los formularios de otras pestañas.

Si GELM no arranca, recupera en un **directorio nuevo**, sin sobrescribir la base averiada:

```powershell
.\venv\Scripts\python.exe -m gelm --datos "$env:LOCALAPPDATA\GELM-recuperado" --restaurar "C:\ruta\copia.gelm"
```

El ejecutable admite los mismos argumentos. En los siguientes arranques usa ese `--datos`. Puedes sincronizar las copias terminadas mediante OneDrive u otro cliente autorizado, **nunca la base activa**. No están cifradas y contienen todos tus datos; conserva también copias fuera del equipo. La copia diaria no incluye automáticamente los cambios posteriores de ese día. [Formato, reglas y recuperación](docs/02_discovery/features/FEAT-02-copias-seguridad/feature.md).

## Desarrollo y comprobaciones

Leer primero [el corpus](docs/README.md) y [el proceso proporcional](docs/WORKFLOW.md). Las decisiones permanentes y la aceptación se registran antes de implementar; las correcciones pequeñas no requieren toda la cadena de PRD, diseño y tareas.

```sh
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest -q
```

La suite usa directorios temporales, no datos personales. Las pruebas de navegador arrancan su propio servidor local. En Linux pueden requerir `python -m playwright install-deps chromium`. La comprobación de enlaces/anclas documentales está incluida y puede ejecutarse por separado con `python -m pytest -q tests/test_documentation.py`; no sustituye la revisión semántica.

## Versiones en Bitbucket

Los tags existentes se conservan sin moverlos. Para consultar las versiones remotas:

```sh
git ls-remote --tags origin
```

Para usar esta versión, cierra GELM, guarda una copia completa y selecciona el tag:

```powershell
git fetch origin --tags
git switch --detach v1.15.0
.\venv\Scripts\python.exe -m pip install -r requirements.lock
.\venv\Scripts\python.exe -m gelm
```

En un clon nuevo crea antes el entorno según las instrucciones de arranque. No abras una base migrada a un esquema posterior al de la versión elegida. Un tag identifica código, no incluye datos personales ni actualiza una instalación automáticamente.

Integrar y publicar versiones requiere petición del usuario. Solo después de validar e integrar por PR en Bitbucket, se crea y sube el tag sobre el commit integrado. El procedimiento usado para v1.15.0 es el siguiente; **no se repite sobre tags existentes ni se desplazan**:

```sh
git tag -a v1.15.0 -m "GELM v1.15.0"
git push origin v1.15.0
```

Después se verifica que el tag remoto y su commit coinciden con los locales. No exige ejecutables ni GitHub Release. [Reglas de publicación](docs/WORKFLOW.md#versionado-y-publicación).

## Paquetes y última release en GitHub

GitHub Actions ejecuta las pruebas, construye los paquetes y comprueba creación/persistencia tras reiniciar, incluida la ventana nativa en Windows/macOS, para la última publicación excepcional v1.15.0. Usa el mismo tag y commit entregados inicialmente como código en Bitbucket; no se mueve el tag para añadir los binarios. Esta decisión posterior se registra en [el acuerdo de cierre](docs/WORKFLOW.md#última-publicación-en-github).

El workflow se conserva, pero no se ejecuta en Bitbucket y no hay un CI sustituto configurado. Tras este cierre, las comprobaciones se ejecutan localmente con los comandos anteriores y no se exige empaquetado.

- **Windows x64:** `GELM-windows-x64.exe`, con Microsoft Edge WebView2.
- **macOS Apple Silicon:** descomprime `GELM-macos-arm64.tar.gz` y abre `GELM.app`.
- **Linux x64:** descomprime `GELM-linux-x64.tar.gz` y ejecuta `./GELM`; construido en Ubuntu 24.04.

Los paquetes personales no tienen firma de distribución. Conservan el directorio de datos entre actualizaciones. Configuración mantiene el enlace a las releases históricas de GitHub, no a las futuras versiones de código. No hay comprobación ni instalación automática al arrancar.

## Licencia

El código de GELM se distribuye bajo la [licencia MIT](LICENSE).
