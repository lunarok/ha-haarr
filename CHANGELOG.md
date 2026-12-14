# Changelog

All notable changes to HAarr, in English and French. Each section is added by the release workflow from the notes of the merged pull request.

Toutes les évolutions notables de HAarr, en anglais et en français. Chaque section est ajoutée par le workflow de release à partir des notes de la pull request fusionnée.

<!-- releases -->

## [0.0.2] - 2026-12-14

### English

#### New features
- Add Prowlarr or Sonarr from the UI (config flow): application type, URL, API key, certificate check. Errors are translated: unreachable, API key refused, wrong application, version too old (Prowlarr 1.0, Sonarr 4.0).
- Re-authentication when the API key is refused, and reconfiguration (address, key, certificate check).
- One device per application, with a Health binary sensor (problem class, messages as attribute) and a Version diagnostic sensor.
- One Home Assistant repair per warning or error reported by the application, with its help link; the repair disappears once the problem is solved.
- Option: status and health refresh interval (15 min by default).
- Diagnostics with the API key, the URL and the local paths redacted.
- Original icon and logo.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Ajout de Prowlarr ou de Sonarr depuis l'interface : type d'application, URL, clé d'API, vérification du certificat. Erreurs traduites : injoignable, clé refusée, mauvaise application, version trop ancienne (Prowlarr 1.0, Sonarr 4.0).
- Réauthentification quand la clé d'API est refusée, et reconfiguration (adresse, clé, vérification du certificat).
- Un appareil par application, avec un capteur binaire Santé (classe problème, messages en attribut) et un capteur de diagnostic Version.
- Une réparation Home Assistant par avertissement ou erreur signalé par l'application, avec son lien d'aide ; elle disparaît une fois le problème résolu.
- Option : fréquence de lecture de l'état et de la santé (15 min par défaut).
- Diagnostics avec la clé d'API, l'URL et les chemins locaux masqués.
- Icône et logo originaux.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.0.1] - 2026-12-14

### English

#### New features
- Repository skeleton for the `haarr` integration (manifest, HACS metadata, English and French translations).
- CI: Ruff, pytest, hassfest, HACS validation, translation keys check.
- Pull request checks: bilingual release notes, version bump, no links to Claude conversations.
- Every merged pull request is released automatically, with `haarr.zip` and an updated `CHANGELOG.md`.

### Français

#### Nouveautés
- Squelette du dépôt pour l'intégration `haarr` (manifeste, métadonnées HACS, traductions anglaise et française).
- CI : Ruff, pytest, hassfest, validation HACS, vérification des clés de traduction.
- Contrôles des pull requests : notes de version bilingues, montée de version, aucun lien vers une conversation Claude.
- Chaque pull request fusionnée est publiée automatiquement, avec `haarr.zip` et un `CHANGELOG.md` mis à jour.
