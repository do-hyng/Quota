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

- 在**設定 → 要顯示的服務**中至少選擇一項。小工具會記住你的選擇並自動調整高度。自動更新或手動重新整理時，都會略過隱藏的服務。
- 拖曳服務名稱即可移動視窗。按一下圖釘可將視窗置頂。在**設定**中可以調整大小和透明度。
- 每 5 分鐘自動更新一次，也能按一下 **↻** 或按 **F5** 立即重新整理。同一服務的查詢至少間隔 30 秒。若服務端限制查詢頻率，請稍後再試。
- `—` 表示這個時段沒有個別上限，或尚未取得資料。`!` 旁的淺色數字是上次查詢的結果。請確認該服務的登入狀態與訂閱方案。
- 在小工具上按一下滑鼠右鍵即可開啟使用說明。按 **×** 關閉程式。再次執行 `Quota.exe` 即可重新啟動。

## 登入資訊與版本更新

Quota 是非官方小工具。請另行安裝所需服務的 Windows 官方 CLI，並加入 PATH。登入與驗證更新由各 CLI 負責。Quota 不會傳送對話或工作，也不會變更狀態列設定。

Codex 需要 ChatGPT 帳號，且須支援 `codex app-server --stdio`。Claude Code 會透過 `claude auth status --json` 確認訂閱，只支援已驗證可在本機執行 `/usage` 的 2.1.358 以上版本（目前為 2.1.358）。一旦偵測到模型呼叫，就會停止使用該版本查詢。Antigravity CLI 1.5.22 以上版本只顯示 `agy usage --json` 回傳的 Gemini 額度。

啟動時會同時查詢各項服務。將滑鼠移到數字上，即可依電腦所在時區查看重設時間。額度到期後顯示 `—`，時間不確定時只顯示剩餘額度。發生暫時性錯誤時，只保留已確認為同一帳號且尚未到期的數值。將滑鼠移到灰色數字上可查看上次查詢時間。更新時若偵測到登出或切換帳號，會清除先前的數值。

剩餘額度只保留在記憶體中，不讀取舊快取。設定、重試時間、執行狀態和已停用的版本儲存在 `%LOCALAPPDATA%\Quota`。更新時請先結束程式，解壓縮至新資料夾並修改捷徑。如要解除安裝，請結束程式後刪除安裝資料夾。
