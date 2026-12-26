# CHANGELOG

## Non publié

## [1.65.0] — 2026-12-26 — Machine Linux sans Home Assistant (LINKY-01)

- Machine Linux sans Home Assistant (LINKY-01) : une cible de sauvegarde dont l'adresse commence par `ssh://` est lue par SSH, avec une clé limitée à deux demandes. Tsunade analyse son journal système, et ses réglages sont chiffrés avec `age` puis envoyés sur iCloud, avec contrôle d'intégrité et rétention. Les anciennes archives Home Assistant de la machine sont conservées.

## [1.64.1] — 2026-12-23 — Vision redémarrée seule (par exemple par `ohana vision-access`)

- Vision redémarrée seule (par exemple par `ohana vision-access`) : l'Agent lui renvoie l'infrastructure dès qu'elle répond de nouveau. Vision ne la garde qu'en mémoire et affichait une maison vide jusqu'au renvoi périodique, cinq minutes au plus tard.

## [1.64.0] — 2026-12-23 — Sécurité

- Sécurité : `cryptography` passe de la version 46 à la version 51. L'ancienne version contenait des failles publiées, corrigées depuis.
- Entretien : le code jamais branché est retiré (`recovery`, `persistence`, `observation/health`, l'essentiel de `core`, l'ancien plugin Shelly). L'ancien fichier `shelly-telemetry.yaml` reste accepté.
- Entretien : l'assemblage de l'Agent est découpé en fonctions plus courtes, sans changement de comportement.
- Certificats surveillés : celui de Vision s'ajoute à la règle préventive (à surveiller sous 30 jours, urgent sous 7 jours) dès que HTTPS y est activé.
- Envoi des observations à Vision : une connexion coupée pendant l'attente de la réponse arrêtait le fil d'envoi jusqu'au redémarrage de l'Agent. Elle compte désormais comme une panne passagère, et une erreur imprévue (base verrouillée, disque plein) ne coûte plus qu'une passe. Le même défaut est corrigé pour l'instantané d'infrastructure.
- Envoi des observations à Vision : une observation refusée pour son contenu (HTTP 400, 413 ou 422) est abandonnée avec un avertissement au journal, au lieu d'être renvoyée sans fin en bloquant toutes les suivantes. Une observation impossible à encoder en JSON ne bloque plus non plus son lot.
- Sauvegardes Home Assistant, rangement à plat : les archives sont publiées dans `Backups/<cible>/`, sans sous-dossiers année et mois. Les archives déjà rangées par mois restent vérifiées et comptées par la rotation. Après chaque sauvegarde, les dossiers vides de la cible sont supprimés (sans effet sur le résultat de la sauvegarde s'ils résistent). INFRA-01 garde un dossier par sauvegarde.

## [1.63.0] — 2026-12-13 — Redémarrage d'INFRA-01 sur demande

- Redémarrage d'INFRA-01 sur demande : `POST /v1/system/updates/reboot` (administration et compagnon, sans paramètre) demande à l'assistant root `ohana-system-reboot` de l'Installer de redémarrer la machine. L'Agent refuse la demande tant que le système ne signale pas de redémarrage requis, et tant qu'une opération apt ou un redémarrage est en cours. L'état de l'assistant (`reboot_installed`, `helper.reboot`) est publié ; sans lui, actualisation et mise à jour continuent de fonctionner. Nécessite Ohana-Installer à jour sur INFRA-01.

## [1.62.0] — 2026-12-04 — WireGuard, plugin refondu sur la réalité de l'installation

- WireGuard, plugin refondu sur la réalité de l'installation : seul le module complémentaire Home Assistant est surveillé, par son entité « Running » (`entity_id` du service). La page du plugin porte l'adresse de Home Assistant et le jeton. Tout le contrôle Freebox OS est retiré, commande `ohana-agent-authorize-freebox` comprise. Un `wireguard.yaml` déjà installé se charge toujours : ses clés `app_id`, `app_version` et `app_token` sont ignorées. Un service WireGuard activé sans `entity_id` est refusé.

## [1.61.0] — 2026-12-04 — WireGuard en module complémentaire Home Assistant

- WireGuard en module complémentaire Home Assistant : un service WireGuard qui déclare `entity_id` est surveillé par l'entité « Running » du module (seul `on` est sain), avec le jeton Home Assistant (`access_token`, ou la variable `OHANA_HOME_ASSISTANT_TOKEN`), masqué par l'administration. Sans `entity_id`, la Freebox est interrogée comme avant.
- Incidents Tsunade, serveur WireGuard retiré ou désactivé : son incident est clos au démarrage de l'Agent. N'étant plus observé, il restait actif indéfiniment.

## [1.60.1] — 2026-11-16 — Tsunade, erreurs de journaux en hausse

- Tsunade, erreurs de journaux en hausse : la règle préventive ignore désormais les composants acceptés dans Vision, comme le contrôle quotidien (sauf les lignes critiques). Elle ne regardait que les signatures acceptées : « ZWAVE-01 : « … info z-wave-server: client disconnected » en hausse » restait affiché alors que le composant « Z-Wave JS (serveur) » avait été accepté le 16 novembre. Cette ligne, laissée par la sonde Z-Wave d'Ohana, est stable à environ 717 par jour depuis le 9 novembre ; la « hausse » venait de la référence, faite de contrôles d'octobre où elle n'apparaissait pas.

## [1.60.0] — 2026-11-16 — Incidents Tsunade

- Incidents Tsunade : `GET /v1/incidents/{incident_id}/older` sert la page suivante de l'historique, les 100 incidents résolus ouverts avant l'incident donné (`has_more` dit s'il en reste). La page est découpée sur (début, identifiant) : un incident qui s'ouvre ou se ferme entre deux pages ne fait ni doublon ni trou. La liste `GET /v1/incidents/all` reste limitée aux 100 derniers ; Vision s'en sert pour remonter au-delà.
- Incidents Tsunade : chaque incident porte `opening_message`, le symptôme enregistré à l'ouverture. Une fois l'incident résolu, `message` ne dit plus que le retour à la normale (« Host healthy », « DNS resolution succeeded… ») ; Vision retrouve ainsi un incident passé par son symptôme.

## [1.59.3] — 2026-11-16 — Journaux, composants Z-Wave

- Journaux, composants Z-Wave : les lignes de l'add-on Z-Wave JS UI (`zwavejs2mqtt`) ne tombent plus dans « Autre ». Celles de son serveur WebSocket (`z-wave-server`) forment le composant « Z-Wave JS (serveur) », les autres « Z-Wave JS UI » ; les lignes du contrôleur restent « Z-Wave JS (contrôleur) ». Sur zwave-01, l'incident de journaux ouvert depuis le 6 novembre venait surtout de « client disconnected », environ 720 lignes par jour laissées par la sonde Z-Wave d'Ohana elle-même (une connexion toutes les 120 s) : rangées dans « Autre », elles échappaient à l'acceptation du contrôleur. Le serveur peut désormais être accepté seul, sans masquer le pilote ni le reste de l'add-on.

## [1.59.2] — 2026-11-16 — Z-Wave, nœud retiré

- Z-Wave, nœud retiré : quand un nœud disparaît de Z-Wave JS, la découverte retire aussi sa position des dispositions de la topologie. Vision refusait sinon chaque instantané d'infrastructure (HTTP 422, « topology layouts reference unknown devices ») : le 15 novembre, après la suppression de la Sonnette (nœud 25), la vue Infrastructure est restée vide jusqu'à la correction manuelle d'`infrastructure.yaml` le 16 au matin.
- Z-Wave, incidents : après chaque découverte complète, Tsunade clôt l'incident d'un nœud qui n'existe plus dans Z-Wave JS (« La surveillance de cette capacité a été retirée de l'architecture. »), comme il le faisait déjà pour un équipement réseau retiré. L'incident « silence » de la Sonnette restait actif indéfiniment, faute d'observation pour le résoudre. Une découverte en échec ne clôt rien.

## [1.59.1] — 2026-11-15 — Z-Wave

- Z-Wave : la dépendance `zwave-js-server-python` est bornée à `<0.75`. La mise à jour du 15 novembre (Agent 1.59.0) avait installé la 0.75.0, publiée le 12 novembre, qui n'accepte que le schéma d'API 52 : le serveur Z-Wave JS 3.11.0 de zwave-01 était refusé (« Z-Wave JS Server version (3.11.0) is incompatible »), la découverte n'aboutissait plus et aucun nœud n'était surveillé. Conséquence visible : un nœud supprimé de Z-Wave JS (la Sonnette, nœud 25) réapparaissait depuis `infrastructure.yaml` au redémarrage et y restait. La borne pourra être relevée quand le serveur Z-Wave JS gérera le schéma 52.

## [1.59.0] — 2026-11-15 — Gravité des incidents

- Gravité des incidents : un contrôle en échec n'ouvre plus d'office un incident « critique ». La gravité tient compte de ce que `infrastructure.yaml` déclare : un service en échec est critique seulement si son champ `critical` est vrai, sinon l'incident est « dégradé » ; un équipement absent du réseau est critique s'il porte `metadata.critical: true` ou, par défaut, s'il héberge un service critique actif ; un équipement découvert (nœud Z-Wave) n'est jamais critique. Ce que l'infrastructure ne décrit pas (santé de l'hôte, sauvegardes) garde sa gravité, et un fichier illisible ne masque rien : la panne reste critique. Un incident ouvert est requalifié à l'observation suivante. Conséquences : la notification « incident critique », l'état « Konoha : critique » de Shizune et la tête de liste ne concernent plus la téléinformation, la télémétrie, la synchronisation AdGuard ou un appareil secondaire, sauf déclaration contraire.
- Compagnon Shizune : le listener compagnon expose l'état des mises à jour du système de l'hôte (`GET /v1/system/updates` : verdict, compteurs, âge des listes, redémarrage requis, avancement des assistants ; jamais la liste des paquets) et les demandes `POST /v1/system/updates/refresh` et `/v1/system/updates/apply`, sans paramètre, avec les mêmes refus que depuis Vision. Aucune autre route système n'est ouverte au compagnon.

## [1.58.1] — 2026-11-09 — Prise connectée

- Prise connectée : Ohana ne coupe plus que la prise qu'il a lui-même allumée. Un arrêt lancé par Ohana ne suffisait qu'à lui seul à justifier la coupure, même pour une prise déjà allumée, et ce motif restait valable des heures plus tard : le 9 novembre, un PC démarré puis éteint à la main a vu sa prise coupée à cause du cycle de 05:00. Une prise allumée par le propriétaire, ou laissée allumée, n'est plus jamais coupée.

## [1.58.0] — 2026-11-09 — Plugin « Prise connectée » (`power_plug`, désactivé par défaut) pour l

- Plugin « Prise connectée » (`power_plug`, désactivé par défaut) pour le PC de Katsuyu : l'Agent allume la prise Home Assistant (service `switch.turn_on`) avant un Wake-on-LAN, attend `boot_delay_seconds` (15 s) puis envoie les paquets, et coupe la prise une fois le PC éteint, pour que Bubule soit hors tension presque en permanence (surtensions) et reste joignable même pendant une absence. Réglages dans `plugins/power-plug.yaml` (modèle `power-plug.example.yaml`, créé par la mise à jour) et dans Vision, page Plugins : adresse de Home Assistant, interrupteur, capteur de puissance optionnel, délais. Le jeton d'accès est enregistré dans ce fichier (mode 600 quand c'est permis), masqué à la lecture (`access_token_configured`) et conservé quand il est laissé vide à l'enregistrement, comme pour les autres plugins ; aucun fichier de jeton séparé. Le bouton « Tester » lit la prise sans la commander. La coupure n'a lieu que si le PC est démontrablement éteint : après un arrêt lancé par Ohana, consommation sous `idle_watts` (5 W) pendant `idle_confirm_seconds` (30 s) quand `power_entity_id` est configurée, sinon `shutdown_grace_seconds` (300 s) après l'arrêt ; pour un réveil sans réponse ou un PC éteint à la main, seulement avec une consommation mesurée et une prise allumée par Ohana. Jamais pendant qu'un job tourne, qu'un réveil est en cours ou qu'une relance est due. Une prise illisible ou qui refuse la commande ne bloque jamais le réveil (comportement d'avant la prise) ; une coupure en échec est retentée sans bruit et signalée une fois. Une modification enregistrée dans Vision s'applique sans redémarrage. Le journal du cycle gagne `plug_on`, `plug_off` et `plug_failed` (ignorés par les règles du cycle de réveil), `wake_sent` porte `plug` et `wol_delay_seconds`, et `GET /v1/jobs/wake-on-lan` expose `power_plug` quand la prise est active.

## [1.57.0] — 2026-11-07 — Alerte Z-Wave sur la dernière connexion d'un équipement

- Alerte Z-Wave sur la dernière connexion d'un équipement : `last_seen_alert_minutes` (nœuds sur secteur) et `sleeping_last_seen_alert_minutes` (nœuds sur batterie) dans `zwave.yaml`. Un nœud vivant sans contact au-delà du délai passe en `degraded` avec un message « n'a pas donné signe de vie depuis N min ». Désactivé par défaut ; un nœud sans date de dernier contact n'est jamais jugé silencieux. `last_seen` est désormais exprimé en heure de Paris, et les nœuds exposent `last_seen_age_seconds`, `silence_threshold_minutes` et `silent`.

## [1.56.0] — 2026-11-06 — Synthèse Shizune

- Synthèse Shizune : le bloc `logs` porte `last_check` (`state` : `succeeded`, `failed`, `running`, `waiting` ou `none`, et `at`), l'état du dernier contrôle quotidien des journaux. `checked_at` désigne désormais le dernier contrôle *réussi* (un contrôle en cours ou en échec ne l'efface plus). Quand le dernier contrôle a échoué, une source sans incident passe à `unknown` (« Non vérifié ») au lieu de « Aucune anomalie ». Sans effet pour Vision. `latest_for_incident` accepte un filtre de statut.

## [1.55.0] — 2026-11-04 — Mémoire

