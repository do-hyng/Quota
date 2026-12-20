# Quota

**English** · [한국어](docs/README.ko.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Português (Brasil)](docs/README.pt-BR.md) · [Русский](docs/README.ru.md)

Quota is a Windows widget that shows how much of your five-hour and weekly limits you have left in Codex, Claude Code, and Antigravity.

[**Download for Windows x64**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Release notes](https://github.com/do-hyng/Quota/releases) · [User guide](./USER_GUIDE.txt)

![Quota showing sample five-hour and weekly balances for all three services](assets/preview.png)

The left column shows your five-hour limit and the right column shows your weekly limit. The numbers show **remaining quota**. For example, 82% means you have used 18%. Hover over a percentage to see how long until the limit resets.

## Get started

1. Download `Quota-Windows-x64.zip`, right-click it, and choose **Extract All**.
2. Open the `Quota` folder and double-click **Quota.exe**. Keep the `_internal` folder next to the executable. The portable build includes Python.
3. If you already use the tools below, give Quota a moment to load. Otherwise, follow the installation link for each service you use and run its sign-in command in Windows Terminal.

| Service | Installation | Sign-in command | Account |
| --- | --- | --- | --- |
| Codex | [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT account |
| Claude Code | [Claude Code setup](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Claude subscription |
| Antigravity | [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google account |

After signing in, click **↻**. Signing in only through a browser or chat app may leave the CLI disconnected. You can also check Antigravity with `agy usage` in the [latest Antigravity CLI](https://antigravity.google/docs/changelog/).

**Upgrading from an earlier version?** Close Quota, extract the latest ZIP to a new folder, and run `Quota.exe`. Quota keeps your window position and settings. Update any shortcuts to point to the new executable.

## Use the widget

- Drag a service name to move the window. Use the pin control to keep the widget on top. Select the gear to adjust size, transparency, and language.
- **Settings → Language** switches the interface immediately. Choose English (default), Korean, Japanese, Simplified Chinese, Traditional Chinese, Spanish, French, German, Brazilian Portuguese, or Russian. Quota remembers your choice. Korean keeps the short labels beside the service names. Other languages show Codex, Claude, and Antigravity in their service colors.
- Quota refreshes every five minutes. Click **↻** or press **F5** to refresh manually. Requests for each service are at least 30 seconds apart and respect the service's retry limits.
- Right-click the widget to open the guide in your selected language. Releases v1.0.0 and v1.0.1 have a Korean-only interface and guide. Click **×** to quit. Opening Quota.exe again while it is running saves your settings and restarts the widget.

**Missing a number?** A dash (`—`) means the service has no limit for that period or Quota is still waiting for data. A dimmed number next to `!` is the last known balance. Check the affected service's sign-in and subscription. The other services keep refreshing.

## Sign-in and local data

Quota is an unofficial Windows app. It requests account limits directly from each service without sending chat prompts. Changes to internal APIs, subscription terms, or sign-in storage can interrupt updates. Check each service's terms and your organization's policies before use.

- **Codex** uses the ChatGPT sign-in stored in `auth.json`. Quota does not display API key spending.
- **Claude Code** uses the existing `.credentials.json` file. Quota updates the file when it renews authentication. See [Claude Code's authentication guidance](https://code.claude.com/docs/en/legal-and-compliance).
- **Antigravity** supports both unified and legacy sign-ins. Every ten seconds, Quota checks the local Windows credential timestamp. When it changes, Quota clears the previous account's balance and refreshes only Antigravity.
  - If Google returns no project or authentication needs renewal, Quota runs `agy.exe usage --json` from its default location without opening a terminal window. Regular quota checks still run every five minutes.
- Quota stores window position, settings, recent results, and retry times in `%LOCALAPPDATA%\Quota`. Its cache excludes authentication tokens. Keep credential files and tokens out of GitHub.

To uninstall, close Quota and delete the extracted folder. To remove saved settings as well, delete `%LOCALAPPDATA%\Quota`.

<details>
<summary>Run from source and build</summary>

Use PowerShell on Windows x64 with Python 3.13.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest
.\.venv\Scripts\python.exe check_qt_widget_ui.py
.\.venv\Scripts\pythonw.exe widget.pyw --restart
```

Run `python build.py` in the same virtual environment to create the ZIP and SHA-256 checksum in `dist`. The executable is unsigned. See the [third-party notices](licenses/NOTICE.txt) and the ZIP's `licenses` folder for library sources and licenses.

</details>

[Contributing and commit conventions](./CONTRIBUTING.md)
