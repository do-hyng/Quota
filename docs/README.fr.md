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

- Dans **Paramètres → Services à afficher**, sélectionnez au moins un service. Quota mémorise votre choix et adapte la hauteur du widget. Les services masqués sont ignorés lors des actualisations automatiques et manuelles.
- Faites glisser le nom d’un service pour déplacer la fenêtre. Cliquez sur l’épingle pour la garder au premier plan. Réglez la taille et la transparence dans les **Paramètres**.
- Les données sont actualisées toutes les cinq minutes. Pour les actualiser manuellement, cliquez sur **↻** ou appuyez sur **F5**. Deux demandes au même service sont espacées d’au moins 30 secondes. Le service peut imposer un délai plus long.
- Un tiret (`—`) indique qu’il n’y a pas de plafond spécifique pour cette période ou que les données ne sont pas encore disponibles. Le nombre grisé à côté de `!` correspond à la dernière valeur connue. Vérifiez votre connexion au service et votre abonnement.
- Un clic droit permet d’ouvrir le guide d’utilisation. Cliquez sur **×** pour quitter. Pour redémarrer le widget, relancez `Quota.exe`.

## Connexion et mises à jour

Quota est un widget non officiel. Installez séparément les CLI officielles pour Windows et ajoutez-les au PATH. Chaque CLI gère la connexion et le renouvellement de la session. Quota n’envoie ni message ni tâche et ne modifie pas la barre d’état.

Codex nécessite un compte ChatGPT et la prise en charge de `codex app-server --stdio`. Pour Claude Code, `claude auth status --json` vérifie l’abonnement. À partir de la version 2.1.358, seules les versions pour lesquelles l’exécution locale de `/usage` a été vérifiée sont acceptées (actuellement la 2.1.358). Tout signe d’appel à un modèle bloque les consultations avec cette version. Avec Antigravity CLI 1.5.22 ou ultérieure, seuls les quotas Gemini renvoyés par `agy usage --json` sont affichés.

Au démarrage, les services sont interrogés en parallèle. Survolez un pourcentage pour voir l’heure locale de la prochaine réinitialisation. Un quota expiré s’affiche sous la forme `—`. Si l’heure est incertaine, seul le pourcentage s’affiche. En cas d’erreur temporaire, seules les valeurs encore valides du même compte vérifié sont conservées. Survolez le chiffre grisé pour voir l’heure du dernier relevé. Les anciennes valeurs sont effacées dès qu’une déconnexion ou un changement de compte est détecté.

Les soldes restent en mémoire et l’ancien cache est ignoré. Les réglages, délais de nouvelle tentative, informations d’exécution et versions bloquées sont enregistrés dans `%LOCALAPPDATA%\Quota`. Pour mettre à jour Quota, fermez-le, extrayez le ZIP dans un nouveau dossier et modifiez les raccourcis. Pour le désinstaller, fermez-le et supprimez le dossier du programme.
