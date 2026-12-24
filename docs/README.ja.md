# Quota

[English](../README.md) · [한국어](README.ko.md) · **日本語** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota は、Codex、Claude Code、Antigravity の**利用枠があとどれくらい残っているか**をデスクトップで確認できる Windows 用ウィジェットです。

[**Windows 64 ビット版をダウンロード**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [リリースノート](https://github.com/do-hyng/Quota/releases)

![日本語版の Quota に表示される利用枠の残り](../assets/preview-ja.png)

左の列は5時間分、右の列は1週間分の残りです。**82% と表示されていれば、あと 82% 使えます。** 数字にマウスポインターを合わせると、リセットまでの時間が表示されます。

## 使い始めるには

1. ダウンロードした ZIP ファイルを右クリックし、**すべて展開**を選びます。`Quota` フォルダーの `Quota.exe` を起動します。`_internal` フォルダーは実行ファイルと同じ場所に置いてください。Python を別途インストールする必要はありません。
2. 右側の歯車をクリックし、**Language → 日本語**を選びます。表示はすぐに切り替わり、次回の起動時にも設定が引き継がれます。
3. 各ツールにログイン済みなら、そのまま少しお待ちください。初めて使う場合は、利用するツールだけを下のリンクからインストールし、Windows ターミナルで該当するコマンドを実行します。

| インストール手順 | ログインコマンド | アカウント |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT アカウント |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Claude を契約しているアカウント |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google アカウント |

ログイン後に **↻** をクリックします。ブラウザーやチャットアプリにログインしただけでは、残りの利用枠が表示されない場合があります。Antigravity では `agy usage` でも確認できます。

## ウィジェットの使い方

- サービス名をドラッグすると移動できます。ピンをクリックすると常に最前面に表示されます。**設定**でサイズと透明度を調整できます。
- 5分ごとに自動で更新します。**↻** または **F5** でも更新できます。同じサービスへの問い合わせは30秒以上間隔を空けます。サービス側の制限により、さらに時間がかかる場合があります。
- `—` は該当する上限がないか、データをまだ取得できていないことを示します。`!` の横の薄い数字は前回取得した値です。ログイン状態と契約プランをご確認ください。
- 右クリックでユーザーガイドを開けます。**×** で終了します。起動中にもう一度 `Quota.exe` を開くと再起動します。

## ログイン情報とアップデート

Quota は非公式のウィジェットです。各サービスの Windows 用公式 CLI をインストールし、PATH を通してください。ログインと認証の更新は各 CLI が行います。チャットやタスクを送信したり、ステータスラインの設定を変更したりすることはありません。

Codex には ChatGPT アカウントと `codex app-server --stdio` が必要です。Claude Code は `claude auth status --json` で契約状況を確認します。2.1.358 以降で `/usage` がローカルで動作することを確認済みのバージョン（現在は 2.1.358）のみ対応します。モデルの呼び出しを検知した場合、そのバージョンでの取得を停止します。Antigravity CLI 1.5.22 以降では `agy usage --json` から Gemini の利用枠だけを取得します。

起動時に各サービスを並行して確認します。数字にポインターを合わせると、PC の現地時刻でリセット時刻も表示されます。期限切れは `—`、時刻が不明な場合は残量のみ表示します。一時的なエラー時は、同じアカウントで有効な前回の値だけを薄く表示します。数字にポインターを合わせると取得時刻を確認できます。更新時にログアウトやアカウントの変更を検知すると、前の値を破棄します。

残量はメモリ内にのみ保持し、以前のキャッシュは読み込みません。設定、再試行時刻、起動状態、停止対象のバージョンは `%LOCALAPPDATA%\Quota` に保存します。更新するには終了後に新しいフォルダーへ展開し、ショートカットを変更します。アンインストールするには終了後に展開先を削除します。
