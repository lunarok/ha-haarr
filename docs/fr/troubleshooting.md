# Dépannage et FAQ

🇬🇧 [English version](../en/troubleshooting.md)

## Les entités sont indisponibles

L'application n'a pas pu être lue au dernier rafraîchissement. Le journal en donne la
raison (délai dépassé, erreur HTTP). Vérifiez que l'application tourne et que Home
Assistant joint son adresse. Les entités reviennent au rafraîchissement réussi suivant.

## Home Assistant demande une nouvelle clé d'API

L'application a refusé la clé (elle a été régénérée). Ouvrez la notification et
saisissez la clé actuelle, depuis **Settings → General → Security** dans l'application.

## Une réparation « contrôle de santé » apparaît

C'est l'application elle-même qui signale un problème (indexeur en panne, dossier
racine manquant, mise à jour...). Corrigez-le dans l'application ; la réparation
disparaît au contrôle suivant. Le lien **En savoir plus** ouvre la page d'aide du problème.

## La liste des indexeurs non ajoutés semble fausse

- Elle est lue une fois par jour par défaut : appuyez sur **Relire**.
- Vérifiez les [options](configuration.md#prowlarr) : langues, indexeurs adultes et semi-privés.
- Un indexeur ajouté sous un autre nom est reconnu par sa définition.

## Diagnostics

**Paramètres → Appareils et services → HAarr → ⋮ → Télécharger les diagnostics**. La
clé d'API, l'URL et les chemins locaux sont retirés ; les réglages des indexeurs ne
sont pas inclus. Joignez le fichier à un [ticket](https://github.com/lunarok/ha-haarr/issues).

## FAQ

**Ai-je encore besoin des intégrations Sonarr ou Radarr officielles ?** Non : HAarr
couvre leurs capteurs à venir, recherchés ou manquants, file d'attente et
bibliothèque, ainsi que le calendrier. Les deux peuvent tourner ensemble le temps de
comparer.

**Lidarr, Readarr ?** Prévus après Prowlarr, Sonarr et Radarr ; le code est prévu
pour les ajouter.

**HAarr est-il un projet Servarr officiel ?** Non, il n'est pas affilié aux projets Servarr.
