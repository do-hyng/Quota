# Quota

**English** · [한국어](docs/README.ko.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Português (Brasil)](docs/README.pt-BR.md) · [Русский](docs/README.ru.md)

Quota is a Windows widget that shows how much of your five-hour and weekly limits you have left in Codex, Claude Code, and Gemini via Antigravity.

[**Download for Windows x64**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Release notes](https://github.com/do-hyng/Quota/releases) · [User guide](./USER_GUIDE.txt)

![Quota showing sample five-hour and weekly balances for all three services](assets/preview.png)

The left column shows your five-hour limit and the right column shows your weekly limit. The numbers show **remaining quota**. For example, 82% means you have used 18%. Hover over a percentage to see the countdown and reset time on your PC’s clock. Values between 0% and 1% show as `<1%`, and values between 99% and 100% show as `>99%`.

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

- In **Settings → Services to show**, turn on the services you use. Leave at least one switch on. Quota remembers your selection, resizes the widget and skips hidden services during automatic and manual refreshes.
- Drag a service name to move the window. Use the pin control to keep the widget on top. Select the gear to adjust size, transparency, and language.
- **Settings → Language** switches the interface immediately. Choose English (default), Korean, Japanese, Simplified Chinese, Traditional Chinese, Spanish, French, German, Brazilian Portuguese, or Russian. Quota remembers your choice. Korean keeps the short labels beside the service names. Other languages show Codex, Claude, and Antigravity in their service colors.
- Quota checks the selected services in parallel at startup and about every five minutes. Click **↻** or press **F5** to refresh manually. Requests for each service are at least 30 seconds apart and back off for up to five minutes after errors.
- Right-click the widget to open the guide in your selected language. Releases v1.0.0 and v1.0.1 have a Korean-only interface and guide. Click **×** to quit. Opening Quota.exe again while it is running saves your settings and restarts the widget.

**Missing a number?** A dash (`—`) means the limit is unavailable, expired or still loading. Some plans only report a weekly limit. An unknown reset time leaves the percentage visible. During a temporary failure Quota can dim an unexpired result for the same confirmed account. Hover over the dimmed percentage next to `!` to see when it was checked. Results over ten minutes old are discarded on failure.

## Official CLI requirements and privacy

Install the official Windows CLIs separately. Keep them available on PATH and sign in through each CLI. Quota is unofficial. It requests quota reports only. It never starts a Codex thread, sends a chat task, modifies the status line, or estimates limits from tokens.

- **Codex** needs a ChatGPT sign-in and [App Server](https://developers.openai.com/codex/app-server/) with `codex app-server --stdio`. Quota reads the account and the default Codex rate limits.
- **Claude Code** requires a subscription and `claude auth status --json`. The minimum version is 2.1.358. Only versions verified to handle [`/usage`](https://code.claude.com/docs/en/commands) locally in print mode are enabled (currently 2.1.358). Unverified versions are skipped. A response must confirm local execution, zero turns, zero API time, zero cost, zero tokens and no model usage. An unsafe response blocks that version across restarts. Only the session and all-model weekly limits are shown.
- **Antigravity CLI** 1.5.22 or later needs a Google sign-in. Quota checks `agy login --status` and reads only the Gemini buckets from [`agy usage --json`](https://antigravity.google/docs/cli/commands/usage/). An API key alone is insufficient.

The CLIs manage sign-in and renewal. Quota checks for account changes during refresh and drops prior balances on a detected change or sign-out. It keeps balances and account comparisons in memory only. The old results cache is ignored. Settings, instance control files, retry times and any blocked Claude versions stay in `%LOCALAPPDATA%\Quota`. Quota does not log CLI output. The CLIs have their own data policies.

Before distributing a build, review [OpenAI terms](https://openai.com/policies/terms-of-use/), [Claude Code licensing and authentication](https://code.claude.com/docs/en/legal-and-compliance), [Antigravity terms](https://antigravity.google/terms/) and your organization’s policies. Verify permission for third-party automation, account types and branding. Recheck local command behavior after CLI updates.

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
