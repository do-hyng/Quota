# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota es un widget para Windows que te muestra **cuánto te queda** de los límites de cinco horas y semanales de Codex, Claude Code y Antigravity.

[**Descargar para Windows de 64 bits**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Notas de la versión](https://github.com/do-hyng/Quota/releases)

![Ejemplo de los porcentajes disponibles en Quota](../assets/preview-es.png)

La columna izquierda corresponde al límite de cinco horas y la derecha, al semanal. **Si ves un 82 %, aún puedes usar el 82 % de tu cuota.** Pasa el cursor sobre cada cifra para ver cuánto falta para que se restablezca el límite.

## Primeros pasos

1. Haz clic con el botón derecho en el ZIP que has descargado y elige **Extraer todo**. Abre la carpeta `Quota` y haz doble clic en `Quota.exe`. Deja la carpeta `_internal` junto al ejecutable. No hace falta instalar Python.
2. Haz clic en el engranaje de la derecha y selecciona **Language → Español**. El cambio se aplica al instante y se conserva al volver a abrir el widget.
3. Si ya has iniciado sesión en estas herramientas, espera unos segundos. Si es la primera vez, instala solo las que uses y ejecuta el comando correspondiente en Terminal de Windows.

| Instalación | Comando de inicio de sesión | Cuenta |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | Cuenta de ChatGPT |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Cuenta con suscripción a Claude |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Cuenta de Google |

Una vez iniciada la sesión, pulsa **↻**. Si solo has iniciado sesión en la web o en la aplicación de chat, es posible que Quota no reciba los datos. También puedes consultar los límites de Antigravity con `agy usage`.

## Cómo usar el widget

- Arrastra el nombre de un servicio para mover la ventana. Pulsa la chincheta para mantenerla en primer plano. En **Configuración** puedes cambiar el tamaño y la transparencia.
- Los datos se actualizan cada cinco minutos. Para actualizarlos a mano, pulsa **↻** o **F5**. Entre dos consultas al mismo servicio deben pasar al menos 30 segundos. El servicio puede exigir una espera mayor.
- Un guion (`—`) indica que no hay un límite específico para ese período o que aún no hay datos. La cifra atenuada junto a `!` es el último valor conocido. Comprueba la sesión y la suscripción del servicio.
- Haz clic con el botón derecho para abrir la guía de uso. Pulsa **×** para salir. Si vuelves a abrir `Quota.exe` mientras está en ejecución, el widget se reiniciará.

## Inicio de sesión y actualizaciones

Quota es una aplicación no oficial. Consulta los límites directamente en cada servicio sin enviar mensajes a los modelos. Los cambios en el inicio de sesión o en las API internas pueden afectar a las consultas.

- Para Codex se usa la sesión de ChatGPT guardada en `auth.json`. Al renovar las credenciales de Claude Code, Quota actualiza `.credentials.json`.
- Cada diez segundos, Quota comprueba si han cambiado las credenciales de Antigravity en Windows. Si cambias de cuenta, borra los datos de la anterior y actualiza solo Antigravity. Si hay que renovar la sesión o Google no devuelve un proyecto, ejecuta `agy usage` en segundo plano.

Para actualizar, cierra Quota, extrae la nueva versión en otra carpeta y modifica los accesos directos. La configuración y los últimos resultados se conservan en `%LOCALAPPDATA%\Quota`. La caché no guarda tokens de autenticación. Para desinstalar, cierra el widget y elimina la carpeta del programa. Si también quieres borrar la configuración, elimina la carpeta de datos.
