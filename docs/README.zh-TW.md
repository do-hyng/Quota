# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota 是 Windows 桌面小工具，讓你一眼就能看出 Codex、Claude Code 和 Antigravity **還有多少額度可用**。

[**下載 Windows 64 位元版**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [更新紀錄](https://github.com/do-hyng/Quota/releases)

![Quota 繁體中文版的剩餘額度範例](../assets/preview-zh-TW.png)

左欄顯示 5 小時額度，右欄顯示每週額度。**82% 代表還有 82% 可以用。** 將滑鼠移到百分比上，就能看到距離下次重設還有多久。

## 開始使用

1. 在下載的 ZIP 檔上按一下滑鼠右鍵，選取**全部解壓縮**。開啟 `Quota` 資料夾，按兩下 `Quota.exe`。請將 `_internal` 資料夾留在執行檔旁，不必另外安裝 Python。
2. 按一下右側的齒輪，在 **Language** 選擇**繁體中文**。介面會立即切換，下次開啟時也會保留這項設定。
3. 如果已登入下列工具，請稍候片刻。第一次使用時，只要安裝需要的工具，再開啟 Windows 終端機，執行對應的登入指令。

| 安裝說明 | 登入指令 | 帳戶 |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT 帳戶 |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | 訂閱 Claude 的帳戶 |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google 帳戶 |

登入後按一下 **↻**。如果只在瀏覽器或聊天應用程式登入，小工具可能無法取得額度。也可以執行 `agy usage` 查看 Antigravity 的額度。

## 操作方式

- 拖曳服務名稱即可移動視窗。按一下圖釘可將視窗置頂。在**設定**中可以調整大小和透明度。
- 每 5 分鐘自動更新一次，也能按一下 **↻** 或按 **F5** 立即重新整理。同一服務的查詢至少間隔 30 秒。若服務端限制查詢頻率，請稍後再試。
- `—` 表示這個時段沒有個別上限，或尚未取得資料。`!` 旁的淺色數字是上次查詢的結果。請確認該服務的登入狀態與訂閱方案。
- 在小工具上按一下滑鼠右鍵即可開啟使用說明。按 **×** 關閉程式。再次執行 `Quota.exe` 即可重新啟動。

## 登入資訊與版本更新

Quota 是非官方工具，會直接向各服務查詢額度，不會傳送聊天訊息給模型。登入方式或內部 API 若有異動，可能會影響查詢。

- Codex 使用 `auth.json` 中的 ChatGPT 登入資訊。更新 Claude Code 的登入憑證時，Quota 會一併更新 `.credentials.json`。
- Quota 每 10 秒檢查一次 Windows 中 Antigravity 登入憑證的修改時間。切換帳戶後，會清除舊帳戶的額度，只重新查詢 Antigravity。需要更新憑證或 Google 未傳回專案資訊時，程式會在背景執行 `agy usage`。

更新時請先關閉程式，將新版解壓縮到新的資料夾，再修改捷徑的目標。設定和最近的查詢結果會保存在 `%LOCALAPPDATA%\Quota`，快取不含驗證權杖。若要移除程式，請關閉後刪除解壓縮的資料夾。若要一併清除設定，再刪除上述資料夾。
