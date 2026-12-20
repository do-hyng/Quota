# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch** · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota zeigt dir auf dem Windows-Desktop, **wie viel von deinem Kontingent noch übrig ist**. Für Codex, Claude Code und Antigravity siehst du das Fünf-Stunden-Limit und das Wochenlimit auf einen Blick.

[**Für Windows herunterladen (64 Bit)**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Versionshinweise](https://github.com/do-hyng/Quota/releases)

![Verfügbare Kontingente in der deutschen Ansicht von Quota](../assets/preview-de.png)

Links siehst du das Kontingent für fünf Stunden, rechts das Wochenkontingent. **Bei 82 % sind noch 82 % verfügbar.** Wenn du den Mauszeiger über einen Wert bewegst, siehst du, wie lange es noch bis zum nächsten Reset dauert.

## Erste Schritte

1. Klicke mit der rechten Maustaste auf die heruntergeladene ZIP-Datei und wähle **Alle extrahieren**. Öffne den Ordner `Quota` und doppelklicke auf `Quota.exe`. Lass den Ordner `_internal` neben der EXE-Datei liegen. Python ist enthalten.
2. Klicke rechts auf das Zahnrad und wähle **Language → Deutsch**. Die Sprache wechselt sofort und bleibt auch nach einem Neustart eingestellt.
3. Wenn du bei den jeweiligen Tools schon angemeldet bist, warte einen Moment. Andernfalls installiere nur die Tools, die du nutzt, und führe den passenden Befehl in Windows Terminal aus.

| Installation | Anmeldung | Konto |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT-Konto |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Konto mit Claude-Abo |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google-Konto |

Klicke nach der Anmeldung auf **↻**. Die Anmeldung im Browser oder in der Chat-App allein reicht unter Umständen nicht aus. Dein Antigravity-Kontingent kannst du auch mit `agy usage` abrufen.

## Bedienung

- Ziehe das Fenster am Namen eines Dienstes an die gewünschte Stelle. Mit der Stecknadel bleibt es im Vordergrund. Größe und Transparenz änderst du in den **Einstellungen**.
- Quota aktualisiert die Werte alle fünf Minuten. Mit **↻** oder **F5** kannst du sie manuell abrufen. Zwischen zwei Anfragen an denselben Dienst liegen mindestens 30 Sekunden. Je nach Dienst kann die Wartezeit länger sein.
- Ein Strich (`—`) bedeutet, dass für den Zeitraum kein eigenes Limit gilt oder noch keine Daten vorliegen. Die blasse Zahl neben `!` ist der letzte bekannte Wert. Prüfe deine Anmeldung und dein Abo beim betreffenden Dienst.
- Per Rechtsklick öffnest du die Anleitung. Mit **×** beendest du Quota. Öffnest du `Quota.exe` erneut, startet das Widget neu.

## Anmeldung und Updates

Quota ist eine inoffizielle App. Sie fragt die Kontingente direkt bei den Diensten ab und sendet keine Nachrichten an die Modelle. Änderungen am Anmeldeverfahren oder an internen Schnittstellen können den Abruf unterbrechen.

- Für Codex nutzt Quota die in `auth.json` gespeicherte ChatGPT-Anmeldung. Beim Erneuern der Anmeldedaten von Claude Code aktualisiert Quota die Datei `.credentials.json`.
- Alle zehn Sekunden prüft Quota, ob sich die in Windows gespeicherten Antigravity-Anmeldedaten geändert haben. Nach einem Kontowechsel verwirft Quota die alten Werte und ruft nur die Daten für Antigravity neu ab. Wenn die Anmeldung erneuert werden muss oder Google kein Projekt zurückgibt, läuft `agy usage` im Hintergrund.

Für ein Update schließt du Quota, entpackst die neue Version in einen neuen Ordner und passt deine Verknüpfungen an. Einstellungen und letzte Werte bleiben unter `%LOCALAPPDATA%\Quota` erhalten. Der Cache enthält keine Anmeldetokens. Zum Deinstallieren schließt du Quota und löschst den Programmordner. Wenn du auch die Einstellungen entfernen möchtest, lösche zusätzlich den Datenordner.