- Mémoire : le diagnostic en production (1.54.1) montre que les objets vivants de l'Agent restent stables (environ 107 000, 0,7 Mo suivis) alors que la mémoire résidente monte de 20 à 25 Mo par jour : ce n'est pas une fuite d'objets mais la sonde Z-Wave JS, qui charge tout l'état du contrôleur (environ 8 Mo de dictionnaires en cycles) chaque minute. Après chaque sonde, `release_freed_memory()` lance le ramasse-miettes et `malloc_trim` pour rendre les pages libres au système. À mesurer après déploiement dans la règle `memory_growth`.
- « Mettre à jour » : la demande réutilise la dernière lecture apt (au plus 2 minutes) au lieu de relancer la simulation, trop lente sur INFRA-01 et plus longue que le délai de Vision (« Ohana-Agent administration is unavailable: timed out » alors que l'assistant démarrait bien).

- Contrôle DNS : un échec isolé n'ouvre plus d'incident. `failure_threshold` (2 par défaut dans `dns.yaml`, 1 dans la configuration interne) compte les échecs consécutifs par serveur et par nom ; le premier est « inconnu », le deuxième est critique comme avant. Sur LINKY-01, 10 des 20 incidents `dns.resolve` du mois duraient moins de deux minutes (un seul contrôle manqué).
- Maintenance préventive : `all_rules()` rassemble les définitions de règles en un seul endroit et la mise en sourdine s'appuie dessus. Conséquence visible : les règles `backup_restore`, `icloud_session`, `backup_freshness` et `adguard_protection` peuvent désormais être ignorées (elles étaient refusées à tort), et un test compare cette liste aux règles réellement évaluées.
- `AdministrationService` est répartie en cinq modules (`service_companion`, `service_jobs`, `service_logs`, `service_preventive`, `service_system`) qui ajoutent leurs méthodes à la classe : de 2 265 à 853 lignes dans `service.py`, sans changement de comportement ni d'API.
- Retrait d'alias dépréciés sans appelant : `PluginRuntime.state()` (remplacé par `get_state()`), `device_name`, `power` et `energy` sur le résultat de télémétrie Home Assistant, l'attribut `shelly_telemetry_config` de la ligne de commande (l'option `--shelly-telemetry-config` reste acceptée) et `ohana_agent.infrastructure.Observation`. Les formes de configuration héritées (fichier `shelly-telemetry.yaml`, mode Linky par Home Assistant, vérification HTTP de Z-Wave JS UI) sont conservées tant que la configuration d'INFRA-01 n'est pas vérifiée.

## [1.54.1] — 2026-11-04 — Diagnostic de la mémoire de l'Agent

- Diagnostic de la mémoire de l'Agent : `GET /v1/diagnostics/memory` (recensement des objets vivants par type) et `POST /v1/diagnostics/memory/trace` (`{"action": "start"|"stop"}`) démarrent ou arrêtent une trace d'allocations (`tracemalloc`, 12 niveaux) dont le rapport nomme les lignes qui ont grossi depuis le départ. Rien ne tourne tant que le propriétaire ne le demande : la trace coûte de la mémoire et du temps sur INFRA-01. Sert à trouver la fuite de l'Agent signalée par `memory_growth` (+10,9 Mo par jour, jusqu'à +25 Mo certains jours).

## [1.54.0] — 2026-11-04 — Mises à jour système

- Mises à jour système : `GET /v1/system/updates` (opération `system.updates.read`) décrit l'état des paquets de l'hôte de l'Agent sans aucun privilège. `apt-get -s --with-new-pkgs upgrade` simule la mise à jour (paquets en attente, correctifs de sécurité repérés par leur origine, paquets retenus, noyau concerné), complétée par l'âge des listes de paquets, `reboot-required` et la dernière opération apt de l'historique. Des listes de plus de 3 jours donnent le verdict `stale_lists` : un « 0 mise à jour » issu de listes périmées n'est plus présenté comme un système à jour (le 04/11, INFRA-01 avait des listes datant du 09/10, aucune mise à jour automatique n'étant configurée). La simulation est gardée 2 minutes.
- Mises à jour système, actions : `POST /v1/system/updates/refresh` et `/apply` (opérations `system.updates.refresh` et `system.updates.apply`) écrivent une demande pour les assistants de l'Installer (`SystemUpdateRequester`). L'Agent ne lance jamais apt. Une mise à jour est refusée si les listes sont périmées ou si rien n'est en attente, et une demande est ignorée (`busy`) tant qu'un assistant tourne. `GET /v1/system/updates` ajoute l'avancement des deux assistants (`helper`: jamais lancé, en cours, terminé, en échec) ; pendant qu'apt travaille, la dernière liste connue est conservée au lieu d'une simulation sur un système à moitié installé. Demande l'Installer 1.18.0 ou plus récent pour provisionner les assistants.
- Maintenance préventive, échéances : trois règles lisent des relevés pris toutes les 30 minutes par un échantillonneur d'arrière-plan (`preventive_expiry`), jamais pendant un résumé. `system_updates` signale des correctifs de sécurité apt en attente depuis plus de 7 jours (urgent au-delà de 14), un redémarrage requis depuis plus de 7 jours et des listes de paquets périmées (aussitôt). `tls_certificates` signale un certificat expirant sous 30 jours (urgent sous 7 jours ou expiré) : Ohana-Bank (sonde TLS locale sur `127.0.0.1:443`, nom `bank.ohana.lan`, sans confiance accordée), certificats des listeners Katsuyu et Shizune et autorité locale Ohana (fichiers lus, aucun listener sondé). `ha_updates` signale une entité `update.*` de Home Assistant restée « disponible » plus de 14 jours. Ancienneté = jours consécutifs de relevés ; installer les mises à jour la remet à zéro. Sans relevé de moins de 3 jours, la règle affiche « données insuffisantes » au lieu de rassurer. Les trois règles peuvent être ignorées 30 jours comme les autres ; elles n'ouvrent ni incident ni réparation.

## [1.53.0] — 2026-10-30 — Purge des observations traitées

- Tsunade : les identifiants d'observations déjà traitées (`tsunade_processed_observations`) ne sont plus conservés indéfiniment. Chaque ligne porte maintenant sa date de traitement (`processed_at`, heure de Paris) et les lignes de plus de 24 heures sont supprimées une fois par jour, par lots de 20 000. Le 30/10, la table pesait environ 54 Mo sur les 59 Mo de `distributed-jobs.db` (573 000 lignes) et grossissait d'environ 22,5 Mo par jour. La migration date les lignes existantes du jour du démarrage : elles partent 24 heures plus tard. Le fichier ne rétrécit qu'après un `VACUUM` manuel, Agent arrêté.

## [1.52.0] — 2026-10-27 — Investigation des journaux

- Investigation des journaux : quand une collecte complémentaire est terminée et
  réévaluée sans conclure (« Investigation terminée — suite à préciser »), Vision
  peut autoriser une seule fois la même recherche sur les 24 heures précédentes
  (`POST /v1/incidents/{id}/logs/investigate/extend`, source `vision`). Même
  motif, même volume maximal, lecture seule ; l'Agent revérifie la politique avant
  d'enregistrer la demande. La fenêtre de `logs.investigate` passe de deux à 24
  heures au plus (Katsuyu doit aussi accepter cette fenêtre, voir son journal des changements) et
  l'évaluation expose `followup.window_hours` et
  `followup.window_extension_available`.

## [1.51.0] — 2026-10-25 — Maintenance préventive

- Maintenance préventive : la mémoire résidente de l'Agent et de Vision est
  mesurée séparément (`VmRSS` de chaque processus, Vision la publie dans ses
  relevés) et enregistrée chaque jour. La règle `memory_growth` nomme le processus
  qui grossit (au moins 5 Mo par jour et 40 Mo sur 4 jours ou plus) et les alertes
  « mémoire en hausse » et « swap en hausse » d'INFRA-01 citent la mémoire de
  chaque processus. Le 25/10, la mémoire d'INFRA-01 montait de 2 points par jour
  depuis le 09/10 et un redémarrage de l'Agent et de Vision l'a ramenée de 77 % à
  44 % : il restait à savoir lequel des deux grossit.

## [1.50.0] — 2026-10-25 — Phase 10

- Phase 10 : l'Agent lit les comptes rendus qu'Ohana-Installer écrit après
  `ohana restore` (`/var/lib/ohana-installer/restore-reports`, JSON sans secret,
  lus au plus une fois par minute et une seule fois chacun). Une restauration
  d'INFRA-01 réussie, partielle ou échouée entre dans le registre des
  restaurations, marquée « Installer » avec l'étape atteinte ; partielle ou
  échouée, elle est urgente. Un fichier illisible, trop gros ou d'un autre schéma
  est ignoré.
- Télémétrie Home Assistant : une valeur en retard n'ouvre plus d'incident au
  premier relevé. Elle doit l'être deux contrôles de suite (état `UNKNOWN` au
  premier, avec `stale_readings` et un message explicite). 11 des 14 incidents de
  fraîcheur d'octobre ne duraient qu'un contrôle (5 minutes, une occurrence) ; chacun
  lançait un contrôle de journaux et une analyse IA. Une valeur absente reste
  traitée par le délai de grâce de redémarrage de Home Assistant.
- Changements d'heure : `to_paris()` et `paris_now()` renvoient des heures de Paris à
  décalage fixe, pour que toute somme ou différence de Tsunade soit exacte (une
  différence entre deux heures `ZoneInfo` ignore le changement d'heure ; un jour
  de 23 ou 25 heures décalait âges, délais et fenêtres d'une heure). L'affichage
  ne change pas. Le jour de Paris du rattrapage préventif utilise le décalage de
  minuit, pas celui de l'instant. Le test du journal d'accès ne dépend plus d'une
  course entre le serveur et l'assertion.
- Maintenance préventive : règle `backup_freshness`. Une sauvegarde planifiée qui
  n'a pas eu lieu, même sans échec ni incident (tâche perdue, horaire erroné), est
  signalée : en retard au-delà d'un intervalle et demi de son horaire (plus 2 h),
  urgente au-delà de trois intervalles. La dernière sauvegarde est la plus récente
  entre un succès observé et l'horodatage de l'archive relue sur le remote.
- Jobs distribués : les travaux d'un incident de journée (`ai.inference`,
  `logs.health_check`, `logs.investigate`) attendent le prochain lot de 05:00 au
  lieu d'expirer après 15 minutes avec Bubule éteint. Leur délai est prolongé
  jusqu'au réveil planifié (en heures réelles, y compris la nuit de 25 heures) ;
  Bubule n'est pas réveillé en journée. `ai.inference` rejoint les types qui
  déclenchent le réveil de 05:00. Une sauvegarde `backup.infra` demandée à la main
  n'est pas reportée.
- Jobs distribués : un travail qu'aucun worker n'a jamais pris avant son échéance
  (Bubule éteint hors de la fenêtre de réveil de 05:00) reste en `TIMEOUT` mais
  porte maintenant l'erreur `worker.unavailable` et l'événement « no worker
  claimed the job before its timeout », au lieu du message d'un travail en cours
  qui dépasse son délai. Du 11 au 24/10, 34 jobs `ai.inference` et
  `logs.health_check` créés par des incidents en journée ont expiré ainsi ; aucun
  n'avait été pris (tentative 0).
- Phase 10 : l'état de la session iCloud (contrôle horaire de rclone) est conservé
  par Tsunade avec la date depuis laquelle il dure, servi avec les restaurations
  (`GET /v1/backups/restore-tests`, champ `icloud`) et suivi par la règle
  préventive `icloud_session` : une session expirée est urgente, un iCloud
  injoignable ou en erreur depuis plus de 3 heures est signalé. Jusqu'ici l'état
  n'était publié que vers Home Assistant.
- Planificateur : le jour de la semaine d'un horaire Cron compte depuis le lundi
  (`0` lundi … `6` dimanche, contrairement à `crontab`) ; c'est désormais écrit
  dans le README, `docs/Backup.md` et l'exemple de configuration. Les noms `mon`
  à `sun` et leurs plages (`mon-fri`) sont acceptés ; `7` reste refusé. Aucun
  horaire existant ne change (HA-01 `0 2 * * 6` reste le dimanche).
- Maintenance préventive : règle `adguard_protection`. Une protection AdGuard
  suspendue depuis plus de 2 heures (pause longue ou sans fin prévue) est
  signalée avec son heure de fin ; l'Agent lit déjà le réglage de l'origine à
  chaque contrôle de réplication et ne lève jamais la pause.
- Maintenance préventive : règle `storage_health`. L'Agent calcule le temps moyen
  d'une écriture sur la carte SD d'INFRA-01 à partir de `/sys/block/mmcblk0/stat`
  (au moins 20 écritures par mesure) et le volume écrit par jour. Au moins 3 des
  7 derniers jours au-dessus de 100 ms est signalé (urgent au-dessus de 250 ms),
  ainsi qu'une dégradation progressive et un système de fichiers racine remonté
  en lecture seule (urgent). L'ancienne carte était à 284 ms avant sa panne du
  09/10 ; la nouvelle mesure 17 à 20 ms.
- Sauvegardes HAOS : nombre d'archives conservées dans iCloud réglable par cible
  (`remote_retention_count`, 0 = toutes, 1 à 365), comme pour INFRA-01. La
  rotation supprime l'archive et son `.sha256` après validation de la nouvelle,
  ne touche jamais une archive sans `.sha256` et signale un échec à l'étape
  `remote_rotation`.
- Phase 10 : intégrité des archives publiées vérifiée indépendamment de leur
  création. Chaque jour (première passe 30 minutes après le démarrage), l'Agent
  relit en flux, sans rien écrire sur la microSD ni déchiffrer, l'archive la plus
  récente de chaque cible et compare sa taille et son SHA-256 au manifeste
  (INFRA-01) ou au fichier `.sha256` (HAOS) ; pour INFRA-01 il contrôle aussi
  l'en-tête `age`. Une même archive n'est relue qu'une fois par semaine. Une
  archive altérée ou absente est urgente, un remote illisible ne l'est pas, un
  contrôle de plus de 14 jours est signalé. `POST /v1/backups/archives/verify`
  lance un contrôle immédiat.
- Planificateur : une tâche cron à heure fixe ne se déclenche plus deux fois dans
  l'heure répétée du changement d'heure (la sauvegarde HA-01 du 25/10 à 02:00 a
  été faite deux fois).

## [1.49.0] — 2026-10-25 — Restauration des sauvegardes et correctifs du changement d'heure

- Changement d'heure d'automne : l'horloge des jobs est exprimée en décalage
  fixe, car l'arithmétique `ZoneInfo` perd `fold` et refusait un job « créé dans
  le futur » pendant l'heure répétée (la sauvegarde HA-01 de 02:00 le 25/10 a
  échoué à ouvrir son investigation).
- Journal : `httpx` et `httpcore` passent à WARNING hors DEBUG ; la sonde AdGuard
  écrivait environ 14 000 lignes par jour et tronquait la collecte INFRA-01.
- AdGuard : une pause temporaire de la protection, répliquée avec quelques
  secondes d'écart, ne compte plus comme une divergence de `dns.server_config`
  (tolérance de 120 s).
- Test `test_tsunade_local_time` indépendant du jour d'exécution (heure d'été ou
  d'hiver).
