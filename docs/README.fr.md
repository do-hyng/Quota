# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota est un widget Windows qui affiche **la part de votre quota encore disponible** sur Codex, Claude Code et Antigravity, pour cinq heures et pour la semaine.

[**Télécharger pour Windows 64 bits**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Notes de version](https://github.com/do-hyng/Quota/releases)

![Exemple de quotas disponibles dans l’interface française](../assets/preview-fr.png)

La colonne de gauche correspond au quota de cinq heures, celle de droite au quota hebdomadaire. **Si le widget affiche 82 %, il vous reste 82 % du quota.** Survolez un pourcentage pour voir le temps restant avant la réinitialisation.

## Premiers pas

1. Faites un clic droit sur le fichier ZIP téléchargé et sélectionnez **Extraire tout**. Dans le dossier `Quota`, double-cliquez sur `Quota.exe`. Laissez le dossier `_internal` à côté de l’exécutable. Python est inclus.
2. Cliquez sur la roue dentée à droite, puis choisissez **Language → Français**. Le changement est immédiat et votre choix est conservé au prochain démarrage.
3. Si vous avez déjà ouvert une session dans les outils ci-dessous, patientez quelques secondes. Sinon, installez uniquement ceux que vous utilisez et lancez la commande correspondante dans le Terminal Windows.

| Installation | Commande de connexion | Compte |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | Compte ChatGPT |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Compte associé à votre abonnement Claude |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Compte Google |

Une fois la connexion établie, cliquez sur **↻**. Une connexion au site ou à l’application de discussion ne suffit pas toujours. Vous pouvez aussi consulter votre quota Antigravity avec `agy usage`.

## Utiliser le widget

- Faites glisser le nom d’un service pour déplacer la fenêtre. Cliquez sur l’épingle pour la garder au premier plan. Réglez la taille et la transparence dans les **Paramètres**.
- Les données sont actualisées toutes les cinq minutes. Pour les actualiser manuellement, cliquez sur **↻** ou appuyez sur **F5**. Deux demandes au même service sont espacées d’au moins 30 secondes. Le service peut imposer un délai plus long.
- Un tiret (`—`) indique qu’il n’y a pas de plafond spécifique pour cette période ou que les données ne sont pas encore disponibles. Le nombre grisé à côté de `!` correspond à la dernière valeur connue. Vérifiez votre connexion au service et votre abonnement.
- Un clic droit permet d’ouvrir le guide d’utilisation. Cliquez sur **×** pour quitter. Pour redémarrer le widget, relancez `Quota.exe`.

## Connexion et mises à jour

Quota est une application non officielle. Elle interroge directement chaque service sans envoyer de message aux modèles. Une modification de la procédure de connexion ou des API internes peut interrompre la récupération des données.

- Pour Codex, Quota utilise la session ChatGPT enregistrée dans `auth.json`. Lors du renouvellement des identifiants de Claude Code, elle met à jour `.credentials.json`.
- Toutes les dix secondes, Quota vérifie si les identifiants Antigravity ont changé dans Windows. Si vous changez de compte, seule la valeur d’Antigravity est effacée puis actualisée. Si la session doit être renouvelée ou si Google ne renvoie aucun projet, Quota lance `agy usage` en arrière-plan.

Pour installer une mise à jour, fermez Quota, extrayez la nouvelle version dans un autre dossier et mettez vos raccourcis à jour. Les réglages et les dernières valeurs restent dans `%LOCALAPPDATA%\Quota`. Le cache ne contient aucun jeton d’authentification. Pour désinstaller Quota, fermez le widget et supprimez le dossier du programme. Supprimez aussi le dossier de données pour effacer les réglages.
