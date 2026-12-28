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

- En **Configuración → Servicios visibles**, elige al menos un servicio. Quota recuerda tu selección y ajusta la altura del widget. Las actualizaciones automáticas y manuales omiten los servicios ocultos.
- Arrastra el nombre de un servicio para mover la ventana. Pulsa la chincheta para mantenerla en primer plano. En **Configuración** puedes cambiar el tamaño y la transparencia.
- Los datos se actualizan cada cinco minutos. Para actualizarlos a mano, pulsa **↻** o **F5**. Entre dos consultas al mismo servicio deben pasar al menos 30 segundos. El servicio puede exigir una espera mayor.
- Un guion (`—`) indica que no hay un límite específico para ese período o que aún no hay datos. La cifra atenuada junto a `!` es el último valor conocido. Comprueba la sesión y la suscripción del servicio.
- Haz clic con el botón derecho para abrir la guía de uso. Pulsa **×** para salir. Si vuelves a abrir `Quota.exe` mientras está en ejecución, el widget se reiniciará.

## Inicio de sesión y actualizaciones

Quota es un widget no oficial. Instala por separado las CLI oficiales para Windows y añádelas a PATH. Cada CLI gestiona el inicio de sesión y su renovación. Quota no envía mensajes ni tareas y deja intacta la configuración de la barra de estado.

Codex requiere una cuenta de ChatGPT y compatibilidad con `codex app-server --stdio`. En Claude Code, `claude auth status --json` comprueba la suscripción. A partir de la versión 2.1.358, solo se admiten las versiones en las que se ha verificado que `/usage` se ejecuta localmente (por ahora, la 2.1.358). Si hay indicios de que se ha invocado un modelo, se bloquean las consultas con esa versión. Con Antigravity CLI 1.5.22 o posterior, solo se muestran los límites de Gemini que devuelve `agy usage --json`.

Al abrirse, Quota consulta los servicios en paralelo. Pasa el cursor sobre el porcentaje para ver la hora local del próximo reinicio. Los valores caducados aparecen como `—`. Si la hora no está clara, solo se muestra el porcentaje. Ante un fallo temporal, solo se conservan los valores vigentes de la misma cuenta verificada. Pasa el cursor sobre el número atenuado para ver la hora de consulta. Al detectar un cambio de cuenta o un cierre de sesión, se descartan los datos anteriores.

Los saldos solo se mantienen en memoria. Se ignora la caché anterior. La configuración, los tiempos de espera, el estado de ejecución y las versiones bloqueadas se guardan en `%LOCALAPPDATA%\Quota`. Para actualizar, cierra Quota, extrae el ZIP en una carpeta nueva y actualiza los accesos directos. Para desinstalar, cierra Quota y elimina la carpeta del programa.