- Phase 10 : règle préventive `backup_restore`. Une cible sauvegardée
  (observations `backup.run` réussies) sans restauration déclarée est signalée
  « jamais testée » ; un dernier test partiel ou échoué est urgent ; un dernier
  test réussi de plus de 180 jours est « ancien ». Le résultat d'une
  restauration est déclaré par l'utilisateur (`POST
  /v1/backups/restore-tests/declare`, lecture `GET /v1/backups/restore-tests`),
  conservé avec sa date et sa référence, jamais déduit.


## [1.48.0] — 2026-10-10 — Supervision AdGuard centrée sur la réplication

- Supervision AdGuard recentrée sur le cycle systemd et la cohérence des
  configurations : suppression des requêtes DNS, laissées au plugin DNS.
- Tuile Shizune : âge du dernier cycle réussi, conservé en SQLite et recalculé
  au moment de la synthèse. Les défauts restent prioritaires et les anciennes
  configurations avec `dns_probe_name` restent acceptées.

- Contrôle documentaire D06/D07/D10 : intégration Vision avec observation
  indépendante et file durable ; contrats REST et MQTT distingués de
  l'enveloppe conceptuelle ; guides de démarrage Bash/PowerShell corrigés.
- Clôture du bloc de code de l'ADR de composition, sans modifier sa décision.

## [1.47.0] — 2026-10-10 — Capacité de synchronisation AdGuard

- Administration de la capacité de synchronisation AdGuard : accès masqués,
  validation en lecture seule des deux API, activation et arrêt du moteur depuis
  Vision, indépendamment du plugin de surveillance.
- Helper privilégié limité à deux actions fixes, sauvegarde du choix durable
  d’activation et coordination des changements d’accès avec l’activation.
- La première activation n’exige pas encore les réécritures DNS que son premier
  cycle doit créer. La surveillance conserve ses contrôles de cohérence et DNS.

## [1.46.1] — 2026-10-10 — Listes AdGuard vides

- Correction d’un défaut constaté sur INFRA-01 : certaines API AdGuard renvoient
  `null` pour les listes vides de filtres et de clients. Le plugin les normalise
  en listes vides au lieu d’échouer avec un état non vérifiable.
- Les champs absents, les types incorrects et les vraies divergences restent
  détectés ; aucun secret ni contenu de liste n’est publié.
- Le code corrigé, exécuté en mémoire sous `ohana-agent` sans modifier la
  production, a comparé 16 sections sans divergence et validé les deux DNS.
  Le déploiement du correctif reste à effectuer.

## [1.46.0] — 2026-10-10 — Supervision de la synchronisation AdGuard

- Mise à jour : préparation automatique du service de supervision AdGuard pour
  l'administration Vision, sans ajout manuel de service. Synthèse Shizune enrichie
  d'une tuile « Synchro AdGuard » dans les services essentiels.

- Plugin `adguard_sync.status` : supervision en lecture seule du cycle systemd,
  de sa fraîcheur, des paramètres AdGuard répliqués et de la résolution DNS sur
  les deux instances. Intégration au planificateur, à l'administration et aux
  observations Vision ; configuration absente acceptée avec plugin désactivé.
- Comparaison limitée aux sections activées, sans compteurs locaux des filtres
  ni publication de secrets. Cycle en cours et contrôle impossible explicitement
  inconnus ; aucune action automatique de synchronisation ou de réparation.

# [1.45.1] — Autorisations dans les sauvegardes — 2026-10-09

- Sauvegarde INFRA-01 : export chiffré des autorisations durables Katsuyu,
  Shizune et des inscriptions push, à partir des bases Agent configurées.
  Les jobs et demandes d'appairage en attente ne sont pas exportés.
  Les chemins de sauvegarde local et distribué utilisent le même export.

## [1.45.0] — 2026-10-09 — Réplication DNS des réservations DHCP

### Ajouté

- Commande `ohana-agent-adguard-reservations` : réutilise le lecteur dnsmasq
  pour publier uniquement les réservations DHCP dans `ohana.lan` sur AdGuard
  Home. Les baux dynamiques ne sont jamais lus et aucun wildcard n'est créé.
- Réconciliation des ajouts, changements d'adresse et suppressions avec un
  registre atomique permettant la reprise après timeout ; conservation des
  autres règles et arrêt avant mutation en cas de conflit manuel.
- Mode `--dry-run` et vérification API des réécritures de la réplique après
  exécution du service existant `adguardhome-sync`.

### Exploitation

- Les modèles du cycle systemd et la procédure sont publiés dans Ohana-House
  2.2.0. Leur installation reste explicite après restauration et mise à jour
  de l'Agent ; aucune activation DHCP ou installation DNS automatique.
- Configuration et registre sous `/etc/ohana-agent`, couverts par les
  prochaines sauvegardes iCloud. Le format des anciennes archives est inchangé.
- Validation locale uniquement ; installation et recette DNS réelle sur
  INFRA-01 reconstruit restent à effectuer.

## [1.44.0] — 2026-09-29 — Services essentiels et journaux par équipement pour Shizune

Publiée le jour même de 1.43.1, à la demande de l'utilisateur.

### Ajouté

- Résumé compagnon : `services` donne une tuile par service essentiel configuré
  (DNS, DHCP, MQTT, Home Assistant, Z-Wave, Téléinformation) avec son état
  (sain, dégradé, critique, inconnu) et sa durée mesurée (« 4,6 ms ») ; le pire
  contrôle du type décide. Un service sans mesure de moins de 48 h est
  « inconnu », jamais sain.
- Résumé compagnon : `logs` donne le dernier contrôle des journaux et, par
  équipement (INFRA-01, LINKY-01, ZWAVE-01, HA-01), l'état : attente de
  décision, analyse en cours, à examiner, bruit connu accepté ou rien à signaler.
- `tsunade_capability_state.latency_ms` (migration additive) : dernière durée
  mesurée de chaque contrôle.

## [1.43.1] — 2026-09-29 — La permission d'arrêt survit à une réponse perdue, le contrôle manuel réveille Katsuyu

Publiée le jour même de 1.43.0, à la demande de l'utilisateur.

### Corrigé

- Arrêt de Katsuyu : la permission d'arrêt n'est plus consommée à l'octroi mais
  au rapport de Katsuyu (`shutdown_started` ou `shutdown_vetoed`). Constaté le
  29 septembre : le worker n'avait pas reçu la réponse (Agent occupé à traiter le
  résultat du contrôle, délai dépassé côté Katsuyu) alors que l'Agent avait
  déjà consommé la permission, et Bubule est resté allumé. Une réponse perdue
  est désormais accordée de nouveau au sondage suivant, sans doubler l'entrée du
  journal ; une fois le rapport reçu, la permission est épuisée.
- Le « contrôle manuel des journaux » lancé depuis Vision réveille Katsuyu tout
  de suite (`trigger: manual_check`, sans l'intervalle minimal de réveil) au lieu
  d'attendre la fenêtre de 05:00 : le job restait en attente d'un worker.
## [1.43.0] — 2026-09-29 — Cycles de réveil de Katsuyu expliqués, réveil fiabilisé, reprise bornée des travaux

Publiée le jour même de 1.42.0, à la demande de l'utilisateur.

### Ajouté

- Phase 6, lot 1 : journal des réveils et arrêts de Katsuyu
  (`distributed_worker_power_events`, 200 événements par worker). Chaque cycle
  garde la raison du réveil (travaux en attente par type, ou test manuel), le
  délai de connexion, ce que le worker a exécuté (et ce qui a échoué) à
  l'autorisation d'arrêt, et l'issue rapportée par Katsuyu : arrêt lancé ou
  arrêt refusé avec sa raison. Un Wake-on-LAN impossible à envoyer est aussi
  journalisé. `GET /v1/jobs/workers` ajoute `power_events` (30 derniers, Paris) ;
  route worker `POST /v1/jobs/workers/power` (Katsuyu 0.13.0).
- Phase 6, lot 2 : Wake-on-LAN mesuré et fiabilisé. Un réveil dont l'attente
  (180 s) s'écoule sans connexion est journalisé (`wake_timeout`, daté à
  l'échéance). Tant que du travail attend, le PC est réveillé de nouveau
  10 minutes après (`wake_sent` avec `trigger: retry`), jusqu'à trois
  tentatives ; la troisième sans réponse écrit `wake_abandoned` et les travaux
  suivent leur propre délai. Une connexion peu après l'échéance est notée
  `late`, une connexion bien plus tard (plus de 30 min) `manual` : un PC
  démarré à la main n'est ni compté comme réponse ni arrêté par Ohana.
  `wake_stats` (tentatives, à l'heure, en retard, sans réponse, abandons,
  envois impossibles, délai médian et maximal) accompagne chaque worker de
  `GET /v1/jobs/workers`. Réglages du service : `wake_unanswered_retry_seconds`
  (600) et `wake_max_unanswered_attempts` (3), sans option YAML pour l'instant.
- Phase 6, lot 3 : un travail interrompu (PC éteint, redémarré, worker arrêté :
  le bail de 60 s expire) est repris comme avant, mais au plus trois fois
  (`max_attempts` du dépôt de jobs, 3 par défaut). À la troisième
  interruption il passe en `FAILED` avec l'erreur `worker.interrupted` (« Katsuyu
  s'est arrêté 3 fois pendant ce travail ») au lieu d'être rejoué jusqu'à son
  délai maximal ; pour un travail IA, Tsunade consigne alors le repli déterministe
  habituel, sans conclusion. L'événement de reprise indique la tentative
  (« attempt 1/3 »). La cause reste dans l'activité du worker
  (`last_failure_message`).

### Corrigé

- Journaux par composant : la bibliothèque et l'intégration Home Assistant d'un
  même composant ne font plus deux lignes (Shelly apparaissait deux fois :
  `aioshelly` et `homeassistant.components.shelly`). Alias : `aioshelly`,
  `aioesphomeapi`, `roombapy`, `paho`, `snitun`, `tapo`. Les composants déjà
  acceptés sous l'ancien nom restent acceptés (Roomba, Shelly) : les ids sont
  ramenés à leur nom actuel à la lecture, et « Compter à nouveau » retire
  toutes les variantes.
- Journaux par composant : noms lisibles pour les intégrations vues sur HA-01
  (Home Assistant Cloud, SmartThings, UPnP, TP-Link, Météo-France, iAquaLink,
  CO2 Signal).

## [1.42.0] — 2026-09-29 — Journaux par composant, statistiques et classement des réparations

Publiée le jour même de 1.41.0, à la demande de l'utilisateur.

### Ajouté

- Journaux : chaque anomalie est rattachée à un composant lu dans sa
  signature (Tapo, Kasa, Shelly, Roomba, ESPHome, modèles Home Assistant,
  automatisation, unité Ohana...). `component` et `component_label`
  accompagnent chaque anomalie du contexte de l'incident ; `log_components`
  de `GET /v1/incidents` donne, par source, les composants du dernier
  contrôle avec leurs occurrences et leur gravité.
- Composants acceptés comme connus : `POST /v1/incidents/logs/accepted-components`
  et `.../revoke` (table `tsunade_accepted_log_components`). Un composant
  accepté couvre toutes ses variantes de texte, présentes et futures, sauf les
  lignes critiques ; `GET /v1/incidents/logs/accepted` ajoute `components`.
- Réparations : `GET /v1/repairs/statistics` (par période 7 j / 30 j / depuis
  le début, par réparation, par équipement et par capacité : proposées,
  refusées, exécutées, réussies, échecs, non vérifiées, taux sur les issues
  vérifiées et borne basse à 95 %, délais de décision et de retour à la normale
  médians, causes d'échec).
- Réparations connues classées : `rank`, `score`, `success_rate`,
  `reliability` (jamais éprouvée, à confirmer, fiable, mitigée, instable, peu
  fiable) dans `GET /v1/experiences`. Le rang suit la borne basse de Wilson :
  1 réussite sur 1 ne dépasse pas 19 sur 20. La proposition essaie d'abord la
  réparation connue la plus fiable et signale une réparation instable.
- Maintenance préventive : corrélation entre équipements par dépendance
  déclarée (`depends_on` de deux services de nœuds différents) : dérives
  simultanées reliées (`correlated_upstream`, `correlated_downstream`) et
  incident ouvert en amont (`upstream_incident`), sans cause affirmée.

## [1.41.0] — 2026-09-29 — Durcissement des phases 1 à 5

Déployer avec Vision 1.32.0 (Platform 1.0.134), puis Katsuyu 0.12.0 : un
Agent 1.40 refuse la section `host` du rapport de runtimes (Katsuyu repart
alors sans elle).

Défauts relevés pendant les validations réelles de la Phase 5 (29 septembre ;
scénario Sandbox `agent-restart-quiet`, l'Agent 1.40.0 échoue).

- Vision indisponible : un seul avertissement par panne pour la livraison des
  observations et pour le rafraîchissement de l'infrastructure (les essais
  suivants passent en `DEBUG`), une ligne `INFO` au rétablissement avec le
  nombre d'essais refusés. Pendant la panne, une nouvelle observation ne
  relance plus un envoi : un essai toutes les 10 s (37 avertissements en 50 s
  au démarrage de Vision, un toutes les 10 s pendant un arrêt de 6 min).
- Téléinformation directe : juste après le démarrage de l'Agent, l'absence de
  trame est une observation inconnue tant qu'une fenêtre de fraîcheur ne
  s'est pas écoulée. Le magasin de trames est en mémoire : chaque
  redémarrage ouvrait un incident Linky critique d'une minute.
- `host.health` : `updated_at` à l'heure de Paris (UTC jusqu'ici).
- Agent figé visible dans Home Assistant (processus vivant, boucle bloquée :
  le broker n'envoie jamais le message `offline`). Le résumé MQTT est
  republié à chaque battement (60 s) même inchangé, et ses capteurs portent
  `expire_after` (5 battements) ; tant qu'un composant de l'Agent est muet
  (hors livraison à Vision), le résumé n'est plus publié et Home Assistant
  passe les capteurs Ohana en indisponible. Scénario
  `agent-frozen-heartbeat` : indisponible 6 min après le blocage.
- Détail des vitaux (durcissement de la Phase 5), route `GET /v1/vitals`
  (opération `agent.vitals.read`) lue par la vue Ohana de Vision : retard du
  planificateur (tâches dues non exécutées, dernier cycle), files (livraison à
  Vision, travaux Katsuyu par état), taille des bases SQLite et disque libre,
  croissance sur 7 jours (maximum journalier de `ohana_data_bytes` et de la
  base de Vision, enregistré par Tsunade), rétention des travaux (plus ancien
  travail terminé, purge en retard) et version recommandée : le catalogue de
  la dernière release Platform et la dernière release Katsuyu sont lus sur
  GitHub toutes les 6 h, sans jamais rien installer.
- Rapport de runtimes Katsuyu : section facultative `host` (espace de
  travail, détail du runtime IA, mise à jour), conservée jusqu'au rapport
  suivant qui en apporte une ; colonne `host_json`.
- `host.health` : `ohana_data_bytes`. Tsunade enregistre aussi chaque jour la
  mémoire et le swap (tendances de la Phase 4).
- Maintenance préventive (durcissement de la Phase 4), toujours sans IA ni
  action : quatre nouvelles règles, mémoire et swap, temps de réponse moyen
  quotidien des contrôles DNS, MQTT et réseau réussis, anomalies de journaux
  croissantes sur les contrôles Katsuyu conservés 30 jours (hors anomalies
  acceptées et collectes incomplètes), entités Home Assistant indisponibles
  (relevé horaire de `/api/states` de HA-01 avec l'accès de la télémétrie, le
  minimum quotidien ignore les redémarrages, les entités nouvellement
  indisponibles sont nommées). Évaluateur commun : fenêtre adaptative (7 à
  28 jours de référence, seuil suivant la dispersion habituelle), saisonnalité
  hebdomadaire dès 3 semaines, persistance 4 jours sur 7. Corrélations : deux
  règles en dérive sur un même équipement sont rapprochées, sans cause
  affirmée. Moins d'alertes inutiles : une dérive peut être ignorée 1 à 90
  jours (`POST /v1/preventive/mute`, `/unmute`, opération `preventive.mute`)
  et une dérive déjà suivie par un incident ouvert est listée à part.
- Comparaison plus fine entre incidents (durcissement de la Phase 3) :
  empreinte d'un incident (raisons, message d'ouverture sans les nombres,
  service, anomalies de journaux) et score expliqué. Une réparation connue
  mémorisée pour une autre nature de panne (raisons sans rien en commun)
  n'est plus citée ; la même nature s'ajoute aux critères affichés. La
  proximité dans le temps n'est jamais un critère.
- Historique pour Vision : `POST /v1/incidents/history` (filtres équipement,
  capacité, période, issue : en cours, réparé, action manuelle, revenu seul),
  `GET /v1/equipment/{id}/history` (incidents par capacité, durée cumulée,
  réparations et taux de réussite, actions manuelles, réparations connues),
  `GET /v1/incidents/timeline` (30 jours) et
  `GET /v1/incidents/{id}/similar` ; opération `incidents.history.read`.

## [1.40.0] — 2026-09-28 — Ohana supervise Ohana

Publiée le jour même de 1.39.0, à la demande de l'utilisateur.
Déployer avec Vision 1.31.0, **Vision d'abord** : la sonde traite un Vision
sans `/api/runtime/vitals` comme indisponible (incident critique).

- Vitaux de Katsuyu (Phase 5, lot 4) : nouvelle route worker
  `POST /v1/jobs/workers/runtimes` où Katsuyu déclare l'état du runtime local
  de chaque capacité (`ready`, `unverified`, `missing`, `failed` et sa
  cause). Route distincte de l'enregistrement, qui mettrait fin à un réveil
  par Ohana ; la réponse d'enregistrement ne change pas (Katsuyu 0.9.0 la lit
  strictement). `GET /v1/jobs/workers` ajoute `runtimes`,
  `runtimes_reported_at` et `activity` : dernier job réussi et dernier échec
  (`FAILED`/`TIMEOUT`, message) par capacité, sur les jobs conservés (30 j).
  Aucun incident : l'absence de Katsuyu reste informative.
- Appareils Shizune (`GET /v1/companions`) : dates exposées à l'heure de
  Paris (stockage inchangé) ; `last_seen_at` est la dernière synchronisation.
- Vitaux de l'Agent (Phase 5) : le planificateur, la livraison à Vision, le
  gestionnaire Tsunade et la boucle de l'API d'administration notent leur
  dernière activité utile (bornes 300 s, et 60 s pour la boucle qui bat
  toutes les 10 s). `host.health` expose `agent_components` et
  `stale_agent_components` ; un composant muet ajoute la raison
  `agent_components_stale`, diagnostiquée par la sonde `agent.vitals` sans IA
  ni réparation.
- L'Agent observe même quand Vision est indisponible à son démarrage : le
  planificateur et la santé de l'hôte ne l'attendent plus ; l'envoi de
  l'infrastructure est retenté sans arrêter les observations, y compris lors
  d'un changement de configuration.
- Surveillance de Vision : sonde de `GET /api/runtime/vitals` toutes les 60 s
  dans un fil séparé. Raisons `host.health` après 3 échantillons :
  `vision_http_unavailable` (critique) et `vision_ingestion_stale` (plus de
  5 min sans ingestion, dégradé). Sonde Tsunade `vision.status`, aucune
  réparation. Requiert Vision avec `/api/runtime/vitals` ; avec un Vision
  plus ancien, la sonde le voit comme indisponible.
- Shizune est notifié quand un incident passe de dégradé à critique, plus
  seulement quand il s'ouvre critique.
- Une réponse JSON non objet aux vitaux Vision n'arrête pas le fil de
  surveillance ; elle est signalée en échec et la mesure suivante continue.

## [1.39.0] — 2026-09-28 — Maintenance préventive et connexion iCloud

Publiée le jour même de 1.38.1, à la demande de l'utilisateur.

- Maintenance préventive (Phase 4) : Tsunade garde une ligne par jour de
  Paris et par mesure à partir de la santé de l'hôte qu'il reçoit déjà
  (écrite toutes les 15 min, pas à chaque échantillon, pour la carte SD),
  retient les démarrages de l'hôte et les redémarrages automatiques de
  l'Agent (hausse de `NRestarts`), et lit son historique d'incidents. Trois
  règles sur 7 jours : croissance du disque (au moins 4 jours, hausse
  médiane ≥ 0,5 point par jour, au moins 3 hausses, et ≥ 70 % ou 90 % sous
  30 jours ; intervention à prévoir sous 7 jours), redémarrages répétés
  (au moins 2), interruptions réseau répétées (au moins 3 incidents
  `network.reachable` pour un même équipement). La médiane plutôt qu'une
  pente : une mise à jour apt est un saut unique, pas une tendance.
- `GET /v1/preventive` (opération `preventive.read`) : « Konoha est
  stable. », « À surveiller » et « Aucune intervention nécessaire. », avec
  chaque règle, son état (normal, à surveiller, historique insuffisant) et
  ses preuves. Le résumé Shizune reçoit l'essentiel (`preventive` : titres et
  conclusion). Rien n'ouvre d'incident ni ne propose de réparation, et rien
  ne dépend de Katsuyu.
- Rattrapage de l'historique : nouveau travail Katsuyu
  `trends.history_backfill`. Katsuyu lit, avec un descripteur lié au travail
  (`GET /v1/jobs/{id}/history-source/ha-01`), les statistiques horaires de
  Home Assistant du capteur `ohana_host_disk_usage` et renvoie un jour par
  ligne ; un jour mesuré par l'Agent et le jour en cours ne sont jamais
  remplacés. Demande automatique toutes les 6 h s'il manque un jour de la
  fenêtre (au plus une par 24 h), ou `POST /v1/preventive/backfill`
  (opération `preventive.backfill`). Le travail attend Katsuyu jusqu'à 12 h.
  Migration SQLite additive : colonne `source` de `tsunade_trend_daily`.
- Connexion iCloud surveillée : toutes les heures (et au démarrage), l'Agent
  liste la racine du remote iCloud de rclone (`rclone lsd icloud:`, délai
  borné, dans un fil séparé qui ne bloque pas le planificateur). Le résultat
  est publié par MQTT sur `ohana/icloud/connectivity` (retenu) et annoncé à
  Home Assistant sur l'appareil « Ohana Platform » : `Connexion iCloud`
  (binary_sensor `connectivity`) et `État iCloud` (enum : `connected`,
  `session_expired`, `unreachable`, `not_configured`, `error`), avec en
  attributs l'heure du contrôle et de la dernière réussite (heure de Paris)
  et le message rclone sans secret. Le 28 septembre, la session iCloud avait
  expiré (HTTP 421 « Invalid global session ») sans que rien ne le signale
  avant qu'une mise à jour tente de copier la clé de récupération.

## [1.38.1] — 2026-09-28 — Pages lisibles pendant un traitement Katsuyu et journal allégé

- Pages lisibles pendant le traitement d'un résultat Katsuyu : la liste et
  le détail des incidents, la synthèse et les demandes Shizune ne règlent
  plus la file des jobs quand un cycle Katsuyu la règle déjà. Le 28
  septembre de 12:09 à 12:12, le traitement d'un contrôle des journaux
  (quatre revues, environ 2,4 s par écriture sur la carte SD d'INFRA-01) a
  tenu ce verrou 38 s, puis chaque résultat IA l'a repris : chaque lecture
  attendait au-delà des 10 s de Vision, qui répondait 502. Les échecs restent
  réglés par le cycle en cours et par la tâche de réveil toutes les 30 s.
- Journal d'INFRA-01 allégé : une tâche planifiée réussie n'écrit plus de
  ligne `INFO` (seulement en `DEBUG`), et le client Z-Wave JS n'écrit plus ses
  deux lignes de connexion à chaque sonde `zwave.status`. L'Agent écrivait
  environ 26 000 lignes par jour, dont 14 500 pour `jobs.wake.dispatch`
  (toutes les 5 secondes) : au-delà de 10 000 lignes en 24 h, le contrôle
  quotidien de Katsuyu ne couvrait plus la fenêtre et déclarait INFRA-01
  tronqué. Les échecs de tâches restent en `ERROR`.
- Télémétrie Home Assistant : quand Home Assistant ne fournit aucune valeur
  (entité introuvable, erreur HTTP, API injoignable, état `unavailable`),
  l'observation est dégradée pendant 10 minutes, puis critique si cela dure.
  Pendant la mise à jour d'HA-01 du 28 septembre, l'API répondait « Entity
  not found » et SUN-01 était signalé critique pendant cinq minutes sans
  panne réelle. Une valeur qui ne rapporte plus reste critique aussitôt.
- Résolution manuelle déclarée après coup : une action faite à la main peut
  encore être déclarée jusqu'à 10 minutes après la résolution de l'incident,
  s'il n'a pas été résolu par une réparation supervisée et qu'aucune action
  n'y est déjà déclarée. Elle est confirmée par l'observation saine qui a
  clos l'incident, et la piste proposée précise qu'elle a été déclarée après
  le retour à l'état sain. Sur Konoha, le 28 septembre, teleinfo2mqtt
  redémarré à la main avait rétabli les trames avant l'envoi du formulaire,
  et la déclaration était refusée.
- Réparation connue enregistrée : sa dernière réussite est la résolution
  constatée par Shikamaru, et non le moment où l'utilisateur l'enregistre.

## [1.38.0] — 2026-09-28 — Expérience des réparations et résolution manuelle

- Résolution manuelle (Phase 3) : sur un incident actif, l'utilisateur
  déclare ce qu'il a fait à la main (`POST
  /v1/incidents/{id}/manual-resolution`, description de 3 à 500 caractères).
  Ohana n'exécute rien. Tsunade demande aussitôt les sondes de vérification.
  L'action est confirmée si Shikamaru observe ensuite un retour sain. Elle
  n'est pas confirmée si la capacité reste dégradée au-delà de 60 s, ou si
  aucune observation n'arrive avant l'échéance. Une action confirmée devient
  une candidate. Tsunade demande alors « Cette action semble avoir participé
  à la résolution. Souhaitez-vous la conserver comme piste de réparation
  connue ? » et précise que la proximité dans le temps ne prouve pas à elle
  seule la cause. Rien n'est appris sans cet accord.
- Piste manuelle connue : l'expérience conservée est une note
  (`{"kind": "manual", "description": …}`), même quand elle ressemble à une
  commande. Elle est citée lors d'un incident semblable comme « à appliquer
  vous-même (Ohana ne l'exécute jamais) ». Elle n'est jamais rattachée à une
  proposition du catalogue, et jamais comptée lors d'une exécution. La même
  action confirmée à nouveau enrichit son historique.
- Proposition fondée sur une réparation connue (Phase 3) : quand le
  catalogue retient une réparation, Tsunade la rattache à la réparation
  connue active qui a le même symptôme (même capacité en échec sur le même
  équipement), la même preuve (diagnostic confirmé par une sonde ou par le
  Supervisor, avec la sonde nommée) et la même action. La proximité dans le
  temps n'est jamais un critère. La proposition (`known_repair`) et la
  demande d'autorisation citent ces critères et l'historique (« Réparation
  connue : 3 réussite(s) et 0 échec(s) sur 3 tentative(s), dernière réussite
  le … »), avec un avertissement si la réparation a plus souvent échoué que
  réussi. Sans diagnostic confirmé, ou si la réparation connue est
  désactivée, rien n'est cité. L'autorisation de la Phase 2 reste
  obligatoire.
- Mémoire opérationnelle (Phase 3) : chaque exécution d'une réparation
  connue compte comme une tentative. Sa réussite ou son échec est enregistré
  après la vérification de Shikamaru ou l'échec d'exécution, avec la date de
  la dernière réussite et du dernier échec. Jusqu'ici, seul l'enregistrement
  par l'utilisateur comptait, toujours comme une réussite, et les échecs
  n'étaient jamais comptés. Une réparation déjà connue et comptée
  automatiquement ne demande plus à être enregistrée à nouveau. Les
  expériences existantes reprennent leur historique : tentatives = réussites,
  dernière réussite = dernière utilisation.
- Une réparation connue peut être désactivée, rendue obsolète ou réactivée
  (`GET /v1/experiences`, `POST /v1/experiences/{id}/state`). Désactivée ou
  obsolète, elle n'est plus proposée ni comptée, et son historique est
  conservé. Le compteur de réparations connues ne compte que les actives.

## [1.37.0] — 2026-09-27 — Incidents de journaux significatifs et DNS

- DNS du réseau : dnsmasq répondait `infra-01.ohana.lan → 127.0.1.1` à tous
  les clients. `expand-hosts` publiait la ligne `127.0.1.1 infra-01` que
  cloud-init écrit dans `/etc/hosts`. teleinfo2mqtt envoyait donc ses trames
  sur sa propre boucle locale : 2 764 `ECONNREFUSED` par jour sur LINKY-01.
  La configuration ajoute `no-hosts` et
  `interface-name=infra-01.ohana.lan,eth0/4` (adresse IPv4 réelle de
  l'interface). Un fichier écrit par un Agent plus ancien est mis à niveau au
  démarrage, validé par dnsmasq et rechargé ; en cas de refus, l'ancien
  fichier est rétabli.
- Écritures disque hors de la boucle de l'Agent : la file d'envoi vers Vision
  est alimentée en mémoire, et son thread écrit dans SQLite par lots, en
  `synchronous=NORMAL` au lieu de `FULL`. La base des jobs passe aussi en
  `WAL` et `NORMAL`, comme Tsunade qui partage le fichier. Sur la carte SD
  d'INFRA-01 (284 ms par écriture en moyenne), chaque cycle Z-Wave (une
  vingtaine d'observations) forçait des dizaines d'écritures. L'Agent se
  figeait jusqu'à 20 s, et Vision paraissait injoignable toutes les
  4 minutes (« Unable to deliver observation … Timed out »).
- Rafraîchissement de l'infrastructure dans Vision : un échec ne coupe plus
  la surveillance. L'Agent arrêtait tout son ordonnanceur jusqu'au succès
  suivant, puis écrivait « Ohana-Agent started. » sans avoir redémarré. Les
  observations continuent (Vision les accepte sans l'infrastructure, et la
  file les garde dans l'ordre), et le rafraîchissement est retenté au bout du
  délai de reprise.
- Incidents de journaux : seules les erreurs et les avertissements répétés au
  moins 100 fois en 24 h ouvrent ou maintiennent un incident `logs.health`.
  Le reste figure dans l'incident comme bruit de fond non compté. Les quatre
  incidents ouverts depuis août ne pouvaient pas se fermer, car une journée
  sans aucune ligne suspecte n'arrive jamais. Une collecte partielle sans
  anomalie significative résout désormais l'incident, avec la mention
  « Collecte partielle ». L'expertise IA ne reçoit plus les anomalies
  acceptées ; ses règles d'escalade sont inchangées.
- Anomalies acceptées comme connues : `GET`/`POST /v1/incidents/logs/accepted`
  et `POST /v1/incidents/logs/accepted/revoke`. Une signature acceptée ne
  compte plus, et l'incident qu'elle seule maintenait est résolu aussitôt.
- Capteurs hôte Home Assistant : une mesure absente est publiée `None`, la
  seule valeur que Home Assistant traduit en « inconnu ». `'unknown'`
  provoquait une `ValueError` sur `sensor.ohana_host_utilisation_cpu` à chaque
  démarrage de l'Agent.

- Assistant de réparation non installé : l'Agent n'attend plus 15 secondes
  son résultat (`LoadState=not-found`). Sur un runner Linux de la CI,
  `systemctl` existe sans assistant Ohana, et deux tests HTTP expiraient
  depuis 1.36.0.

## [1.36.1] — 2026-09-26 — Échéances des jobs et assistants de réparation

- Santé d'INFRA-01 : les assistants de réparation
  (`ohana-chrony-restart.service`, `ohana-dhcp-reload.service`) ne comptent
  plus parmi les unités en échec. Leur échec est déjà porté par la réparation,
  et l'unité `oneshot` reste `failed` jusqu'à sa prochaine exécution : le
  26 septembre, après l'essai chrony masqué, l'incident `systemd_units_failed`
  restait ouvert alors que chrony était relancé.
- Jobs jamais démarrés déclarés `TIMEOUT` à l'heure : l'expiration n'était
  calculée que lorsqu'un worker interrogeait la file ou qu'une page lisait
  les incidents. Worker endormi et Vision fermé, un `logs.health_check` créé
  à 08:47 avec un délai de 15 minutes n'était déclaré `TIMEOUT` qu'à 13:02
  (8 cas depuis le 20 septembre). La tâche interne de réveil, toutes les
  5 secondes, règle désormais les échéances au plus toutes les 30 secondes,
  sans attendre si un cycle worker est en cours.
- Complexité réduite sans changement de comportement : aller-retour MQTT
  (31 → 16) et instantané de diagnostic en lecture seule (28 → 21).

## [1.36.0] — 2026-09-26 — Causes d'échec et cascade DNS

- Cascade d'une panne DNS : un incident dont le message révèle un échec de
  résolution de nom (« Name or service not known », « No address associated
  with hostname »…) est rattaché, sans déclaration `depends_on`, à l'incident
  actif d'un service DNS ou DHCP (dnsmasq), avec la décision `watch` et sans
  expertise Katsuyu. Tsunade attend jusqu'à 10 secondes que cet incident amont
  s'ouvre : dès le premier échec de résolution, l'Agent demande une
  observation immédiate des tâches DNS et DHCP, au lieu d'attendre le cycle
  DHCP de 30 minutes. Sans amont, aucune réparation du service touché n'est
  proposée : redémarrer Z-Wave JS ou Mosquitto ne rétablit pas un résolveur.
  Le 26 septembre, l'arrêt de dnsmasq avait ouvert des incidents DNS, Z-Wave
  JS, MQTT et télémétrie sans lien, et dnsmasq n'était identifié qu'au cycle
  DHCP suivant.

- Cause d'un échec d'assistant : après avoir déposé la demande de
  redémarrage de chrony ou de dnsmasq, l'Agent attend au plus 15 secondes la
  fin de l'assistant (`ohana-chrony-restart.service`,
  `ohana-dhcp-reload.service`) et lit son résultat avec `systemctl show`, sans
  privilège. Un échec fait échouer la réparation avec sa cause, par exemple
  « chrony.service est masqué » ; seul Shikamaru le constatait jusqu'ici. Un
  assistant encore en cours laisse la vérification à Shikamaru.

- Redémarrage d'un add-on par le Supervisor : l'Agent demande à Home
  Assistant d'attendre la réponse du Supervisor (`timeout: null`) au lieu de
  ses 10 secondes par défaut. Z-Wave JS UI met environ une minute à
  redémarrer : sur Konoha, le 26 septembre, la réparation était déclarée
  « refusée » 10 secondes après l'autorisation alors que l'add-on revenait
  normalement. L'Agent attend au plus 45 secondes (Vision attend 60 secondes
  la réponse d'une autorisation) ; au-delà, la demande étant envoyée, la
  réparation passe en vérification et Shikamaru tranche. Un vrai refus reste
  un échec et cite désormais le message ou, à défaut, le code du Supervisor.

## [1.35.1] — 2026-09-26 — Lecture concurrente des incidents

- Correction « Tsunade est indisponible : Unexpected administration failure »
  dans Vision : la liste et le détail des incidents construisaient chaque
  incident après avoir relâché le verrou de la base Tsunade. Une lecture de
  Vision concurrente d'une autre lecture ou du traitement d'une observation
  partageait alors la connexion SQLite (`sqlite3.InterfaceError: bad parameter
  or other API misuse`, `json.loads(None)`), d'où des erreurs 500 relayées en
  502 par Vision. Toute la construction se fait désormais sous le verrou.

## [1.35.0] — 2026-09-26 — Vérification immédiate des réparations

- Vérification immédiate des réparations : après l'exécution d'une réparation
  supervisée, l'Agent demande deux observations supplémentaires du service
  réparé, 20 secondes puis 75 secondes plus tard, par ses tâches planifiées
  habituelles (même plugin, même chemin Shikamaru → Tsunade). Une réparation
  n'attend plus le cycle suivant : en production, le NTP est observé toutes
  les heures et le DHCP toutes les 30 minutes, si bien qu'un redémarrage de
  chrony réussi finissait `unverified` (validation réelle du 26 septembre).
  L'intervalle de la tâche repart ensuite de cette dernière exécution.
- Délai de stabilisation : une observation dégradée dans les 60 secondes qui
  suivent l'exécution ne fait plus échouer la réparation, le service pouvant
  encore démarrer ; une observation saine la confirme dès qu'elle arrive.

## [1.34.0] — 2026-09-25 — Catalogue de réparations enrichi

- Catalogue de réparations enrichi, même mécanisme que Mosquitto (proposition
  par Tsunade, autorisation humaine, vérification par Shikamaru, jamais de
  nouvelle proposition automatique après refus ou échec) :
  - `teleinfo2mqtt.restart` : service `teleinformation`, add-on arrêté ou en
    erreur selon le Supervisor du nœud (diagnostic `confirmed_by_supervisor`).
    La décision Téléinformation passe de `investigate` à `action_required`.
    Un add-on démarré avec des trames absentes ne déclenche rien ;
  - `zwave_js.restart` : service `zwave` implémenté par Z-Wave JS, sonde
    `zwave.status` en échec (nouvelle opération d'investigation et procédure
    connue, avant la procédure MQTT). Tsunade inspecte alors les add-ons du
    Supervisor du nœud ; risque moyen (réinitialisation du contrôleur) ;
  - la cible d'un add-on est celle que le Supervisor a listée lors de la
    dernière inspection (`6fc079ce_teleinfo2mqtt_ohana`,
    `a0d7b954_zwavejs2mqtt` sur Konoha) : sans inspection disponible, aucune
    proposition. Une expérience peut être mémorisée après un diagnostic
    confirmé par le Supervisor.
- Réparation `chrony.restart` : la procédure NTP ajoute la sonde locale
  `chrony.status` (`systemctl is-active chrony.service`, sans privilège). Seul
  un chrony inactif, déclaré sur l'hôte de l'Agent, est redémarré ; des
  sources amont en échec ne déclenchent rien. L'Agent écrit
  `/run/ohana-agent/chrony-restart.request`, surveillé par l'assistant
  `ohana-chrony-restart.path` qu'installe Ohana-Installer ; sans cet assistant,
  l'exécution échoue explicitement (section `administration.ntp`).
- Délais de vérification adaptatifs : à l'exécution d'une réparation,
  l'échéance de confirmation par Shikamaru vaut trois intervalles entre les deux
  dernières observations de l'incident, entre 5 et 30 minutes (15 minutes si
  la cadence est inconnue). Elle est enregistrée (`verification_deadline`,
  colonne ajoutée sans perte aux bases existantes) et exposée par l'API. Une
  réparation MQTT observée toutes les 2 minutes est ainsi jugée en 6 minutes
  au lieu de 15.
- Journal d'accès HTTP : les requêtes réussies ne sont plus journalisées qu'en
  `DEBUG` ; les refus (4xx) restent en `INFO` et les erreurs (5xx) passent en
  `WARNING`, sans chaîne de requête. Depuis aiohttp (1.30.0), chaque trame
  Téléinformation, chaque appel du worker Katsuyu et chaque lecture de Vision
  écrivait une ligne : environ 3 800 lignes par heure dans le journal
  d'INFRA-01, ce qui tronquait le contrôle quotidien des journaux par Katsuyu.
- La santé de l'hôte de l'Agent (`host.health` : unités `ohana-*` inactives ou en
  échec, disque, mémoire, CPU, redémarrages de l'Agent) est aussi transmise à
  Tsunade par un événement dédié, `HostHealthObserved`. Un
  `ohana-vision.service` arrêté ouvre un incident, confirmé par la sonde
  `service.status` sans IA et résolu au retour du service. Les exports vers
  Vision et Home Assistant sont inchangés ; le résumé Home Assistant ne compte
  pas l'hôte comme un service.
## [1.33.0] — 2026-09-25 — Refus et report des réparations depuis Vision

- Réparations supervisées : l'API d'administration permet de refuser
  (`POST /v1/incidents/{id}/repairs/refuse`) ou de reporter
  (`POST /v1/incidents/{id}/repairs/defer`) une proposition, comme Shizune.
  Un refus est définitif et n'exécute rien ; un report garde la proposition en
  attente une heure au plus, l'autorisation restant possible. Chaque
  réparation indique `deferred_until` tant que le report court.

## [1.32.0] — 2026-09-25 — Durcissement de la Phase 1 : heures de Paris, expertises de journaux et procédure NTP

- Audit étendu des secrets sur INFRA-01 (25 septembre, lecture seule, valeurs
  jamais affichées) : aucun jeton, mot de passe ou identifiant d'URL dans les
  incidents et jobs, sauf deux résultats `logs.health_check` du 27 août qui
  conservent des sessions de caméra `/stok=` antérieures au masquage Katsuyu.
  Les événements d'incident étaient déjà masqués à la lecture ; les résultats
  de jobs le sont désormais aussi (document de job, dernier résultat, sources
  de journaux), sans réécrire l'historique.

- Procédure déterministe NTP : nouvelle sonde `ntp.status` (requête NTP
  configurée) et procédure connue pour les incidents `ntp.query` et le service
  `chrony`. Un chrony arrêté est confirmé par la sonde sans expertise Katsuyu ;
  aucune réparation automatique n'est cataloguée. La procédure ne se déclenche
  pas sur « mountpoint », qui contient « ntp ».

- Le diagnostic d'un service ne reprend plus toutes les anomalies des journaux
  de son nœud : seules celles qui citent le service (identifiant, type,
  implémentation, entités Home Assistant déclarées) restent des faits et des
  preuves transmises à Katsuyu, et un fait indique combien ont été écartées.
  Pendant la panne #3, le diagnostic MQTT listait des anomalies kasa et du
  template de l'onduleur de HA-01.

- Coût des expertises sur les incidents `logs.health` longs : une anomalie de
  journaux déjà examinée par Katsuyu est reconnue par sa signature, sa gravité
  et sa catégorie, et non plus par son nombre d'occurrences et sa dernière
  date, qui changent à chaque contrôle. Elle ne relance une expertise que si sa
  fréquence double (au moins +5) ; une signature ou une gravité nouvelle et
  une corrélation nouvelle restent éligibles. Mesuré le 25 septembre :
  62 `ai.inference` en 7 jours, dont 2 par jour pour chacun des incidents HA-01
  et LINKY-01 ouverts depuis le 24 août. Les incidents existants passent par
  une dernière expertise, qui enregistre ces nouveaux repères.

- La résolution d'un incident qui n'avait eu qu'une observation en échec
  n'est plus traitée comme une première occurrence. Pendant la réparation
  Mosquitto réelle, elle avait relancé un `logs.health_check` pour HA-01 ; sur
  un équipement sans source de journaux, elle démarrait une expertise sur un
  incident déjà résolu.

- Tsunade n'utilise plus que l'heure de Paris. Les incidents, leurs
  événements, les réparations, les demandes utilisateur, les investigations et
  les notifications de réparation sont écrits en Europe/Paris, et l'API les
  renvoie en Europe/Paris, y compris les enregistrements plus anciens écrits en
  UTC. Pendant la réparation Mosquitto réelle, un même incident affichait
  12:51 (ouverture) puis 14:52 (diagnostic). Les tris SQLite comparent
  désormais les instants (`julianday`) et non le texte : l'activité compagnon
  plaçait un événement de 12:54 UTC avant un événement de 14:52 heure de
  Paris, pourtant antérieur. Les jobs distribués Katsuyu gardent leur format.
- « Contrôle des journaux par Katsuyu : KO » devient « Contrôle des journaux
  par Katsuyu terminé : 3 anomalie(s) regroupée(s) » (ou « aucune anomalie »,
  « collecte incomplète »). Le `KO` de Katsuyu signale des anomalies trouvées,
  pas un contrôle en échec ; le job était `SUCCEEDED`.

## [1.31.0] — 2026-09-25 — Corrélation entre incidents et catalogue de réparations supervisées

- Le résumé d'une investigation Tsunade distingue l'exécution de l'opération
  du résultat de la sonde : `mqtt.status : exécutée, résultat en échec` au lieu
  de `mqtt.status: OK` lorsque l'aller-retour MQTT est refusé (constat de la
  panne contrôlée #3). Les faits du diagnostic, les événements d'incident et
  les investigations lancées par l'API utilisent le même libellé. Le champ
  `status` (`OK`/`KO`/`TIMEOUT`) du résultat structuré est inchangé.

- Corrélation entre incidents : un service peut déclarer ses dépendances dans
  `metadata.depends_on`. Avant toute escalade Katsuyu, Tsunade rattache un
  nouvel incident à l'incident actif d'un service amont déclaré : décision
  déterministe `watch`, `epistemic_status=correlated_with_upstream`,
  `diagnostic_level=PROBABLE`, `upstream_incident_id` dans la dernière
  décision, et événement « Symptôme aval rattaché » sur l'incident amont. La
  perte de télémétrie `sun-01` pendant la panne de Mosquitto (panne contrôlée
  #3) n'aurait ainsi pas déclenché d'`ai.inference`. Une demande explicite de
  l'opérateur n'est pas absorbée par la corrélation. Si le symptôme survit à la
  résolution de l'incident amont, l'observation suivante relance l'expertise.

- Phase 2, réparations supervisées sans état ambigu :
  - une proposition devient `expired` dès que son incident est résolu ou que
    sa demande d'autorisation expire ; elle ne peut plus être autorisée ni
    refusée, et aucune action n'est exécutée ;
  - une réparation exécutée que Shikamaru ne confirme pas dans les 15 minutes
    devient `unverified` au lieu de rester `verifying` indéfiniment ; elle
    n'est pas répétée automatiquement, et une observation saine tardive résout
    l'incident sans la réécrire en succès ;
  - chaque fermeture est tracée par un événement d'incident explicite.

- Phase 2, catalogue déclaratif des réparations (`tsunade/repair_catalog.py`).
  Chaque réparation déclare symptôme, préconditions, action, cible, risque,
  conséquences et résultat attendu. Une réparation n'est proposée que pour un
  service déclaré du bon type et de la bonne implémentation, après un
  diagnostic `confirmed_by_probe` dont la sonde confirme précisément le
  symptôme corrigé. L'ancienne règle (« dns » dans le message → redémarrer
  dnsmasq) aurait visé dnsmasq pour une panne AdGuard Home ; elle disparaît.
  - `dnsmasq.restart` : service `dhcp` implémenté par dnsmasq, nouvelle sonde
    `dhcp.status` confirmant `service_active=false` (un pool DHCP plein ne
    déclenche pas de redémarrage). Nouvelle procédure connue DHCP.
  - `mosquitto.restart` (deuxième réparation) : service `mqtt` implémenté par
    Mosquitto, aller-retour `mqtt.status` en échec ; redémarrage de l'add-on
    `core_mosquitto` par le Supervisor (`POST /addons/core_mosquitto/restart`
    via `supervisor/api`), avec l'accès Home Assistant `ha-01` déjà utilisé
    pour l'inspection. Un refus du Supervisor laisse la réparation `failed`.
  - Tsunade propose lui-même la réparation après un diagnostic déterministe
    confirmé ; seule une autorisation humaine l'exécute. Après un refus, une
    expiration ou un échec, il ne la repropose pas : une nouvelle demande
    vient de l'utilisateur. Le client ne choisit plus l'opération : la requête
    de proposition peut être vide.
  - La connexion Supervisor authentifiée est partagée entre l'inspection en
    lecture seule et le redémarrage (`supervisor_api`).

## [1.30.0] — 2026-09-25 — Registre de plugins, serveur aiohttp et découpage des gros modules

- Les titres de commit sont vérifiés en CI (Conventional Commits).

- Registre de plugins : chaque plugin de production est déclaré une seule fois
  (`runtime/plugin_catalog.py`) sous forme de `PluginSpec` (chargement YAML,
  construction de la configuration, tâches planifiées, auto-test, binding
  d'administration). `ProductionPlugins` (`runtime/plugin_specs.py`) charge,
  enregistre, planifie et reconfigure l'ensemble. Une modification
  d'infrastructure prépare toujours toutes les configurations avant d'en
  appliquer une seule. `build_production_agent` passe d'environ 1 590 à
  environ 200 lignes. Le câblage Tsunade (API d'administration, Katsuyu,
  compagnons) vit dans `runtime/administration_bootstrap.py`.

- `http.server` est remplacé par `aiohttp.web`, déjà présent dans les
  dépendances, pour l'API d'administration, les écouteurs TLS Katsuyu et
  compagnon, et la réception Téléinformation directe. Chaque écouteur tourne
  dans son propre thread avec une boucle asyncio. Les opérations synchrones du
  service passent par un pool de threads dédié. Les routes sont déclarées dans
  une table par écouteur, ce qui supprime `_handler_class` (complexité 147) et
  `do_POST` (79). Changements visibles :
  - la source de sauvegarde INFRA-01 est envoyée en HTTP/1.1 « chunked » ;
    une erreur en cours de flux coupe la connexion au lieu de produire une
    archive tronquée d'apparence valide ;
  - l'écouteur compagnon (réseau, TLS) n'accepte plus les écritures `PUT`
    d'administration, même avec le jeton d'administration ;
  - une erreur inattendue renvoie un JSON 500 au lieu de fermer la connexion
    sans réponse, et une méthode non prise en charge renvoie 501.

- Découpage des modules de plus de 1 500 lignes, sans changement de
  comportement ni d'import public pour `TsunadeIncidentRepository`,
  `TsunadeExpertiseService` et `DistributedJobRepository` :
  - `tsunade/incidents.py` (1 873 → 636 lignes) : modèles
    (`incident_models.py`), demandes compagnon, réparations et expériences,
    incidents de journaux, schéma SQLite ;
  - `tsunade/expertise.py` (1 863 → 787 lignes) : catalogue des procédures
    connues (`expertise_catalog.py`), escalade IA Katsuyu, revue des journaux ;
  - `jobs/repository.py` (1 724 → 845 lignes) : types de travaux
    (`job_types.py`), registre des workers, appairage, schéma SQLite.

## [1.29.19] — 2026-09-22 — Déclenchement Tsunade pour les incidents sans source de journaux

- Le câblage de production entre les observations Shikamaru et l'expertise
  Tsunade ne dépend plus de la présence du nœud dans les sources de journaux
  Katsuyu.

- Lors de la première occurrence d'un incident actif, si le nœud concerné ne
  possède pas de source de journaux configurée, Tsunade démarre désormais
  directement son expertise déterministe au lieu d'arrêter silencieusement le
  traitement.

- Pour les nœuds disposant d'une source de journaux configurée, le comportement
  précédent reste conservé : un `logs.health_check` est demandé en priorité et
  aucune expertise directe concurrente n'est lancée.

- Les observations répétées du même incident ne redémarrent pas l'expertise et
  ne créent pas de nouveau travail. Le déclenchement automatique reste limité à
  la première occurrence.

- Ce défaut a été identifié pendant la panne contrôlée réseau de `SHE-04` :
  Shikamaru ouvrait correctement l'incident `network.reachable`, les occurrences
  suivantes alimentaient le même dossier et le retour sain le résolvait, mais
  Tsunade ne lançait aucune investigation parce que `SHE-04` n'était pas une
  source de journaux Katsuyu.

- Deux tests de régression couvrent désormais explicitement le câblage de
  production :
  - incident sans source de journaux → expertise Tsunade démarrée une seule fois ;
  - incident avec source de journaux → `logs.health_check` créé sans expertise
    directe concurrente.

- Un scénario Ohana Sandbox dédié, `tsunade-observation-wiring`, exerce le même
  embranchement depuis le câblage de production et valide sept propriétés :
  démarrage direct sans logs, absence de boucle sur occurrence répétée, priorité
  aux journaux lorsque disponibles et absence de double traitement.

- Qualification avant publication :
  - **1569 tests réussis, 1 ignoré** ;
  - Ruff propre ;
  - `tsunade-observation-wiring` PASS ;
  - suite Ohana Sandbox **12/12 PASS** ;
  - full-stack avec worker HTTPS, llama.cpp, vrai modèle Ministral et rendu
    Vision : PASS.

- La campagne de Phase 1 a également validé localement un incident ambigu
  `logs.health` :
  - Agent déclenche automatiquement un unique `ai.inference` lorsque les preuves
    déterministes ne suffisent pas ;
  - le résultat Katsuyu reste une hypothèse `PROBABLE` ;
  - aucune hypothèse IA ne devient `action_required` ;
  - une même preuve ne relance pas l'IA.

- Le laboratoire full-stack a ensuite reproduit ce cycle avec le vrai worker
  Katsuyu, le runtime llama.cpp et le modèle
  `Ministral-3-14B-Reasoning-2512-Q4_K_M.gguf`. L'escalade vers Katsuyu est
  automatique, sans demande explicite de diagnostic par l'opérateur. Le modèle
  a produit un résultat `KO` structuré avec hypothèse et contexte manquant,
  accepté par Tsunade comme `PROBABLE` puis rendu dans Vision.

- Après déploiement sur INFRA-01, la recette
  `post-deploy agent 1.29.19` est PASS : bonne version, service actif,
  `NRestarts=0`, port d'administration accessible, aucun job actif, aucun
  résultat terminal non traité et aucune erreur Agent récente.

- Le rejeu réel de la panne réseau `SHE-04` valide le correctif en production.
  Après trois échecs ICMP consécutifs, un unique incident
  `network.reachable` est ouvert et Tsunade démarre automatiquement son
  expertise malgré l'absence de source de journaux pour l'équipement.

- L'investigation déterministe confirme que le réseau de référence reste
  accessible en testant la FreeBox `192.168.1.1`. Tsunade sollicite ensuite
  automatiquement Katsuyu, dont la contribution reste une hypothèse
  `PROBABLE` avec décision `investigate`.

- Les dix observations de panne suivantes alimentent le même incident sans
  redémarrer Tsunade ni créer de second job IA.

- Après remise sous tension de `SHE-04`, le même incident est automatiquement
  résolu sur le contrôle ICMP sain suivant.

La correction introduite par 1.29.19 est donc validée localement puis sur
Konoha réel.

## [1.29.18] — 2026-09-22 — État Supervisor Téléinformation `error`

- Tsunade reconnaît désormais les états Supervisor `stopped` et `error` de
  l'add-on `teleinfo2mqtt` comme des preuves déterministes que le service n'est
  pas opérationnel lors d'un incident `teleinformation.freshness` en mode
  `direct_http`.

- L'état Supervisor original reste conservé dans les preuves. Un état `error`
  n'est pas réécrit artificiellement en `stopped` et Tsunade ne déduit pas la
  cause de cet état au-delà de ce que le Supervisor permet d'établir.

- Lorsque `teleinfo2mqtt` est `stopped` ou `error`, Tsunade établit un diagnostic
  `CONFIRMED`, avec `epistemic_status=confirmed_by_supervisor` et une confiance
  de `1.0`, sans solliciter Katsuyu AI pour expliquer une panne déjà confirmée.

- Le cas réel découvert pendant la campagne de stabilisation de Tsunade est
  désormais couvert par le test Supervisor : un arrêt de `teleinfo2mqtt` peut
  être remonté par Home Assistant Supervisor avec l'état `error` plutôt que
  `stopped`.

- Le test de régression vérifie que la preuve conserve bien `state=error`,
  que le diagnostic reste déterministe et qu'aucun job IA n'est créé.

- Validation ciblée : les 8 scénarios de
  `test_teleinformation_supervisor_evidence.py` réussissent.

## [1.29.17] — 2026-09-22 — Persistance des preuves Supervisor Téléinformation

- L'inspection Supervisor réalisée pendant un incident
  `teleinformation.freshness` en mode `direct_http` est désormais enregistrée
  immédiatement dans l'historique de l'incident sous la source
  `supervisor.teleinformation`.

- La preuve conserve notamment le nœud concerné, les dates d'observation et
  d'enregistrement, la base d'observation ayant déclenché le diagnostic ainsi
  que l'inspection de configuration Supervisor disponible.

- Une erreur d'accès au snapshot Supervisor est représentée explicitement comme
  une preuve indisponible avec son type d'erreur, sans exposer de message brut
  susceptible de contenir un secret.

- Lorsque la preuve Supervisor ne permet pas une conclusion déterministe,
  cette même preuve persistée est transmise à Katsuyu afin que l'analyse IA
  dispose du contexte effectivement observé par Tsunade.

- La preuve est bornée et assainie avant persistance et avant transmission à
  Katsuyu. Les tests vérifient qu'un secret Supervisor ne se retrouve ni dans
  les incidents persistés, ni dans les jobs IA, ni dans les journaux.

- Une campagne dédiée couvre les états `stopped`, `started`, l'indisponibilité
  des statistiques, le refus d'authentification, le timeout, l'échec de snapshot
  et la saturation d'une inspection.

## [1.29.16] — 2026-09-22 — Diagnostic Téléinformation déterministe

- Tsunade exploite désormais l'inspection Supervisor disponible pour les
  incidents `teleinformation.freshness` en mode `direct_http` avant toute
  escalade vers Katsuyu AI.

- Lorsque Supervisor indique que l'add-on `teleinfo2mqtt` est `stopped`,
  Tsunade établit directement un diagnostic `CONFIRMED`, avec preuve
  déterministe et `confirmation_gap` vide. Aucune expertise IA n'est demandée
  pour expliquer une panne déjà établie par cette preuve.

- L'absence d'information Supervisor, une inspection inaccessible ou un état
  ne confirmant pas l'arrêt ne sont pas transformés artificiellement en preuve :
  le cycle d'investigation habituel reste alors applicable.

- Les décisions Téléinformation conservent désormais une empreinte stable de
  leur base diagnostique. Le simple vieillissement d'une trame ou la répétition
  d'une observation matériellement identique ne rend plus immédiatement
  l'analyse obsolète.

- Une modification significative du contexte diagnostique, par exemple du mode,
  de la source, du compteur, de la sévérité ou du seuil de fraîcheur, modifie
  cette empreinte et provoque correctement une nouvelle analyse.

- La projection persistée des incidents conserve cette empreinte afin que
  Vision puisse distinguer une nouvelle occurrence du même défaut d'une
  information réellement nouvelle.

- Deux tests de régression reproduisent les défauts observés sur Konoha :
  priorité de la preuve Supervisor sur l'IA et maintien d'un diagnostic courant
  lors d'observations Téléinformation équivalentes.

- Validation locale : 1 559 tests Agent réussis.
  Les 9 scénarios Ohana Sandbox restent PASS.

## [1.29.15] — 2026-09-21 — Sûreté des preuves Tsunade

- Tsunade applique désormais une sanitation centralisée aux preuves techniques
  susceptibles de contenir des secrets avant leur persistance, leur utilisation
  diagnostique ou leur exposition aux interfaces.

- Les identifiants intégrés aux URL, tokens génériques et variantes `*_token`,
  clés API, mots de passe, secrets et en-têtes d'autorisation sont masqués tout
  en conservant autant que possible le contexte utile au diagnostic.

- Les chemins de session caméra `/stok=.../` conservent leur structure après
  masquage. Par exemple `/stok=<secret>/ds` devient
  `/stok=[redacted]/ds`, sans supprimer inutilement le suffixe diagnostique.

- Les résultats des investigations, erreurs distribuées utilisées comme preuves,
  messages et contextes d'incident, événements, résultats finaux et erreurs de
  réparation sont protégés avant persistance.

- Les dossiers transmis à Katsuyu sont nettoyés avant l'inférence. Les résultats
  IA retournés par Katsuyu, notamment interprétations, résumés, findings et
  hypothèses, sont également assainis avant validation et persistance.

- Les plans, jobs, détails et résultats des investigations complémentaires
  (`follow-up`) sont protégés à l'écriture et à la lecture.

- Les expériences mémorisées par Tsunade relisent leur contexte, observations,
  anomalies, diagnostic, action et résultat à travers la même frontière de
  sanitation.

- Les anciennes données SQLite déjà persistées sont également assainies lors de
  leur lecture. Cette protection évite d'exposer une preuve historique sensible
  sans imposer de migration destructive des dossiers existants.

- La projection commune destinée à Vision et Shizune n'expose plus directement
  une hypothèse contenant un secret connu.

- La campagne de validation atteint 1557 tests réussis et 1 test ignoré.
  Les 9 scénarios Ohana Sandbox restent PASS et le full-stack avec worker HTTPS,
  inférence Ministral réelle et rendu Vision reste PASS.

## [1.29.14] — 2026-09-21 — Stabilisation des suivis et niveaux de diagnostic

- Les résultats terminaux `FAILED`, `TIMEOUT` et `CANCELLED` sont désormais
  réconciliés lors de la consultation des incidents, même lorsqu'aucun worker
  Katsuyu ne repasse ensuite. Un suivi expiré ne peut plus rester silencieusement
  affiché comme « en cours ».

- La réconciliation vide tous les lots de résultats terminaux disponibles, y
  compris au-delà de la limite interne de 16 résultats. Le traitement est
  idempotent et ne relance aucun travail déjà terminal.

- Une investigation interrompue est explicitement projetée comme
  `Investigation interrompue`. La date de l'échec est conservée afin de
  distinguer un échec encore pertinent d'un échec historique remplacé par une
  observation, une décision ou un travail plus récent.

- Tsunade persiste et expose désormais explicitement les niveaux de diagnostic
  `CONFIRMED`, `PROBABLE` et `INSUFFICIENT_CONTEXT`.

- `CONFIRMED` correspond à une panne réellement confirmée par une preuve
  déterministe et ne possède aucun `confirmation_gap`.

- `PROBABLE` reste une hypothèse non autoritative. Les éléments encore
  nécessaires à sa confirmation sont conservés dans `confirmation_gap` et ce
  niveau ne peut pas, à lui seul, produire une décision `action_required`.

- `INSUFFICIENT_CONTEXT` devient un niveau explicite lorsque les preuves ne
  permettent pas d'établir une cause ou lorsque l'expertise Katsuyu facultative
  n'aboutit pas. La décision reste alors bornée, sans transformer l'absence de
  preuve en panne confirmée.

- Les niveaux de diagnostic et leurs limites sont propagés jusqu'à la projection
  d'incident commune aux interfaces.

## [1.29.2–1.29.13] — 2026-09-15 au 2026-09-21 — Stabilisation progressive de Tsunade

- Une sonde Tsunade en erreur ou hors délai ne confirme plus une panne de la
  cible. Une sauvegarde désactivée ne constitue pas à elle seule un échec.
  Sans worker IA compatible, Tsunade conserve une décision de surveillance avec
  contexte insuffisant, conclusion, justification et prochaine action explicites.
  Les exceptions des sondes n'exportent plus leur message brut dans les preuves
  et journaux ; seul leur type est conservé.

- Tsunade mémorise les groupes de preuves ayant déjà conduit à une expertise,
  indépendamment de la baseline complète. Des anomalies identiques toujours
  marquées nouvelles dans des collectes tronquées ne relancent plus l'IA.
  La mémoire survit aux redémarrages et à la limite d'affichage des événements ;
  l'historique récent antérieur au correctif est reconnu sans réécriture.
  Une nouvelle preuve ou un diagnostic explicitement demandé reste admissible.

- Les références de compteurs sont sélectionnées parmi les collectes complètes
  de même durée réelle que le contrôle demandé. Une fenêtre courte ne devient
  plus la référence d'une fenêtre longue, y compris au changement d'heure.

- La collecte journald détecte le dépassement de 10 000 lignes avec une ligne
  témoin. Une collecte tronquée ne peut plus clôturer un incident ni justifier
  une conclusion de stabilité ; l'historique reste séparé des éléments courants.

- Les preuves IA volumineuses restent du JSON valide, avec réduction explicite,
  compteurs d'origine, fenêtre et nombre de groupes non datés. Les anomalies
  critiques/nouvelles sont prioritaires dans l'extrait. Les résultats historiques
  ne sont pas réécrits.

- Les sondes distinguent HEAD refusé (405), accès refusé, redirection et erreur
  serveur. Une saturation des sondes retourne immédiatement les opérations non
  démarrées comme `busy`, sans attendre leur délai d'exécution.

- Les références de journaux proviennent de la dernière collecte réussie et
  explicitement non tronquée de chaque source. Un résultat tronqué ne remplace
  plus les compteurs ni n'efface les groupes connus, y compris après reprise.

- Les investigations peuvent sonder en HTTP l'URL Home Assistant déjà configurée
  pour la cible Supervisor active, même sans service HTTP dans l'architecture.
  Le HEAD `/` reste sans authentification ni redirection, dans le budget existant ;
  les preuves indiquent la provenance `backup.targets.url` sans chemin ni secret.

- Les snapshots d'investigation sélectionnent les cibles HTTP/HTTPS avant
  d'appliquer le plafond de sondes, après les services du nœud concerné.
  Home Assistant n'est plus écarté du seul fait de sa position dans l'exemple
  d'architecture. Les cibles omises par le plafond sont explicites dans les
  preuves, sans augmenter le nombre de sondes ni les délais.

- L'inspection Supervisor de ZWAVE-01 recherche Z-Wave JS et Z-Wave JS UI,
  au lieu de sélectionner Mosquitto/MQTT. Une liste inaccessible ou une absence
  de correspondance est explicitement distinguée de l'état du service.
  Les contrôles restent des GET bornés et les clés de sécurité Z-Wave ne sont
  pas incluses dans les preuves.

- Chaque source de journaux reprend sa dernière référence réussie, même après
  un contrôle limité à INFRA-01. Les autres sources ne redeviennent plus
  artificiellement nouvelles. Les résultats persistés restent exploitables
  après reprise ; une collecte saine vide remplace sa propre référence.

- Une corrélation reste admissible au prochain contrôle lorsque le chemin IA
  n'a pu créer aucun job. Le rejeu vérifie la reprise après réouverture de la
  base, la réception répétée et la prise en compte d'une nouvelle corrélation.

- Les conclusions Tsunade distinguent les verdicts IA OK/KO des constats
  déterministes. La synthèse des anciens diagnostics applique la même règle,
  en conservant l'interprétation IA comme hypothèse sans réécrire l'historique.

- Les incidents de journaux INFRA-01 sont attribués à `system-journal`.
  Un incident actif hérité de `home-assistant` conserve son identité et son
  historique lors du prochain contrôle, sans création d'un doublon.

- Les corrélations temporelles examinées sont mémorisées. Leur répétition ne
  suffit plus à relancer l'IA ; elles restent disponibles dans les preuves.

- Le contrôle des journaux masque les paramètres de session caméra dans sa
  baseline historique avant persistance et envoi à Katsuyu. Le filtrage est
  partagé avec la construction des preuves IA ; les compteurs sont conservés.

- Les paramètres de session caméra sont masqués dans les preuves JSON construites
  pour Katsuyu, y compris depuis les anomalies enregistrées par un ancien worker.

- Les instructions de réévaluation distinguent les anomalies non datées de
  l'heure de collecte ; leur appartenance à la fenêtre n'est pas présumée.

- Pour un diagnostic IA au contexte insuffisant, Tsunade construit son motif
  depuis les compteurs et le statut de troncature explicites de la collecte.
  Le résumé IA reste une hypothèse conservée séparément ; une fenêtre limitée
  n'est plus présentée par le motif Tsunade comme une preuve de troncature.

## [1.29.1] — 2026-09-15 — Preuves des réévaluations Tsunade

- Les réévaluations Tsunade conservent les anomalies initiales séparément de la
  collecte ciblée récente. Elles distinguent lignes correspondantes et anomalies,
  avec les fenêtres et limites de chaque preuve pour éviter de déduire une panne
  persistante du seul historique ou une résolution d'une recherche sans anomalie.

## [1.29.0] — 2026-09-15 — Configuration et contrôles Supervisor

- Les investigations examinent la configuration MQTT d’Agent et les options,
  l’état et les ressources de Mosquitto ou teleinfo2mqtt via Supervisor.
- LINKY-01 fournit son exposition UART et son inventaire série sans ouvrir le
  port. Les secrets sont exclus des preuves transmises à Katsuyu.
- Les dossiers ayant reçu uniquement les anciens tests réseau peuvent obtenir
  une investigation complémentaire avec ces nouvelles preuves.

## [1.28.0] — 2026-09-14 — Investigations en lecture seule automatiques

- Les collectes ciblées ne nécessitent plus d’accord Shizune ; leur autorisation est tracée comme politique de lecture seule.
- Tests DNS, TCP, HTTP HEAD et métriques de l’hôte Agent sur les cibles déclarées ; résultats intégrés à la réévaluation Katsuyu, origine et limites explicites.
- Une collecte terminée et réévaluée affiche sa limite et la suite à préciser,
  y compris pour les dossiers persistés suivis d’une ancienne relance redondante.
- Le diagnostic manuel ne contourne plus une collecte à autoriser ou en cours,
  et ne relance plus les mêmes observations après leur réévaluation complémentaire.
- Une observation plus récente permet de demander une nouvelle analyse.

## [1.27.0] — 2026-09-12 — Architecture et investigations complémentaires

- Migration de tout le code applicatif sous `src/ohana_agent` : jobs, compagnons,
  API, runtime, configuration, observation, plugins et stockage regroupés.
- Serveur HTTP séparé du service applicatif ; noms de modules des plugins,
  builders et loaders simplifiés. Commandes publiques conservées.
- Guides thématiques regroupés sous `docs/` avec un index ; anciens paquets
  génériques retirés du packaging.
- Tests de distribution construits depuis les sources courantes, sans dépendre
  d’anciens artefacts locaux.
- Contrôle d’import de tous les modules du wheel ; ancien doublon inutilisable
  `core/event_bus.py` retiré au profit du bus existant dans `core/events.py`.

- Domaine Tsunade extrait vers `src/ohana_agent/tsunade`, packaging et imports adaptés.
- Collecte complémentaire des journaux proposée dans Shizune, autorisée sur un
  plan borné puis exécutée par Katsuyu et réévaluée par Tsunade.
- Autorisation et intention persistées, reprise après interruption, protection
  contre les doubles réponses et les boucles ; refus et expiration explicites.
- Réconciliation des suggestions persistées encore actuelles ; annulations et
  délais dépassés des collectes traités avant l’arrêt du worker.

## [1.26.16] — 2026-09-11 — Cycle Tsunade et synthèse des incidents

- Le contrôle global des journaux réévalue chaque source concernée avant la
  décision d’arrêt de Katsuyu ; seules les règles de Tsunade déclenchent l’IA.
- Les résultats à traiter sont persistés et repris au prochain passage du worker.
- Nouveau polling `/v1/jobs/next` : l’arrêt est autorisé uniquement à vide, après
  les résultats et leurs suites, pour un worker réveillé par Ohana.
- Synthèse commune Vision/Shizune : priorité, fraîcheur, conclusion et prochaine
  action ; l’absence d’autorisation ne signifie plus absence d’incident.
- Les incidents réseau persistés des équipements supprimés sont clôturés au
  démarrage et à chaque enregistrement de l’architecture ; leur historique est conservé.
- Demande de diagnostic Shizune authentifiée, sans commande libre ni réparation.

Toutes les évolutions importantes d'Ohana-Agent sont documentées dans ce fichier.

Le projet suit les principes de **Semantic Versioning**.

---

# [1.26.13] — Sauvegarde planifiée non bloquante — 2026-08-30

## Corrigé

- Les sauvegardes planifiées s’exécutent désormais en arrière-plan afin de ne
  plus monopoliser le scheduler pendant l’attente d’un job distribué.
- Le dispatcher Wake-on-LAN continue ainsi de s’exécuter toutes les cinq
  secondes et peut réveiller Katsuyu à la fin de la fenêtre de regroupement.

# [1.26.12] — Journaux propres de Tsunade — 2026-08-29

## Ajouté

- La source bornée `infra-01` expose à Katsuyu, uniquement pour le job qui la
  demande, les journaux de `ohana-agent.service` et `ohana-vision.service`.
- Le contrôle quotidien et les investigations Tsunade acceptent désormais
  quatre sources sans transmettre d’accès général à journald.

## Sécurité

- La fenêtre temporelle, les unités systemd, le nombre de lignes, la taille et
  la durée de lecture sont bornés côté Agent.

# [1.26.11] — Réveil Katsuyu fiable — 2026-08-29

## Corrigé

- Le coordinateur de sauvegarde INFRA-01 attend désormais le délai réellement
  prolongé du job distribué et ne signale plus un timeout avant le réveil
  regroupé de Katsuyu.
- Une détection MAC momentanément indisponible n'efface plus la dernière adresse
  Wake-on-LAN valide annoncée par un worker.
- La MAC et l'identité worker déclarées dans la configuration Wake-on-LAN sont
  utilisées comme repli lors de l'enregistrement et du réveil de Katsuyu.

# [1.26.10] — Fenêtre Katsuyu regroupée — 2026-08-28

## Corrigé

- Les jobs automatiques créés pendant la fenêtre de regroupement Wake-on-LAN
  conservent assez de délai pour attendre le réveil planifié de Katsuyu à la fin
  de la fenêtre, au lieu d'expirer avant 05:00.
- Les incidents issus de la santé des journaux sont classés en état dégradé afin
  de signaler une investigation à mener sans annoncer une criticité excessive.

# [1.26.9] — Diagnostic opérateur explicite — 2026-08-27

## Corrigé

- Un clic sur « Lancer le diagnostic » demande désormais l’analyse Katsuyu
  même lorsque la décision automatique de Tsunade serait de surveiller.
- Les cycles automatiques conservent leur filtre déterministe afin de ne pas
  solliciter l’IA pour chaque anomalie stable ou faiblement évolutive.

# [1.26.8] — Réponses Katsuyu complètes — 2026-08-27

## Corrigé

- Tsunade demande jusqu’à 8 192 jetons à l’analyse locale structurée afin que
  Katsuyu puisse restituer intégralement les hypothèses issues des journaux.
- Le contrat Agent-Katsuyu conserve une limite stricte à 16 384 jetons pour
  permettre de futurs diagnostics plus développés.

# [1.26.7] — Investigations Home Assistant ciblées — 2026-08-27

## Corrigé

- Tsunade construit les modèles Home Assistant à partir des identifiants d’entité
  explicitement cités dans les journaux analysés par Katsuyu.
- Le modèle proposé affiche toujours le nom et l’état courant des entités ciblées,
  même lorsqu’elles sont redevenues disponibles après l’erreur.
- Les suggestions ne sont plus exposées au compagnon Shizune mobile ; elles restent
  disponibles dans la page incident Tsunade de Vision.

# [1.26.6] — Suggestions d'investigation Shizune — 2026-08-27

## Ajouté

- Tsunade conserve les commandes d'investigation en lecture seule proposées par
  l'analyse Katsuyu AI lorsqu'elles peuvent aider l'opérateur.
- Le contrat compagnon Shizune expose ces suggestions bornées sans publier les
  hypothèses brutes ni fournir de voie d'exécution directe.

# [1.26.0] — Administration Wake-on-LAN — 2026-08-25

## Ajouté

- L’API d’administration expose la politique Wake-on-LAN effective utilisée par
  Tsunade : activation, broadcast, port et délais.
- Un worker Katsuyu indisponible peut recevoir un réveil de test explicite depuis
  le plan de contrôle, en utilisant uniquement la MAC annoncée par le worker.
- Les capacités déclarent séparément la lecture de la politique WOL et l’action
  de réveil lorsqu’elle est réellement activée.

# [1.25.0] — Wake-on-LAN piloté par Katsuyu — 2026-08-25

## Ajouté

- Katsuyu peut annoncer à Agent l'adresse MAC physique de l'interface Windows
  utilisée pour joindre INFRA-01 ; Tsunade utilise cette donnée durable pour
  réveiller un worker compatible et indisponible avant un job.
- La liste des workers expose cette adresse MAC afin que Vision puisse afficher
  et contrôler la configuration Wake-on-LAN sans dupliquer l'identité du PC.

## Modifié

- La politique Wake-on-LAN n'impose plus un `worker_id` ni une adresse MAC dans
  `shikamaru.yaml` ; les anciens champs restent acceptés pour compatibilité avec
  les configurations déjà migrées par Installer.

## Corrigé

- Un worker existant peut migrer explicitement de `katsuyu-Bubule` vers
  `katsuyu-bubule` en conservant son jeton d'appairage, son historique de jobs
  et son enregistrement durable.

# [1.24.1] — Accès aux journaux HAOS — 2026-08-24

## Corrigé

- Le descripteur temporaire remis à Katsuyu utilise désormais le proxy HTTP
  Home Assistant `/api/hassio/core/logs/latest` comme repli borné, au lieu de
  l'ancienne route `/api/error_log` qui peut répondre 404.

# [1.24.0] — Shizune et robustesse des sauvegardes — 2026-08-24

## Ajouté

- Agent héberge le contrat compagnon borné de Shizune : association explicite,
  session révocable, synthèse Konoha, demandes/réponses Tsunade et activité
  récente, sur un listener HTTPS dédié.
- Les notifications natives facultatives sont envoyées directement à APNs,
  sans dépendance à Home Assistant et sans bloquer Tsunade en cas d’échec.

## Sécurité

- Shizune ne dispose d’aucune exécution directe : ses réponses reviennent à
  Tsunade et les réparations restent validées par les autorisations Agent.
- L’iPhone reçoit uniquement des synthèses bornées ; les journaux et données
  techniques détaillées restent dans Agent/Vision.

## Corrigé

- Le snapshot compact de la base Vision réessaie les verrous SQLite transitoires
  et produit une erreur française détaillée si la contention persiste.
- Agent journalise désormais l’étape exacte qui refuse une source de sauvegarde
  distribuée, sans attendre ni compresser les données sur INFRA-01.

# [1.23.0] — Mémoire, réparations et cockpit Tsunade — 2026-08-24

## Ajouté

- Tsunade conserve les diagnostics déterministes et réparations réussies dans
  sa base de contrôle uniquement après confirmation explicite depuis Vision ou
  Shizune, avec compteurs de réussite, d’échec et niveau de confiance.
- Le premier contrat de réparation supervisée propose uniquement
  `restart_service` pour `dnsmasq.service`. Agent enregistre la provenance de
  l’autorisation, réutilise le helper privilégié existant, puis attend la
  vérification de Shikamaru avant de conclure.
- L’administration peut demander à Tsunade un contrôle déterministe immédiat
  des sources de journaux configurées, sans construire le job dans Vision.
- Une investigation complémentaire `logs.investigate` exige désormais un
  incident `logs.health` actif et un motif explicite, borné et validé fourni
  par l’opérateur ; Agent choisit la source, la fenêtre et les limites.

## Modifié

- La documentation distingue désormais le runtime technique Ohana-Agent des
  rôles fonctionnels qu’il héberge : Shikamaru observe et vérifie, Tsunade
  coordonne et propose, puis Agent autorise les opérations déclarées.
- Le contrat existant de collection d’incidents fournit une synthèse bornée de
  l’historique, du dernier contrôle des journaux et du taux de réussite des
  réparations, sans ajouter de route ni stocker de journaux bruts.
- Les anomalies de journaux conservent le nombre d’occurrences de référence et
  les réparations déclarent leurs conséquences avant validation.

## Corrigé

- La sauvegarde distribuée résout désormais les versions Agent/Vision avant
  d’accepter l’archive, afin qu’un timeout Vision ne laisse plus une archive
  distante sans manifeste.
- `backup.status` tient compte du dernier job `backup.infra` et expose son
  erreur structurée au diagnostic Tsunade.
- Les diagnostics, propositions, faits et résultats Tsunade sont produits en
  français.

# [1.22.0] — Expertise Tsunade et analyses IA avancées — 2026-08-24

## Ajouté

- Tsunade exécute un cycle déterministe borné sur chaque incident demandé :
  procédure connue, investigations autorisées, évaluation de leur suffisance,
  puis recours facultatif à Katsuyu AI uniquement si nécessaire.
- Le contexte IA est limité à l'architecture concernée, l'observation,
  l'historique pertinent, les investigations, les anomalies groupées et les
  réparations connues ; aucun journal brut, historique global ou topologie
  complète n'est envoyé.
- Le résultat avancé distingue interprétation, hypothèses, causes possibles,
  éléments concordants et contradictoires, investigations proposées et niveau
  de confiance.
- L'API d'administration authentifiée permet à Vision de demander le diagnostic
  d'un incident, tandis que les résultats `ai.inference` sont automatiquement
  rattachés à sa chronologie.

## Sécurité

- Une proposition IA reste marquée comme hypothèse et décision en attente ; elle
  ne renseigne jamais le résultat final et n'autorise aucune action.
- Agent ne crée le job IA que si un worker authentifié annonce explicitement la
  capacité `ai.inference`. L'absence d'IA produit un diagnostic de contexte
  insuffisant sans bloquer Tsunade.
- Le contrat d'analyse version 2 conserve la lecture des anciens résultats
  version 1 afin de permettre un déploiement progressif.

# [1.21.0] — Analyse distribuée des journaux — 2026-08-24

## Ajouté

- Tsunade planifie un contrôle configurable `logs.health_check` et déclenche le
  même contrôle immédiatement lors d'un nouvel incident HA-01, LINKY-01 ou
  ZWAVE-01.
- Le contrat `logs.investigate` borne une investigation complémentaire à une
  cible, une fenêtre de deux heures, un motif littéral et quatre Mio.
- Les secrets Home Assistant existants sont remis uniquement au worker qui
  possède le job courant, via le listener HTTPS Katsuyu ; ils ne sont jamais
  persistés dans les paramètres du job.
- Les synthèses Katsuyu ouvrent, mettent à jour ou résolvent des incidents
  Tsunade sans conserver les journaux bruts sur INFRA-01.

## Sécurité

- Les sources sont limitées à HA-01, LINKY-01 et ZWAVE-01, à quatre Mio par
  cible et à quarante-huit heures maximum.
- Agent reste l'unique autorité de création, d'annulation et de validation des
  jobs ; aucun shell ni URL arbitraire n'est accepté.

# [1.20.0] — Incidents Tsunade et investigations sûres — 2026-08-24

## Ajouté

- Tsunade transforme les observations Shikamaru dégradées ou critiques en
  incidents persistants, dédupliqués par équipement, service et capacité.
- Le cycle conserve l'évolution, les références d'observation, le contexte,
  les récurrences, les investigations, diagnostics, actions proposées et le
  résultat final sans recopier l'historique complet de Vision.
- L'API d'administration authentifiée expose un catalogue fini
  d'investigations déterministes : présence réseau, DNS, MQTT, sauvegarde,
  mémoire, CPU, disque et état des unités supervisées.
- Chaque investigation valide son schéma, refuse les paramètres arbitraires,
  applique un timeout, journalise son exécution et retourne un résultat
  structuré. Aucun shell ni lecteur générique de journaux n'est exposé.

## Corrigé

- Agent exclut explicitement du flux Katsuyu les secrets TLS root `ca.key` et
  `ca.srl`, sans modifier leurs permissions, au lieu d'interrompre silencieusement
  le tar au premier fichier illisible.
- La préparation refuse une source illisible ou l'absence de l'instantané
  `vision.db`; le descripteur embarque l'inventaire obligatoire de restauration.
- L'artefact distant reprend le suffixe public historique `.tar.age`, déjà pris
  en charge par Installer, tout en conservant la compression gzip interne.

# [1.19.0] — Inférence Katsuyu structurée — 2026-08-24

## Ajouté

- Le contrat de jobs accepte `ai.inference` avec des paramètres bornés et un
  résultat structuré, sans rendre le LLM obligatoire pour les autres capacités.

# [1.18.1] — Instantané SQLite compact et erreurs fiables — 2026-08-21

## Corrigé

- La sauvegarde distribuée crée maintenant un instantané Vision compact avec
  `VACUUM INTO`, sans modifier la base source ni recopier ses pages libres dans
  le tmpfs limité d'INFRA-01.
- La préparation de la source est terminée avant l'envoi de la réponse HTTP ;
  un manque d'espace retourne désormais une erreur structurée au lieu d'un
  flux vide trompeur pour Katsuyu.
- Le contrôle de capacité et les tests couvrent une base SQLite contenant une
  forte proportion de pages libres.

# [1.18.0] — Sauvegarde distribuée et réveil Katsuyu — 2026-08-20

## Ajouté

- Le job typé `backup.infra` diffuse un tar non compressé à son worker
  propriétaire, reçoit l'artefact `age` et le transmet directement à rclone.
- Les workers exposent `AVAILABLE`, `UNAVAILABLE` ou `WAKING`, ainsi que
  `woken_by_ohana` et les bornes temporelles du réveil.
- Wake-on-LAN cible une seule identité et une seule MAC configurées, sans shell.

## Sécurité et ressources

- Le transfert réutilise le jeton worker individuel, l'identité propriétaire et
  la tentative en cours ; aucun chemin arbitraire ou secret rclone ne traverse
  le contrat.
- INFRA-01 ne compresse plus, ne chiffre plus et ne stocke plus l'archive ; seul
  l'instantané SQLite cohérent demeure temporairement en `tmpfs`.
- Si Katsuyu est requis mais que les jobs distribués sont indisponibles, Agent
  refuse de retomber silencieusement sur le traitement local.
- Aucune extinction de Bubule n'est implémentée dans cette version.

# [1.17.0] — Canal HTTPS dédié aux workers — 2026-08-20

## Ajouté

- Agent peut servir le protocole Katsuyu sur un listener HTTPS distinct de
  l'administration locale, avec certificat et clé configurables.
- L'appairage publie l'empreinte SHA-256 de l'autorité locale afin que
  l'installateur Katsuyu puisse épingler explicitement cette confiance.

## Sécurité

- Le listener worker n'expose que l'appairage, l'enregistrement, la prise de
  job, le heartbeat et la remise de résultat ; les routes de gestion y restent
  indisponibles.
- Les jetons individuels issus de l'appairage sont obligatoires sur ce canal :
  le jeton worker partagé historique n'y est jamais accepté.
- TLS 1.2 constitue la version minimale et le listener d'administration reste
  lié à l'interface locale en HTTP.

# [1.16.0] — Appairage Katsuyu et jobs déterministes — 2026-08-20

## Ajouté

- Agent enregistre les workers Katsuyu, expose leurs capacités à Tsunade et
  persiste une progression bornée pendant le renouvellement du bail.
- Les contrats stricts `backup.compress`, `backup.encrypt` et `backup.verify`
  complètent `system.health`, avec tailles et SHA-256 vérifiables.
- Le worker et l'installation Windows sont extraits dans le projet autonome
  Ohana-Katsuyu afin de ne pas installer Agent sur Bubule.
- Agent expose un appairage temporaire approuvé par Tsunade/Vision et lie le
  jeton délivré à l'identité du worker.

## Sécurité

- Le Bearer worker existant reste l'unique mécanisme d'authentification. Le
  jeton global demeure compatible, tandis que les nouvelles installations
  reçoivent un jeton individuel stocké uniquement sous forme de SHA-256.
- Le secret d'appairage expire, n'est jamais visible dans Vision et le jeton
  individuel n'est délivré qu'une seule fois après approbation explicite.
- Un heartbeat terminal n'est retourné qu'au worker et à la tentative qui
  possédaient effectivement le job.

# [1.15.2] — Arrêt Agent sans faux incident DHCP — 2026-08-20

## Corrigé

- Le helper DHCP considère la disparition attendue de sa requête avec le
  répertoire d'exécution de l'Agent comme une absence de travail, sans laisser
  `ohana-dhcp-reload.service` en échec lors d'un arrêt ou d'une mise à jour.

# [1.15.1] — Export non bloquant et premier worker Katsuyu — 2026-08-20

## Ajouté

- La commande `ohana-katsuyu` réclame exclusivement les types de jobs pour
  lesquels un handler local existe et exécute `system.health` sans shell, LLM
  ni paramètre libre.
- Katsuyu réutilise le jeton worker, les ACL et les endpoints de jobs Agent
  introduits en 1.15.0 ; aucun nouveau transport ni système d'authentification
  n'est ajouté.

## Corrigé

- La livraison durable vers Vision reste asynchrone après la mise en file. Un
  rattrapage volumineux ne bloque plus le scheduler, MQTT ou la publication de
  la santé de l'hôte Agent.

## Validation

- 1 308 tests réussis, 1 ignoré, Ruff et tests du cycle complet
  `system.health` Katsuyu vers Agent validés.

# [1.15.0] — Protection INFRA-01 et jobs distribués — 2026-08-20

## Ajouté

- Un protocole de jobs Tsunade vers Katsuyu, optionnel et désactivé par
  défaut, avec authentification worker distincte, types autorisés, validation
  stricte, timeout, bail, reprise, idempotence, rétention et résultat vérifié
  par SHA-256.
- Le premier contrat déterministe `system.health`, sans paramètre libre, pour
  mesurer les ressources de l'hôte Katsuyu sans LLM.
- La télémétrie de l'hôte publie désormais la RAM totale et disponible, le
  swap et la température lorsqu'elle est accessible.

## Modifié

- La file d'observations Vision est bornée et compactable afin de protéger la
  mémoire et le stockage d'INFRA-01.
- La sauvegarde INFRA-01 vérifie la capacité du tmpfs avant l'instantané et
  expose des diagnostics de ressources plus précis.

## Validation

- 1302 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.14.4] — Fin correcte du chiffrement INFRA-01 — 2026-08-13

## Corrigé

- La sauvegarde INFRA-01 ferme désormais explicitement le flux envoyé à
  `age` avant d'attendre la fin du chiffrement. Le processus ne reste plus
  bloqué indéfiniment après la création de l'archive.
- L'état d'exécution de la sauvegarde redevient disponible après la fin du
  chiffrement au lieu de rester sur `Backup in progress`.

## Validation

- 1285 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.14.3] — Archive INFRA-01 adaptée au tmpfs — 2026-08-13

## Corrigé

- L'archive tar d'INFRA-01 est désormais compressée en flux avant son
  chiffrement avec `age`, afin que l'instantané SQLite et l'archive puissent
  coexister dans le tmpfs sans saturer `/run`.
- Agent vérifie avant la sauvegarde que le tmpfs peut contenir l'instantané
  Vision et une réserve minimale pour l'archive.
- Si `age` interrompt le flux, son diagnostic est désormais remonté à la place
  du message générique `[Errno 32] Broken pipe`.

## Validation

- 1285 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.14.2] — Inventaire Vision via l'API locale — 2026-08-13

## Corrigé

- La sauvegarde INFRA-01 lit la version de Vision depuis son API locale
  `/api/version`, accessible au compte `ohana-agent`, sans tenter d'exécuter un
  binaire protégé dans l'environnement privé du compte `ohana-vision`.

## Validation

- 1283 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.14.1] — Inventaire Vision fiable pour les sauvegardes — 2026-08-13

## Corrigé

- La sauvegarde INFRA-01 lit la version de Vision depuis son propre
  environnement `/opt/ohana-vision/venv`, au lieu de la rechercher à tort dans
  l'environnement Python séparé d'Agent.

## Validation

- 1282 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.14.0] — Identité age gérée pour INFRA-01 — 2026-08-13

## Modifié

- La sauvegarde INFRA-01 lit automatiquement son destinataire public dans
  `/etc/ohana-agent/keys/infra-01.agepub`.
- Avant chaque sauvegarde, Agent envoie et valide la copie de récupération de
  l'identité dans `icloud:Ohana/Recovery/infra-01.agekey`.
- L'ancien champ direct `age_recipient` reste accepté pour la migration.

## Validation

- 1279 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.13.1] — Identité du plugin Sauvegardes — 2026-08-13

## Corrigé

- Le plugin est désormais présenté comme **Sauvegardes**, puisqu'il protège à
  la fois les systèmes HAOS et INFRA-01.
- Son manifeste décrit l'ensemble des sauvegardes Ohana et passe en version
  interne `0.2.0`.

# [1.13.0] — Sauvegarde logique d'INFRA-01 — 2026-08-13

## Ajouté

- Le plugin `backup` archive les configurations Agent, Vision, dnsmasq et
  Chrony ainsi qu'un instantané SQLite cohérent de Vision.
- L'archive est produite et chiffrée avec `age` dans un `tmpfs`, puis envoyée
  directement vers iCloud sans staging sur la carte microSD.
- Un descripteur placé dans l'archive chiffrée lie son identité, sa date et ses
  versions au manifeste public utilisé par Ohana-Installer.
- La sauvegarde peut être planifiée ou lancée immédiatement avec l'identifiant
  strict `infra-01`.

## Sécurité

- Le manifeste est publié uniquement après validation distante de l'archive.
- La rétention iCloud est désactivée par défaut. Lorsqu'elle est activée, elle
  protège la nouvelle sauvegarde et ne supprime que d'anciens dossiers complets.
- La clé privée `age` n'est jamais enregistrée sur INFRA-01.

## Validation

- 1278 tests réussis, 1 ignoré, Ruff et contrôles de distribution validés.

# [1.12.7] — Streaming HAOS sans Content-Length — 2026-08-11

## Corrigé

- Le téléchargement d'une sauvegarde HAOS utilise désormais la taille exacte
  publiée par `backup/info` lorsque Home Assistant diffuse l'archive sans
  en-tête HTTP `Content-Length`.
- Le flux reste strictement borné : Agent refuse encore l'envoi si ni les
  métadonnées HAOS ni la réponse HTTP ne fournissent une taille positive.
- La protection de la carte microSD d'INFRA-01, le streaming vers rclone et la
  validation de la taille distante restent inchangés.

# [1.12.6] — Sauvegardes HAOS immédiates — 2026-08-11

## Ajouté

- L'administration peut déclencher immédiatement la sauvegarde d'une cible
  HAOS précise. L'appel répond sans attendre la création et l'envoi de
  l'archive, tandis que l'exécution continue en arrière-plan dans Agent.
- Le déclenchement vérifie l'identifiant exact de la cible, son activation et
  celle du plugin, et refuse une seconde exécution simultanée pour la même
  cible.
- L'état d'exécution de chaque cible est exposé à Vision jusqu'à la fin réelle
  de la tâche afin d'empêcher un nouveau déclenchement depuis l'interface.

# [1.12.5] — Configuration sécurisée dans Vision — 2026-08-11

## Modifié

- Les jetons Home Assistant et les mots de passe de chiffrement peuvent être
  enregistrés directement depuis les champs masqués de Vision. Une valeur
  laissée vide conserve le secret déjà enregistré.
- Le client de sauvegarde utilise les commandes WebSocket publiques
  `backup/info`, `backup/generate` et `backup/delete`, ainsi que la route
  publique de téléchargement de Home Assistant.
- Agent pilote la création ou la reconnexion du remote iCloud avec le protocole
  non interactif de rclone et une seconde étape 2FA.

## Sécurité

- Les secrets directs et la configuration rclone sont protégés en mode `0600`
  et ne sont jamais renvoyés par l'API d'administration.
- L'ancien fichier `backup.env` reste accepté uniquement comme mécanisme de
  migration.

# [1.12.4] — Sauvegardes HAOS chiffrées vers iCloud — 2026-08-11

## Ajouté

- Le plugin `backup` crée des sauvegardes complètes et chiffrées de HA-01,
  LINKY-01 et ZWAVE-01, puis les transmet directement à iCloud avec `rclone`
  sans écrire l'archive sur la carte microSD d'INFRA-01.
- Chaque cible dispose de sa propre activation, adresse HAOS, heure
  quotidienne, délai, politique TLS et action préparatoire optionnelle. La
  cible ZWAVE-01 peut ainsi attendre un export NVM avant la sauvegarde HAOS.
- L'administration Agent expose la configuration du plugin à Vision et
  l'applique immédiatement avec replanification atomique des tâches.

## Sécurité

- Les jetons HAOS et mots de passe de chiffrement sont lus depuis le fichier
  protégé `/etc/ohana-agent/backup.env` ou depuis l'environnement du processus,
  sans être renvoyés à Vision.
- Une ancienne sauvegarde Ohana n'est supprimée du HAOS qu'après envoi de
  l'archive, validation de sa taille distante et publication de son SHA-256.
- Les fichiers temporaires rclone sont refusés hors `tmpfs` par défaut.
- Le diagnostic immédiat vérifie les accès HAOS et rclone sans créer, envoyer
  ni supprimer de sauvegarde.

## Qualité

- Tests de configuration, planification cron, API HAOS, chiffrement, streaming,
  validation distante, rotation locale, lecture sécurisée des secrets et
  administration depuis Vision.

---

# [1.12.3] — Santé hôte partagée et uptimes lisibles — 2026-08-10

## Modifié

- La santé de la machine hôte est collectée une seule fois par Agent puis
  publiée à l'identique vers Home Assistant et Vision.
- Les uptimes de l'hôte et d'Agent sont affichés sous forme compacte en jours,
  heures et minutes, tout en conservant les secondes brutes dans le snapshot.
- Les services redondants déterminent désormais aussi l'état global, les
  incidents critiques et l'impact sur leur équipement. La perte d'un seul DNS
  produit un service et un état global dégradés ; le DNS n'est indisponible que
  si toutes ses instances le sont.
- Les installations existantes possédant plusieurs DNS activés bénéficient
  automatiquement du groupe logique `dns`, même si leur ancien fichier de
  configuration ne contient pas encore `availability_group`.

## Ajouté

- Agent transmet à Vision une observation `host.health` avec les ressources,
  la température disponible, les uptimes et les diagnostics systemd.

## Qualité

- Tests du formatage des durées, du mapping d'observation, du reporter partagé
  et des scénarios DNS partiellement ou totalement indisponible avec Z-Wave.

---

# [1.12.2] — Correctif santé hôte et helper DHCP — 2026-08-10

## Corrigé

- Les modèles MQTT Discovery des métriques hôte optionnelles produisent
  désormais un template Jinja valide. CPU, charge normalisée, mémoire, swap,
  disque et uptime hôte ne restent plus à `Inconnu` lorsque la valeur est
  disponible.
- Le point d'entrée privilégié du helper DHCP ne charge plus les modèles
  Pydantic de l'API d'administration. Il reste exécutable lorsqu'une demande
  DHCP arrive pendant le remplacement de l'environnement Python d'Agent.

## Qualité

- Tests de non-régression sur le modèle MQTT exact et sur l'absence
  d'importation de Pydantic par le point d'entrée DHCP.

---

# [1.12.1] — Santé hôte et services redondants — 2026-08-10

## Ajouté

- Agent publie dans Home Assistant un appareil « Ohana Host » distinct avec
  l'état synthétique de la machine, le CPU, la charge normalisée, la mémoire,
  le swap, le disque racine, la température lorsqu'elle est disponible et les
  uptimes de l'hôte et d'Agent.
- Les redémarrages automatiques d'Agent et les unités systemd Ohana en échec
  sont exposés avec les raisons de dégradation ou d'incident critique.
- Les pressions CPU, charge, mémoire, swap et température doivent persister
  pendant trois mesures avant d'affecter la santé ; un disque presque plein,
  une boucle de redémarrage ou une unité Ohana en échec sont signalés
  immédiatement.

## Modifié

- Les instances partageant `metadata.availability_group` sont comptées comme
  un service logique dans la synthèse Home Assistant. Une panne partielle du
  DNS redondant produit ainsi un service dégradé, sans masquer les alertes
  techniques propres à chaque instance.

## Qualité

- Tests déterministes de collecte procfs/sysfs, seuils persistants,
  récupération, incidents immédiats, MQTT Discovery et agrégation DNS.
- Suite complète, lint, formatage, paquets et installation isolée validés avant
  publication.

---

# [1.12.0] — Livraison durable vers Vision — 2026-08-10

## Ajouté

- Les observations destinées à Ohana-Vision sont enregistrées dans une outbox
  SQLite avant leur première tentative d'envoi.
- Un worker rejoue automatiquement le backlog dans son ordre d'origine après
  une indisponibilité ou un redémarrage, sans dupliquer les observations déjà
  acceptées par Vision.
- Les réglages `vision.outbox_path` et `vision.outbox_retry_seconds` permettent
  d'adapter le stockage et la cadence de reprise ; la production utilise par
  défaut `/var/lib/ohana-agent/vision-outbox.db`.

## Modifié

- Le contrat Agent vers Vision expose désormais l'identifiant immuable et le
  message de l'observation au premier niveau du document JSON.
- Une panne de Vision après la synchronisation initiale ne suspend plus les
  contrôles : les observations continuent et restent garanties sur disque.

## Qualité

- Tests de redémarrage, déduplication, ordre de rejeu et reprise automatique.
- Suite complète, lint, formatage et installation isolée validés avant
  publication.

---

# [1.11.11] — Alertes Home Assistant contextualisées — 2026-08-10

## Modifié

- Le capteur Home Assistant « Alertes actives » expose les équipements et les
  capacités affectés, ainsi qu'un détail stable de chaque anomalie, sans ajouter
  une entité par équipement ou par capacité.
- Le capteur MQTT Discovery « Dernière évaluation » est supprimé de
  Home Assistant afin de ne plus encombrer le journal avec un horodatage à
  chaque nouvelle synthèse. L'horodatage reste présent dans la synthèse MQTT.
- Le message critique détaillé reste disponible dans la synthèse MQTT brute,
  mais n'est plus exposé comme attribut Home Assistant susceptible de devenir
  périmé entre deux changements d'état significatifs.
- Les changements d'infrastructure réinitialisent correctement l'état de
  déduplication des synthèses Home Assistant.

## Qualité

- Le test MQTT Discovery vérifie la suppression automatique de l'ancienne
  entité déjà enregistrée.
- Des tests garantissent qu'un changement d'horodatage ou de message seul ne
  republie rien, tandis qu'un changement de santé est publié immédiatement.

---

# [1.11.10] — Synthèse Home Assistant stable — 2026-08-07

## Corrigé

- La synthèse MQTT Home Assistant n'est plus republiée lorsque seul son
  horodatage change ; seuls les changements de santé significatifs créent un
  nouvel état.
- Le battement périodique ne provoque plus de nouvelle évaluation visible dans
  Home Assistant lorsque la santé reste inchangée.
- Les entités Discovery ne deviennent plus faussement indisponibles entre deux
  synthèses stables.

## Qualité

- Version du paquet alignée sur `1.11.10`.

---

# [1.11.9] — Correction test ping — 2026-08-05

## Modifié

- Une réponse ICMP Windows n’est désormais valide que si elle contient un TTL..

## Qualité

- Tests adaptés.
- Version du paquet alignée sur `1.11.9`.

---

# [1.11.8] — Type dédié aux modules Z-Wave — 2026-08-04

## Modifié

- Les équipements découverts par Z-Wave JS sont désormais publiés avec le
  type explicite `zwave_module`, distinct des passerelles et des objets
  connectés génériques.
- Le contrat de topologie accepte officiellement le type « Module Z-Wave ».

## Qualité

- Tests de découverte adaptés pour vérifier le nouveau type tout en préservant
  les équipements manuels existants.
- Version du paquet alignée sur `1.11.8`.

---

# [1.11.7] — Découverte automatique des nœuds Z-Wave — 2026-08-04

## Ajouté

- Le plugin Z-Wave découvre automatiquement les nœuds exposés par Z-Wave JS
  via WebSocket et les projette dans la topologie publiée vers Vision.
- Une observation `zwave.node.alive` est publiée pour chaque équipement afin
  d’exposer explicitement son état vivant, mort ou inconnu.
- Les états `alive`, `awake` et `asleep` sont considérés sains afin qu’un
  équipement sur batterie endormi ne soit pas signalé en panne.

## Modifié

- La topologie Z-Wave ne reproduit pas le maillage radio : chaque équipement
  découvert est uniquement rattaché à la passerelle `zwave_gateway`.
- La configuration de production déclare `ZWAVE-01` et le service Z-Wave JS
  WebSocket sur le port 3000.

## Qualité

- Tests de découverte, réconciliation, retrait de nœud, panne du contrôleur et
  intégration complète du démarrage Agent vers Vision.
- Version du paquet alignée sur `1.11.7`.

---

# [1.11.6] — Cohérence des capacités suspendues — 2026-08-04

## Corrigé

- Les suspensions planifiées du plugin de télémétrie Home Assistant publient
  désormais la capacité publique `home_assistant.telemetry.freshness`, comme
  les observations exécutées, au lieu de la commande interne
  `home_assistant_telemetry.freshness`.
- La timeline ne conserve plus deux capacités concurrentes pouvant maintenir
  un ancien état indisponible pendant une plage de surveillance inactive.

## Qualité

- Test du chemin suspendu pour garantir l'identifiant envoyé à Ohana-Vision.
- Version du paquet alignée sur `1.11.6`.

---

# [1.11.5] — Routage des suspensions d’équipements — 2026-08-01

## Corrigé

- Les observations suspendues des équipements conservent désormais le
  discriminant `target_type: device` normalement ajouté par le plugin réseau.
- Une surveillance planifiée hors plage est ainsi routée vers l’équipement
  concerné au lieu d’être interprétée comme un service d’infrastructure.

## Qualité

- Reproduction du second crash observé sur Infra-01 après le déploiement de
  1.11.4 pour la surveillance planifiée de `SUN-01`.
- Tests du routage suspendu, du moteur d’observation et de l’export Vision.
- Version du paquet alignée sur `1.11.5`.

---

# [1.11.4] — Stabilité des surveillances planifiées — 2026-08-01

## Corrigé

- Les observations suspendues hors de leur plage horaire sont désormais
  exportées vers Ohana-Vision avec l'état `unknown`, seul état neutre accepté
  par le contrat Vision, au lieu de provoquer l'arrêt d'Ohana-Agent.
- Les métadonnées `monitoring_suspended` et `next_activation` sont conservées
  afin de distinguer une suspension planifiée d'une panne.

## Qualité

- Test du mapping de tous les états Agent, y compris `SUSPENDED`.
- Test d'intégration de l'export HTTP d'une observation suspendue vers Vision.
- Version du paquet alignée sur `1.11.4`.

---

# [1.11.3] — Stabilité MQTT Home Assistant — 2026-08-01

## Corrigé

- Les mises à jour d’infrastructure ne redémarrent plus la connexion MQTT
  lorsque sa configuration est inchangée et ne publient donc plus un faux état
  `offline` dans Home Assistant.
- Le résumé de santé MQTT est désormais retenu afin de restaurer immédiatement
  l’état des entités après une reconnexion de Home Assistant.

## Qualité

- Test de non-régression vérifiant qu’une reconfiguration d’infrastructure ne
  déconnecte pas le publisher et ne publie pas `offline`.
- Version du paquet alignée sur `1.11.3`.

---

# [1.11.2] — Résolution des serveurs DNS nommés — 2026-07-31

## Corrigé

- Résolution préalable des noms d’hôte utilisés comme serveurs DNS explicites
  afin de fournir à `dnspython` l’adresse IP qu’il exige, sans modifier le nom
  de serveur publié dans les observations.

## Qualité

- Tests de résolution des serveurs DNS nommés et des erreurs de résolution.
- Version du paquet alignée sur `1.11.2`.

---

# [1.11.1] — Application fiable des réservations DHCP — 2026-07-31

## Ajouté

- Helper privilégié `ohana-agent-dhcp-reload-helper` chargé d’appliquer les
  changements DHCP sans donner au processus Agent un accès direct à la base des
  baux dnsmasq.

## Corrigé

- Suppression ciblée des anciens baux qui contredisent une nouvelle réservation
  par adresse MAC ou par adresse IPv4 avant le redémarrage de dnsmasq.
- Lecture correcte des serveurs DNS NetworkManager lorsque `nmcli` les sépare
  avec le caractère `|`.
- Autorisation du helper NetworkManager restreint par sudo depuis l’unité
  `ohana-agent.service`.

## Qualité

- Validation du format de la demande privilégiée, des adresses MAC et du
  redémarrage systématique de dnsmasq même si la purge échoue.
- Version du paquet alignée sur `1.11.1`.

---

# [1.11.0] — Lot C : administration réseau sécurisée — 2026-07-30

## Ajouté

- Lecture de l’état NetworkManager de l’hôte Agent : interface, connexion,
  adresse IPv4, passerelle, DNS et mode statique ou DHCP.
- API d’administration `system.network.*` pour préparer, appliquer, confirmer
  ou restaurer une configuration réseau.
- Helper privilégié limité `ohana-agent-network-helper`, sans droit root
  général pour le processus Agent.
- Application des changements avec sauvegarde et retour automatique entre 30
  et 300 secondes si la nouvelle configuration n’est pas confirmée.

## Sécurité

- Une seule transaction réseau peut être en attente à la fois.
- Les interfaces, adresses, passerelles, DNS et identifiants de transaction sont
  validés avant toute commande NetworkManager.
- Les instantanés de restauration sont conservés dans un répertoire root en
  permissions `0700`, avec fichiers `0600`.

## Qualité

- Tests des modèles réseau, du repository, des routes HTTP et du refus d’une
  seconde transaction en attente.
- Version du paquet alignée sur `1.11.0`.

---

# [1.10.0] — Lot B : Téléinformation directe et plages de surveillance — 2026-07-30

## Ajouté

- Récepteur HTTP authentifié dédié aux trames décodées envoyées directement par
  `teleinfo2mqtt`, sans dépendance à Home Assistant ni au broker de HA-Green.
- Mode `direct_http` du plugin Téléinformation, avec identification de la source
  et du compteur Linky, contrôle de `SINSTS`, `NTARF` et de l’index Tempo actif.
- Plages horaires facultatives sur les équipements, avec fuseau horaire, jours
  actifs et délai de démarrage.
- État `suspended` publié lors de la suspension planifiée et exclu des incidents
  et de la dégradation de la santé globale.

## Compatibilité

- Le mode historique Home Assistant reste accepté pour les configurations
  Téléinformation existantes.
- Une seule observation de suspension est publiée par période continue afin de
  ne pas remplir inutilement l’historique.

## Qualité

- Tests du récepteur HTTP, de son authentification, du stockage des trames, du
  contrôle direct Tempo et des plages horaires, y compris les périodes passant
  minuit et le délai de démarrage.
- Version interne du plugin Téléinformation portée à `0.2.0`.
- Version du paquet alignée sur `1.10.0`.

---

# [1.9.0] — Lot A : télémétrie générique et cibles réseau — 2026-07-30

## Ajouté

- Plugin `home_assistant_telemetry` et capacité `home_assistant.telemetry.freshness`.
- Prise en charge des noms d’hôte et noms DNS pour les équipements.
- Adresse résolue exposée dans les observations de présence réseau.

## Modifié

- Shelly Telemetry devient **Télémétrie Home Assistant**.
- Les services et configurations `shelly_telemetry` restent acceptés pendant la migration.
- Nouvel argument `--home-assistant-telemetry-config`, avec ancien argument conservé comme alias.

---

# [1.8.1] — Fraîcheur Tempo contextuelle — 2026-07-29

## Corrigé

- `NTARF` n’est plus considéré comme une télémétrie devant être actualisée en
  continu : sa valeur reste validée, mais son ancienneté est normale entre les
  bascules de 6 h et 22 h.
- Seuls `SINSTS` et l’index Tempo désigné par la valeur courante de `NTARF`
  doivent présenter une mesure récente.
- Les cinq index Tempo inactifs restent disponibles dans les métadonnées sans
  dégrader le service lorsque leur horodatage est ancien.
- Une grâce de 30 secondes évite une fausse alerte lorsque `NTARF` bascule juste
  avant la première mise à jour du nouvel index actif.
- Version interne du plugin Téléinformation portée à `0.1.1`.

## Qualité

- Tests de non-régression ajoutés pour un `NTARF` ancien, des index inactifs
  anciens, un index actif ancien et la courte transition de période Tempo.
- Version du paquet alignée sur `1.8.1`.

# [1.8.0] — Téléinformation Linky — 2026-07-29

## Ajouté

- Nouveau plugin `teleinformation` et capacité
  `teleinformation.freshness`.
- Contrôle de la chaîne Linky → série → `teleinfo2mqtt` → MQTT → Home
  Assistant à partir des entités `SINSTS` et `NTARF`.
- Lecture facultative des six index Tempo `EASF01` à `EASF06`.
- Interprétation automatique de la couleur Bleue, Blanc ou Rouge et de la
  période HC ou HP à partir de `NTARF`.
- Configuration et test immédiat depuis l’administration des plugins.
- Déclaration par service dans `infrastructure.yaml`, avec une tâche périodique
  par compteur Linky.

## Qualité

- Tests unitaires du client Home Assistant, de la fraîcheur, du mapping Tempo,
  du builder, du plugin et du parcours scheduler → Vision.
- Version du paquet alignée sur `1.8.0`.

# [1.7.5] — Exécution planifiée Shelly Telemetry — 2026-07-29

## Corrigé

- Les tâches périodiques Shelly utilisent désormais la commande
  `shelly_telemetry.freshness`, conforme à l’identifiant enregistré du plugin.
- Le dispatcher ne cherche plus un plugin inexistant nommé `shelly` lors des
  exécutions automatiques.
- Les observations programmées sont de nouveau publiées vers Vision et peuvent
  alimenter l’état du service et de l’équipement.
- Version interne du plugin Shelly Telemetry portée à `0.2.1`.

## Qualité

- Test de non-régression complété sur la commande générée et son exécution
  réelle à travers le dispatcher et le pipeline d’observation.
- 1 158 tests réussis après construction du wheel et du sdist.
- Version du paquet alignée sur `1.7.5`.

# [1.7.4] — Replanification Shelly Telemetry — 2026-07-29

## Corrigé

- La reconfiguration du plugin Shelly Telemetry reconstruit désormais ses
  services à partir de l’infrastructure d’exécution courante.
- L’application d’une architecture contenant des services
  `shelly_telemetry` recrée immédiatement les tâches correspondantes.
- Les tâches périodiques Shelly restent cohérentes après modification de la
  connexion Home Assistant ou de l’intervalle du plugin.

## Qualité

- Test de non-régression ajouté pour deux services Shelly ajoutés par
  l’architecture puis replanifiés par la configuration globale.
- 1 158 tests réussis après construction du wheel et du sdist.
- Version du paquet alignée sur `1.7.4`.

# [1.7.3] — Shelly Telemetry par service — 2026-07-28

## Ajouté

- Publication MQTT du résumé de santé global sur `ohana/health/summary`.
- MQTT Discovery Home Assistant pour le score, l'état global, les incidents
  critiques, les alertes, les services dégradés ou indisponibles, les capacités
  sans observation récente et la date de dernière évaluation.
- Topic de disponibilité `ohana/status` avec Last Will MQTT.
- Paramètres Home Assistant intégrés au plugin MQTT : activation, Discovery,
  préfixes et battement périodique.

## Corrigé

- Shelly Telemetry est désormais déclaré comme un service rattaché au nœud de
  l’équipement, au lieu d’utiliser des métadonnées particulières sur la carte.
- Les observations ciblent le service déclaré, ce qui permet à la criticité du
  service d’alimenter naturellement la santé, les alertes et les incidents.
- L’entité de puissance, l’entité d’énergie facultative et l’âge maximal sont
  configurés dans les métadonnées de chaque service `shelly_telemetry`.

## Qualité

- Version du paquet alignée sur `1.7.3`.
- 1157 tests réussis.

# [1.7.2] — Z-Wave JS Server WebSocket — 2026-07-28

## Corrigé

- Le plugin `zwave` utilise désormais le protocole WebSocket de Z-Wave JS
  Server exposé par Home Assistant sur le port `3000`.
- Le contrôle attend l’initialisation complète du pilote Z-Wave avant de
  produire une observation saine.
- Les installations autonomes exposant encore `/health/zwave` en HTTP ou HTTPS
  restent prises en charge explicitement par les métadonnées du service.
- La sélection Shelly Telemetry et les identifiants d’entités Home Assistant
  sont désormais définis sur chaque équipement de la topologie, et non dans la
  configuration globale du plugin.
- Les observations Shelly ciblent maintenant directement l’équipement concerné.

## Ajouté

- Versions du serveur et du pilote, identifiant Home ID et nombre de nœuds dans
  les métadonnées de l’observation `zwave.status`.
- Version d’Ohana-Agent dans la réponse `/v1/capabilities` de l’API
  d’administration, pour affichage dans Vision.
- Dépendance d’exécution `zwave-js-server-python`.

## Qualité

- Version du paquet alignée sur `1.7.2`.
- Tests dédiés au protocole WebSocket, au port `3000` par défaut et au contrat
  de version d’administration.
- 1150 tests réussis.

---

# [1.7.1] — Commande d’autorisation Freebox — 2026-07-28

## Corrigé

- Le script d’autorisation Freebox n’est plus dépendant du dépôt source sur INFRA-01.
- La configuration WireGuard de production est utilisée par défaut depuis
  `/etc/ohana-agent/plugins/wireguard.yaml`.

## Ajouté

- Commande installée `ohana-agent-authorize-freebox`.
- Module d’exécution inclus dans le wheel sous
  `plugins.wireguard.authorize_freebox`.
- Tests du stockage du jeton après validation et du refus d’autorisation.
- Vérification de la présence du nouvel exécutable dans les métadonnées du wheel.

## Qualité

- Version du paquet et version applicative Freebox alignées sur 1.7.1.
- 1144 tests réussis.
- Wheel et archive source Ohana-Agent 1.7.1 construites et vérifiées.

---

# [1.7.0] — Freebox WireGuard et Shelly Telemetry — 2026-07-27

## Corrigé

- Le plugin `wireguard` n’inspecte plus une interface locale sur INFRA-01.
- L’état du serveur WireGuard est désormais lu directement dans Freebox OS à partir du service WireGuard déclaré sur le nœud Freebox.

## Ajouté

- Authentification à l’API Freebox OS avec `app_id`, `app_token` et session temporaire.
- Contrôle de l’état `started` du serveur VPN `wireguard` et remontée du nombre de connexions lorsqu’il est disponible.
- Script `scripts/authorize_freebox.py` pour demander l’autorisation sur l’écran de la Freebox et enregistrer le jeton.
- Plugin `shelly_telemetry` et capacité `shelly.telemetry.freshness`.
- Vérification de la fraîcheur des capteurs de puissance et d’énergie Shelly via l’API REST de Home Assistant.
- Distinction entre une puissance valide de `0 W` et une télémétrie qui n’est plus remontée.
- Masquage et conservation des jetons Freebox et Home Assistant dans l’administration des plugins.
- Nouvel argument `--shelly-telemetry-config` et intégration au service systemd.

## Qualité

- 1140 tests unitaires, d’intégration, HTTP et de packaging réussis.
- Wheel et archive source 1.7.0 construites et vérifiées.

---

# [1.6.0] — Z-Wave et WireGuard — 2026-07-27

## Ajouté

- Plugin intégré `zwave` et capacité `zwave.status`.
- Interrogation de l’état de connexion de Z-Wave JS UI via son point de santé.
- Découverte des services Z-Wave depuis `infrastructure.yaml`, avec port 8091 par défaut.
- Plugin intégré `wireguard` et capacité `wireguard.status`.
- Inspection locale des interfaces WireGuard avec `wg show` et contrôle optionnel de l’âge du dernier échange d’un pair.
- Reconfiguration à chaud, planification et test immédiat des deux plugins depuis Vision.
- Nouveaux arguments `--zwave-config` et `--wireguard-config`.

## Sécurité

- Le plugin WireGuard exécute uniquement la commande fixe `wg show <interface> latest-handshakes`.
- Aucune clé privée WireGuard n’est lue ni exposée dans les observations.
- La vérification TLS du plugin Z-Wave reste activée par défaut.

## Qualité

- 1131 tests unitaires, d’intégration, HTTP et de packaging réussis.
- Tests dédiés aux chargeurs, constructeurs, politiques, reprises et contrats d’observation.
- Service systemd, scripts de déploiement et artefacts de distribution mis à jour.

---

# [1.5.0] — Observation DHCP — 2026-07-27

## Ajouté

- Plugin intégré `dhcp` et capacité `dhcp.status`.
- Découverte automatique des services de type `dhcp` depuis
  `infrastructure.yaml`.
- Vérification locale de l’état `dnsmasq` sans demande de bail artificielle.
- Réutilisation du lecteur dnsmasq existant pour la configuration et les baux.
- Lecture de la plage IPv4 configurée et des baux dnsmasq actifs.
- Exclusion des baux expirés, des adresses hors plage et des doublons.
- Calcul du nombre d’adresses disponibles et du taux d’occupation de la plage.
- Seuil configurable transformant une occupation excessive en observation
  indisponible.
- Reconfiguration à chaud, reconstruction des tâches et test immédiat depuis
  l’administration des plugins.
- Nouvel argument `--dhcp-config`, fichier de configuration et intégration au
  service systemd.
- Déclaration du service `dhcp-primary` dans l’infrastructure de production.
- La surveillance de présence réseau peut être activée ou désactivée pour
  chaque équipement depuis
  `topology.devices[].metadata.network_presence_enabled`.

## Sécurité

- La commande `systemctl is-active dnsmasq.service` est définie dans le code et
  ne peut pas être remplacée par une requête d’administration.
- Le plugin lit les fichiers dnsmasq mais ne les modifie jamais.
- L’administration existante des paramètres et réservations DHCP reste séparée
  du plugin d’observation.

## Qualité

- 1115 tests unitaires, d’intégration, HTTP et de packaging réussis.
- Construction et installation validées des artefacts wheel et sdist 1.5.0.

## Contrat d’observation

- `capability_id` : `dhcp.status` ;
- `service_id` : identifiant du service DHCP ;
- métadonnées : état du service, plage, taille du pool, baux actifs, baux
  expirés et taux d’occupation.

# [1.4.0] — Présence réseau des équipements — 2026-07-27

## Ajouté

- Plugin intégré `network` et capacité `network.reachable`.
- Découverte automatique des équipements de topologie disposant d'une adresse
  directe ou rattachés à un nœud avec endpoint IP.
- Vérification légère par ICMP, complétée par la table ARP locale lorsqu'un
  équipement ne répond pas au ping.
- Répartition des contrôles sur tout l'intervalle pour éviter une rafale de
  requêtes lorsque plusieurs équipements sont déclarés.
- Validation des adresses IP portées directement par les équipements de
  topologie.
- Délai configurable, retries immédiats et seuil de plusieurs cycles échoués
  avant de déclarer un équipement indisponible.
- État `unknown` pendant la confirmation d'une absence ou lorsque la commande
  système de vérification n'est pas disponible.
- Observations de présence séparées de la santé globale des services et de
  l'infrastructure.
- Reconfiguration automatique des tâches après une modification de la
  topologie depuis Ohana-Vision.
- Administration, test immédiat sans modification de l'historique des échecs,
  configuration CLI et unité systemd du plugin réseau.

## Qualité

- 1088 tests unitaires, d'intégration, HTTP et de packaging réussis.
- Construction validée des artefacts wheel et sdist 1.4.0.

## Contrat d'observation

- `capability_id` : `network.reachable` ;
- `service_id` : identifiant de l'équipement ;
- `node_id` : nœud rattaché, ou identifiant de l'équipement en son absence ;
- métadonnées : adresse, méthode, tentatives, échecs consécutifs et seuil.

# [1.3.0] — Administration des plugins — 2026-07-27

## Ajouté

- Contrat public d’administration des plugins avec inventaire, lecture,
  modification et test immédiat.
- Exposition des états de cycle de vie, de planification, d’exécution et de la
  dernière erreur connue.
- Activation et désactivation persistantes des plugins DNS, NTP et MQTT.
- Reconfiguration à chaud et reconstruction des tâches du scheduler sans
  redémarrage de l’Agent.
- Écriture atomique avec restauration de la configuration précédente en cas
  d’échec d’application.
- Masquage du mot de passe MQTT et conservation du secret lorsque le champ est
  laissé vide par Vision.
- Tests immédiats `dns.resolve`, `ntp.query` et `mqtt.roundtrip`.
- Capacités `plugins.read`, `plugins.write` et `plugins.test`.
- Client SNTP natif sans dépendance Python supplémentaire.
- Découverte automatique des services de type `ntp` dans
  `infrastructure.yaml`.
- Observation `ntp.query` avec décalage d'horloge, temps aller-retour, strate,
  version NTP et indicateur de synchronisation.
- Politique de santé configurable par décalage maximal et strate maximale.
- Reconfiguration immédiate des tâches NTP après modification de
  l'infrastructure depuis Ohana-Vision.
- Configuration, CLI, service systemd, packaging et tests d'intégration dédiés.
- Plugin `mqtt.roundtrip` réalisant une connexion, un abonnement, une
  publication et la réception du message de test.
- Découverte automatique des services de type `mqtt` depuis
  `infrastructure.yaml`.
- Authentification MQTT, QoS et TLS configurables sans exposer les secrets dans
  les observations.
- Reconfiguration immédiate des tâches MQTT après modification de
  l'infrastructure depuis Ohana-Vision.
- Dépendance réseau `paho-mqtt` limitée à la couche d'observation MQTT, sans
  modification du transport MQTT interne du noyau.

## Qualité

- 1070 tests unitaires, d’intégration, HTTP et de packaging réussis.
- Construction validée des artefacts wheel et sdist 1.3.0.

---

# [1.2.1] — Découverte dynamique des services DNS

## Modifié

- Découverte automatique de tous les services de type `dns` depuis
  `infrastructure.yaml`.
- Suppression de la liste de services dupliquée dans `plugins/dns.yaml`.
- Création d'une tâche d'observation pour chaque couple service DNS / requête.
- Routage des observations par identifiant stable de service plutôt que par type.
- Reconfiguration immédiate des tâches DNS après une modification enregistrée
  depuis Ohana-Vision, sans redémarrage de l'Agent.
- Prise en charge de zéro, un ou plusieurs services DNS activés.

## Compatibilité

- La clé historique `services` de `dns.yaml` reste acceptée mais n'est plus
  utilisée, afin de ne pas invalider les installations existantes.

---

# [1.2.0] — Administration graphique — 2026-07-24

## Ajouté

- API d'administration locale, versionnée et protégée par jeton Bearer.
- Lecture et modification des paramètres DHCP, réservations et baux actifs.
- Validation de la configuration par `dnsmasq --test` avant rechargement.
- Écriture atomique et restauration automatique des fichiers DHCP en cas de rejet.
- Lecture, validation et écriture atomique de l'infrastructure.
- Synchronisation immédiate de l'architecture modifiée avec Ohana-Vision.
- Déclaration enrichie des services : implémentation, activation, criticité et métadonnées.
- Modèle Ohana-House complet avec DHCP, DNS, NTP, MQTT, Z-Wave,
  téléinformation et Home Assistant.

## Sécurité

- Écoute limitée à `127.0.0.1` par défaut.
- Authentification constante par secret partagé installé hors du dépôt.
- Chemins de fichiers et commandes système définis exclusivement par la
  configuration locale de l'Agent.
- Taille maximale des requêtes d'administration limitée à 1 Mio.

---

# [1.1.1] — Nommage Ohana cohérent

## Modifié

- Harmonisation du nom du projet, du package et des commandes avec `Ohana`.
- Préparation d'artefacts `ohana_agent` distincts de la release `v1.1.0`
  publiée avec l'ancien nom.
- Alignement du prérequis de développement documenté sur Python 3.13.

---

# [1.1.0] — Infrastructure et topologie synchronisées

## Ajouté

### Topologie déclarative

- Ajout de la topologie complète dans `config/infrastructure.yaml`.
- Déclaration des équipements, liens et layouts.
- Positionnement logique par cellules `column` / `row`.
- Conservation de la responsabilité du rendu et des coordonnées graphiques dans Ohana-Vision.
- Ajout des types d'équipements, de liens, de directions et de layouts alignés sur Vision.

### Contrat d'infrastructure vers Vision

- Ajout de `VisionInfrastructureMapper`.
- Transmission des nœuds, services, équipements, liens et layouts.
- Ajout de `HttpVisionClient.send_infrastructure()`.
- Envoi du snapshot par `PUT /api/infrastructure`.
- Versionnement explicite du contrat avec `schema_version`.

### Synchronisation persistante

- Première synchronisation obligatoire avant le démarrage des observations.
- Nouvelle tentative toutes les 10 secondes tant que Vision ne répond pas.
- Rafraîchissement du snapshot toutes les 5 minutes.
- Suspension du scheduler lorsque Vision devient indisponible.
- Reprise automatique après resynchronisation.
- Attentes interruptibles permettant un arrêt systemd propre.

### Validation

- Validation de l'unicité des équipements, liens et layouts.
- Validation des références entre nœuds, services et équipements.
- Validation des extrémités de liens.
- Validation des équipements positionnés.
- Rejet de plusieurs équipements dans une même cellule de grille.
- Activation du validateur d'infrastructure dans le bootstrap de production.

## Modifié

- Ohana-Agent devient la source de vérité de la définition d'infrastructure et de topologie.
- Les observations ne sont plus émises tant que Vision n'a pas accepté le snapshot courant.
- La configuration Vision comprend désormais les URL d'infrastructure et d'observation ainsi que les temporisations de retry et de refresh.
- Le bootstrap prépare le contrat de synchronisation sans effectuer d'appel réseau prématuré.

## Qualité

- 1000 tests unitaires et d'intégration.
- Validation Ruff.
- Validation réelle des quatre scénarios Agent ↔ Vision :
  - Vision démarrée avant Agent ;
  - Agent démarré avant Vision ;
  - perte et reprise de Vision ;
  - arrêt propre pendant la boucle de retry.

---

# [0.14.0] — Pipeline d'observation déclaratif

## Ajouté

### Infrastructure déclarative

* Ajout du chargement de `config/infrastructure.yaml`.
* Ajout d'un modèle de configuration typé (`InfrastructureConfig`).
* Ajout de `InfrastructureLoader`.
* Ajout de `InfrastructureBuilder`.
* Construction automatique du modèle métier `Infrastructure`.
* Validation de la cohérence des nœuds, services et endpoints.

### Configuration déclarative des plugins

* Ajout du fichier `config/plugins/dns.yaml`.
* Ajout de `DNSPluginConfig`.
* Ajout de `DNSConfigLoader`.
* Séparation entre configuration déclarative et configuration d'exécution.

### DNSConfigurationBuilder

* Ajout du composant `DNSConfigurationBuilder`.
* Construction automatique du `DNSConfig` à partir de :

  * `Infrastructure`
  * `DNSPluginConfig`
* Résolution automatique des services déclarés.
* Vérification du type des services.
* Vérification de la présence des endpoints.
* Génération automatique des serveurs DNS utilisés par le plugin.

### Pipeline d'exécution

Le pipeline complet est désormais :

```text
Scheduler
        │
