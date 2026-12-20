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

Quota は非公式アプリです。各サービスに利用状況を直接問い合わせます。AI にメッセージを送信することはありません。ログイン方法や内部 API の変更で取得できなくなる場合があります。

- Codex では `auth.json` に保存された ChatGPT のログイン情報を使います。Claude Code の認証を更新すると、`.credentials.json` も更新されます。
- Antigravity では、Windows に保存されたログイン情報の更新日時を10秒ごとに確認します。アカウントが変わると以前の値を消去し、Antigravity のみ再取得します。認証の更新が必要な場合や Google からプロジェクト情報が返されない場合は、バックグラウンドで `agy usage` を実行します。

更新時はアプリを終了し、新しいフォルダーに展開してショートカットのリンク先を変更してください。設定と前回の取得結果は `%LOCALAPPDATA%\Quota` に保存されます。キャッシュに認証トークンは含まれません。削除するにはアプリを終了して展開先を削除し、設定も不要なら保存先も削除します。
