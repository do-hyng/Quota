# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota 是一款 Windows 桌面小工具，方便你随时查看 Codex、Claude Code 和 Antigravity 的**剩余额度**。

[**下载 Windows 64 位版**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [更新日志](https://github.com/do-hyng/Quota/releases)

![Quota 简体中文版的剩余额度示例](../assets/preview-zh-CN.png)

左列是 5 小时额度，右列是每周额度。**82% 表示还有 82% 可用。** 将鼠标指针移到数字上，就能看到距离下次重置还有多久。

## 快速上手

1. 右键单击下载的 ZIP 文件，选择**全部解压缩**。打开 `Quota` 文件夹，双击 `Quota.exe`。请将 `_internal` 文件夹和程序放在同一目录下，无需另装 Python。
2. 点击右侧的齿轮，在 **Language** 中选择**简体中文**。更改立即生效，下次打开时会保留你的选择。
3. 如果已经登录了下列工具，稍等片刻即可。首次使用时，只需安装你要用的工具，然后在 Windows 终端中运行对应的登录命令。

| 安装指南 | 登录命令 | 账号 |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT 账号 |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | 已订阅 Claude 的账号 |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google 账号 |

登录后，点击 **↻**。如果只在浏览器或聊天应用中登录，小工具可能无法获取额度。你也可以运行 `agy usage` 查看 Antigravity 的额度。

## 日常使用

- 拖动服务名称即可移动窗口。点击图钉可让窗口始终置顶。在**设置**中可调整大小和透明度。
- 每 5 分钟自动刷新一次，也可点击 **↻** 或按 **F5** 手动刷新。同一服务的两次请求至少间隔 30 秒。如果服务限制了请求频率，需要再等一会儿。
- `—` 表示该时段没有单独的额度，或暂时没有数据。`!` 旁边的浅色数字是上次查到的结果。请检查相应服务的登录状态和订阅情况。
- 右键单击小工具可打开使用指南。点击 **×** 退出。再次运行 `Quota.exe` 可以重启小工具。

## 登录信息和版本更新

Quota 是一款非官方工具，直接向各服务查询额度，不会向模型发送聊天消息。登录方式或内部 API 变更可能会影响查询。

- Codex 使用 `auth.json` 中的 ChatGPT 登录信息。续期 Claude Code 的登录凭据时，Quota 会更新 `.credentials.json`。
- Quota 每 10 秒检查一次 Windows 中 Antigravity 登录凭据的修改时间。切换账号后，会清除旧账号的额度并仅刷新 Antigravity。需要续期凭据或 Google 未返回项目信息时，程序会在后台运行 `agy usage`。

更新前请先退出程序，将新版解压到新文件夹，再修改快捷方式的目标。设置和最近的查询结果保存在 `%LOCALAPPDATA%\Quota` 中，缓存不含身份验证令牌。卸载时退出程序并删除解压目录即可。若要清除设置，请一并删除上述数据目录。
