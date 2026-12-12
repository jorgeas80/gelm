# Idea - Identidad corporativa con Microsoft Entra ID

**Estado:** propuesta futura, no implementada ni planificada. Sin versión asignada.
**Registrada:** 2026-12-12.

## Motivación

Permitir identificar al usuario con su cuenta corporativa de GMV y preparar futuras integraciones con otras aplicaciones. Actualmente no hay una integración de GELM que necesite un token de usuario; esta idea no autoriza ni inicia su implementación.

GELM sigue siendo una aplicación local con datos SQLite. Incorporar identidad corporativa no exige alojar GELM en Azure ni convertirlo en una aplicación multiusuario.

## Orientación propuesta, pendiente de validar

- Empezar por **Conectar cuenta GMV**, opcional, en lugar de exigir login para utilizar las funciones locales.
- Tratar la identidad como una capacidad transversal compartida por los módulos, no como un login distinto por integración.
- Registrar GELM como cliente público de escritorio en el tenant de GMV, inicialmente de un único directorio. Configurar Client ID, Tenant ID y retorno local; nunca distribuir un secreto de cliente dentro del ejecutable.
- Usar MSAL para Python y autorización con PKCE mediante el navegador del sistema. GELM no pediría contraseñas ni alojaría el formulario de Microsoft en su ventana embebida.
- Solicitar inicialmente solo identificación. Cada integración futura pediría sus permisos cuando fueran necesarios; identificarse no concede acceso automático a Graph, SharePoint ni otras aplicaciones.
- Cada API integrada tendría que admitir Entra y autorizar a GELM. Los tokens de acceso son para recursos concretos; el token de identidad no se usa para llamar a APIs.
- Si se persisten tokens, utilizar almacenamiento protegido por el sistema operativo, separado de SQLite, de las copias `.gelm`, de las cookies y de los registros de diagnóstico.
- Identificar la cuenta mediante identificadores estables del tenant y usuario, no mediante el correo. No mezclar ni trasladar datos automáticamente al cambiar de cuenta.

## Límites importantes

El login no cifra la base ni las copias, no sincroniza datos y no convierte el archivo SQLite en un almacén inaccesible para quien pueda leerlo en el equipo.

**Conectar una cuenta** y **restringir el acceso a GELM mediante autenticación** son alcances diferentes. Lo segundo requeriría proteger las rutas y sesiones del servidor local, no solo añadir una pantalla de login.

La autenticación necesita comunicación con Microsoft. Debe decidirse expresamente qué ocurre sin conexión, con credenciales caducadas o si las políticas corporativas requieren volver a identificarse.

## Decisiones pendientes

- Qué necesidad concreta justifica incorporar identidad y cuál sería la primera integración.
- Si la conexión de cuenta será opcional o una condición de acceso; cómo preservar el uso local sin conexión.
- Cómo vincular el almacén actual a una identidad y si admitir varios perfiles separados.
- Comportamiento al cerrar sesión, cambiar de cuenta, perder acceso o restaurar una copia de datos.
- Registro y autorización de la aplicación con TI de GMV: usuarios permitidos, consentimiento, MFA, acceso condicional y políticas sobre aplicaciones de escritorio.
- Estrategia de caché segura y retorno del navegador a GELM en Windows, macOS y Linux.

## Cuándo retomarla

Cuando se priorice una integración que requiera identidad corporativa o exista una necesidad explícita de controlar el acceso. Entonces se concretarán la feature, los casos de uso y las decisiones técnicas; esta nota no es una especificación aprobada ni una decisión de arquitectura.

La cuestión queda enlazada en [Cuestiones abiertas](../cuestiones-abiertas.md).

## Referencias

- [Configuración de aplicaciones de escritorio en Entra](https://learn.microsoft.com/en-us/entra/identity-platform/scenario-desktop-app-configuration).
- [Adquisición de tokens con MSAL para Python](https://learn.microsoft.com/en-us/entra/msal/python/getting-started/acquiring-tokens).
- [Persistencia protegida con MSAL Extensions](https://github.com/AzureAD/microsoft-authentication-extensions-for-python).