DispatcherTaskExecutor
        │
PluginObservationDispatcher
        │
PluginObservationExecutor
        │
Plugin.execute()
        │
ObserverResult
        │
ObservationEngine
        │
ObservationPublished
        │
ObservationExportPipeline
        │
VisionObservationExporter
        │
Ohana-Vision
```

### Observation Engine

* Normalisation complète des observations.
* Publication d'événements `ObservationPublished`.
* Mise à jour automatique du runtime infrastructure.
* Export automatique des observations.

### Export Ohana-Vision

* Ajout de `VisionClient`.
* Ajout de `VisionObservationExporter`.
* Ajout de `ObservationExportPipeline`.
* Ajout de `ObservationExportHandler`.
* Sérialisation JSON standardisée des observations.

### Plugin DNS

Le plugin DNS est désormais capable de :

* charger automatiquement sa configuration ;
* résoudre les serveurs DNS depuis l'infrastructure déclarative ;
* mesurer la latence réelle des requêtes DNS ;
* produire des `ObserverResult` standardisés ;
* alimenter automatiquement le `ObservationEngine`.

Les métadonnées exportées contiennent désormais :

* hostname
* serveur DNS interrogé
* adresse IP obtenue
* erreur éventuelle

### Démonstration

Ajout d'un script de démonstration complet :

```text
scripts/demo_dns_pipeline.py
```

Le script réalise une exécution réelle :

* chargement des deux fichiers YAML ;
* résolution automatique du serveur DNS ;
* interrogation réelle du serveur DNS ;
* mise à jour du runtime ;
* génération d'une observation ;
* export vers un faux client Ohana-Vision.

Cette démonstration constitue le premier pipeline complet de bout en bout d'Ohana-Agent.

---

## Modifié

### Architecture

L'architecture est désormais entièrement orientée observations.

Les plugins ne produisent plus directement des états techniques.

Ils produisent des observations normalisées.

### Configuration DNS

Les adresses IP ne sont plus déclarées dans le plugin.

Le plugin référence désormais uniquement des identifiants de services définis dans l'infrastructure.

### Runtime

Le runtime infrastructure est automatiquement synchronisé avec les observations produites.

### Scheduler

Le Scheduler exécute désormais les plugins via le pipeline unifié d'observation.

---

## Qualité

* 851 tests unitaires et d'intégration.
* Validation Ruff.
* Typage Python.
* Architecture modulaire.
* Injection de dépendances.
* Configuration déclarative.
* Démonstration réelle de bout en bout validée.

---

# Historique

## v0.13.0

* Observation Engine.
* Infrastructure Runtime.
* Observation Export Pipeline.
* Plugin SDK unifié.
* Premier connecteur Ohana-Vision.

## v0.12.0

* Infrastructure Runtime.
* Observation Manager.
* Observation Factory.
* Observation Mapper.
* Observation Exporter.

## v0.11.0

* Plugin SDK.
* DNS Plugin.
* Capability Engine.
* Runtime Plugins.

## v0.10.0

* Scheduler.
* Dispatcher.
* EventBus.
* Runtime.

## v0.9.0

* Fondation de Shikamaru.
* Configuration.
* MQTT.
* Architecture logicielle.
* Cycle de vie de l'application.
