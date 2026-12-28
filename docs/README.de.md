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

- Wähle unter **Einstellungen → Angezeigte Dienste** mindestens einen Dienst aus. Quota merkt sich deine Auswahl und passt die Höhe des Widgets an. Ausgeblendete Dienste werden weder automatisch noch manuell abgefragt.
- Ziehe das Fenster am Namen eines Dienstes an die gewünschte Stelle. Mit der Stecknadel bleibt es im Vordergrund. Größe und Transparenz änderst du in den **Einstellungen**.
- Quota aktualisiert die Werte alle fünf Minuten. Mit **↻** oder **F5** kannst du sie manuell abrufen. Zwischen zwei Anfragen an denselben Dienst liegen mindestens 30 Sekunden. Je nach Dienst kann die Wartezeit länger sein.
- Ein Strich (`—`) bedeutet, dass für den Zeitraum kein eigenes Limit gilt oder noch keine Daten vorliegen. Die blasse Zahl neben `!` ist der letzte bekannte Wert. Prüfe deine Anmeldung und dein Abo beim betreffenden Dienst.
- Per Rechtsklick öffnest du die Anleitung. Mit **×** beendest du Quota. Öffnest du `Quota.exe` erneut, startet das Widget neu.

## Anmeldung und Updates

Quota ist ein inoffizielles Widget. Installiere die offiziellen Windows-CLIs separat und füge sie zum PATH hinzu. Sie übernehmen die Anmeldung und die Erneuerung der Sitzung. Quota sendet keine Chatnachrichten oder Aufgaben und ändert die Statuszeile nicht.

Für Codex brauchst du ein ChatGPT-Konto und `codex app-server --stdio`. Bei Claude Code prüft `claude auth status --json` die Anmeldung mit einem Abo. Ab Version 2.1.358 werden nur Versionen unterstützt, bei denen die lokale Ausführung von `/usage` geprüft wurde (derzeit 2.1.358). Bei Anzeichen eines Modellaufrufs sperrt Quota die Version für weitere Abfragen. Ab Antigravity CLI 1.5.22 zeigt Quota aus `agy usage --json` nur die Gemini-Kontingente an.

Beim Start werden alle Dienste parallel abgefragt. Wenn du den Mauszeiger über einen Wert bewegst, siehst du die lokale Uhrzeit der nächsten Zurücksetzung. Abgelaufene Werte erscheinen als `—`. Ist die Uhrzeit unklar, bleibt die Prozentangabe sichtbar. Bei vorübergehenden Fehlern bleiben nur gültige Werte desselben bestätigten Kontos sichtbar. Bei grauen Werten zeigt der Tooltip den letzten Abruf an. Erkennt Quota beim Aktualisieren eine Abmeldung oder einen Kontowechsel, verwirft es die bisherigen Werte.

Kontingente bleiben nur im Arbeitsspeicher. Alte Cachedateien werden ignoriert. Einstellungen, Wartezeiten, Betriebsstatus und gesperrte Versionen liegen in `%LOCALAPPDATA%\Quota`. Zum Aktualisieren beendest du Quota, entpackst die neue Version in einen neuen Ordner und passt die Verknüpfungen an. Zum Deinstallieren schließt du Quota und löschst den Programmordner.
