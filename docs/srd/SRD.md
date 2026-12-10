---
id: S-001
parent: P-001
parent_hash: 611faef43bb2a260477ec717333d5419bec4429423a610e971af7e668485e8e0
date: 2026-12-09
provenance: agent srd-2 (sonnet), gabarit references/doc-template-SRD.md et ses tool-templates, contrat C-015-srd ; assemblé par al.py (séance AL) ; corrections de l'étape 18 appliquées par Claude (séance AM, 2026-12-10)
---
# SRD (Software Requirements Document) — S-001 (étape 15)

| id | section | texte | ⮌ hérite | citation du parent | preuve |
|---|---|---|---|---|---|
| S-1 | Architecture (c4-model) | Niveau Context (C4), construit depuis le périmètre produit : une personne (moi, qui cours, persona unique), un système (livre2audio), deux voisins (le fichier PDF du livre libre de droits en entrée, le lecteur audio qui ouvre le M4B en sortie). Niveau Container : un seul conteneur, un outil en ligne de commande local qui enchaîne des étapes ; chaque étape lit et écrit des fichiers dans un dossier de travail par livre. Pas de niveau Component ni Code (aucune audience autre que moi). Choix de forme : pipeline de fichiers, pas de service ni de base de données ; les étapes sont rejouables isolément, ce qui rend la relance (F-8) peu coûteuse. | P-1, F-2, W-1 | « Persona unique (n = 1, segment-contexte : moi, qui cours) » | sourcée |
| S-2 | Architecture (c4-model) | Module licence-gate (réalise F-1). Avant toute autre étape, l'outil exige un fichier d'attestation licence.json rempli par moi : titre, motif (domaine public, ou licence autorisant l'adaptation sans CC ND, au sens du droit français), source de la vérification, date. Sans ce fichier valide, toutes les étapes suivantes refusent de s'exécuter. | F-1, W-1 | « de ne traiter que des livres libres de droits » | sourcée |
| S-3 | Architecture (c4-model) | Module extraction (réalise F-2, début). Lit le PDF, extrait par page les blocs de texte avec leurs coordonnées et la police. Si la couche de texte est absente (aucune page n'a de texte), l'étape s'arrête avec le code d'erreur 20 : scan non traité, pas d'OCR. | F-2, W-1 | « PDF sans couche de texte (scan), non traité, pas d'OCR » | sourcée |
| S-4 | Architecture (c4-model) | Module chapitres (réalise F-3). Retient uniquement les chapitres de premier niveau de la table des matières du PDF et produit la liste ordonnée des chapitres avec la page de début ; l'intitulé de repère est « Chapitre N - Titre ». Moyen supposé : les signets intégrés au PDF, pris comme reflet de la table des matières imprimée ; un écart entre les deux n'est vu à l'écoute que s'il touche le chapitre 1 ou les 3 extraits. Si le PDF n'a pas de signets exploitables : inconnu à ce stade, l'étape s'arrête avec le code d'erreur 30 (voir dette technique). | F-3 | « selon les chapitres de premier niveau de la table des matières » | supposée |
| S-5 | Architecture (c4-model) | Module filtre (réalise F-4 et F-5). Applique les règles de rules.yaml aux blocs : retire marges haut et bas (blocs répétés dans une bande de page), numéros de page, notes et appels de note, tableaux, figures, listes longues, table des matières, index, bibliographie, mentions légales, préface ou notes d'une autre personne ; garde titres de chapitres, préface et dédicace de l'auteur, citations dans le texte. Sortie : kept.json (texte gardé par chapitre) et removed.json (passage, page, règle qui a retiré). Le texte gardé n'est jamais résumé ni raccourci : le filtre ne fait que retirer des blocs entiers ou réécrire les renvois (S-6). | F-4, F-5 | « seuls les mots écrits par l'auteur soient lus » | sourcée |
| S-6 | Architecture (c4-model) | Module renvois (réalise F-6). Après le filtre, repère dans le texte gardé les renvois vers un élément retiré (motifs « voir tableau N », « figure N », « (note N) » et variantes) et les réécrit par des règles de remplacement de rules.yaml (suppression de la parenthèse, ou de la formule de renvoi) pour que la phrase ne cite plus l'élément absent. Tout renvoi repéré sans règle applicable est inscrit dans removed.json avec la mention « renvoi non réécrit ». | F-6 | « les renvois vers un élément retiré (tableau, figure, note) soient réécrits » | sourcée |
| S-7 | Architecture (c4-model) | Module liste des retirés (réalise F-7). Génère removed.md depuis removed.json : passages retirés groupés par chapitre, avec page et règle. Le fichier est écrit puis marqué en lecture seule ; l'étape de synthèse ne démarre que sur une commande explicite après que la liste a été produite, ce qui me laisse la consulter avant la synthèse. | F-7 | « voir ce qui n'a pas été gardé du livre avant l'écoute » | sourcée |
| S-8 | Architecture (c4-model) | Module relances (réalise F-8 et F-9). Un fichier state.json tient le compteur de relances et la date limite 2026-12-20. La commande de relance relit rules.yaml modifié, rejoue filtre, renvois et liste, puis incrémente le compteur et l'affiche. Au-delà de la 3e relance sans verdict « oui », ou après le 2026-12-20, la relance est refusée (code d'erreur 40) ; l'arrêt est alors ma décision. | F-8, F-9, E-3 | « m'arrêter à 3 relances au plus » | sourcée |
| S-9 | Architecture (c4-model) | Module synthèse (réalise F-2 et F-5). Découpe le texte gardé en phrases, synthétise chaque phrase en français avec un moteur local, et concatène par chapitre. Toute phrase dont la synthèse échoue est inscrite au journal au lieu d'être sautée en silence. Le journal compte les mots du texte gardé et les mots synthétisés : l'écart doit rester sous 5 % des mots gardés (tolérance de F-5) ; au-delà, l'étape s'arrête avec le code d'erreur 50. Ce compte est un garde-fou de la machine : la tolérance de F-5 reste jugée à l'écoute. | F-2, F-5, E-2 | « chaque mot du texte gardé soit lu, sans résumé ni coupe » | sourcée |
| S-10 | Architecture (c4-model) | Module empaquetage (réalise F-2 et F-3, fin). Assemble les audios de chapitre en un seul fichier M4B (AAC) avec un repère par chapitre intitulé « Chapitre N - Titre », selon chapters.json. | F-2, F-3 | « en un seul fichier M4B à chapitres » | sourcée |
| S-11 | Architecture (c4-model) | Module protocole d'écoute (réalise F-10). Prépare le chapitre 1 en entier et 3 extraits tirés au hasard (graine journalisée) de l'audio final, puis enregistre mon verdict oui ou non dans verdict.json avec la date, et ma décision de continuer ou d'arrêter. Aucune mesure automatique ne produit ni ne remplace le verdict. | F-10, E-1 | « écouter l'audio final selon le protocole fixé à l'avance (chapitre 1 en entier, puis 3 extraits tirés au hasard) » | sourcée |
| S-12 | Technology Stack (adr) | ADR-1 (décision documentée à la rédaction, non rétroactive). Contexte : forces = contrainte de coût (aucun abonnement, 10 USD, 1 semaine) et sortie M4B en voix de synthèse française ; le choix précis des outils n'est porté par aucun artefact amont, donc driver non tracé en amont pour le détail. Décision : Python 3 pour l'orchestrateur, PyMuPDF pour l'extraction (texte, coordonnées, signets), fichiers JSON et YAML comme stockage. Conséquences : positives, coût nul et pas de serveur ; négatives, dépendance à la qualité de l'extraction PyMuPDF et à la disponibilité de Python sur ma machine. | F-2, N-1 | « aucun abonnement à un service de livres audio ; budget total de 10 USD ; horizon de 1 semaine » | supposée |
| S-13 | Technology Stack (adr) | ADR-2. Contexte : voix de synthèse en français, aucun abonnement, budget 10 USD, relances jusqu'à 3 fois (chaque relance resynthétise). Décision : synthèse vocale locale hors ligne, moteur Piper avec une voix française, exécution sur ma machine. Conséquences : positives, coût marginal nul par relance, pas de limite de caractères ; négatives, la qualité de la voix est inconnue avant l'écoute et seule mon écoute peut la juger (verdict V-1), et le temps de calcul n'est pas mesuré (inconnu). | F-2, N-1, V-1 | « en voix de synthèse, en français » | supposée |
| S-14 | Technology Stack (adr) | ADR-3. Contexte : un seul fichier M4B à chapitres lisible dans un lecteur audio ordinaire. Décision : ffmpeg pour la concaténation, l'encodage AAC et l'écriture des repères de chapitre via un fichier de métadonnées ; mêmes appels pour découper les 3 extraits du protocole. Conséquences : positives, outil unique, gratuit, répandu ; négatives, la syntaxe des métadonnées de chapitre est à tester et la compatibilité des repères avec mon lecteur reste à vérifier à l'écoute. | F-2, F-3 | « en un seul fichier M4B à chapitres » | supposée |
| S-15 | Data Model (event-storming) | Dérivation par événements depuis les parcours du PRD (chaque événement ancré dans W-1 ou une story). Chronologie : LibreDisposition attestée (F-1) → PDF extrait (F-2) → Chapitres identifiés (F-3) → Passages retenus et retirés (F-4) → Renvois réécrits (F-6) → Liste des retirés produite (F-7) → Règle modifiée (F-8) → Traitement relancé (F-9) → Audio synthétisé → M4B produit → Extraits préparés → Verdict donné (F-10). Agrégats et entités : Livre (id, titre, chemin PDF) ; Attestation (motif, source, date) ; Règles (version) ; Chapitre (numéro, titre, page) ; Passage (chapitre, page, texte, statut gardé ou retiré, règle) ; Traitement (compteur de relances, date limite) ; Verdict (oui ou non, date, décision continuer ou arrêter). Stockage : un fichier JSON par agrégat dans le dossier de travail du livre. Aucun événement n'est posé sans parent PRD. | F-1, F-4, F-8, F-10, W-1 | « corriger un retrait faux en changeant la règle puis en relançant le traitement » | sourcée |
| S-16 | Data Model (event-storming) | Contraintes d'intégrité : (1) un Passage a exactement un statut, gardé ou retiré ; (2) un Passage retiré porte la règle qui l'a retiré ; (3) les numéros de Chapitre sont consécutifs à partir de 1 ; (4) compteur de relances entre 0 et 3 ; (5) un Verdict vaut oui ou non et n'existe qu'après la création du M4B ; (6) aucun Traitement n'existe sans Attestation valide ; (7) le nombre de phrases synthétisées égale le nombre de phrases gardées. | F-1, F-5, F-9, F-10 | « m'arrêter à 3 relances au plus » | sourcée |
| S-17 | API Specification (aucun) | Pas d'API réseau (aucun endpoint HTTP) : l'interface est une ligne de commande qui réalise le parcours W-1. Commandes : `attester <pdf>` (crée licence.json) ; `extraire` ; `filtrer` (filtre, renvois, liste des retirés) ; `relancer` (rejoue filtrer après changement de règle, incrémente le compteur) ; `synthetiser` ; `empaqueter` ; `ecouter` (prépare chapitre 1 et 3 extraits) ; `verdict oui` ou `verdict non` ; `etat` (affiche relances et date limite). Format des échanges : fichiers JSON et YAML du dossier de travail. | W-1, F-9 | « fournir le PDF → consulter la liste des passages retirés avant la synthèse → corriger la règle et relancer si un retrait est faux (3 relances au plus) → synthèse de l'audio M4B → écouter le chapitre 1 puis 3 extraits tirés au hasard → verdict oui ou non » | sourcée |
| S-18 | API Specification (aucun) | Codes d'erreur de la ligne de commande, un par edge case de W-1 (10, 20, 40), plus deux arrêts venus de S-4 (30) et de S-9 (50) : 10 = livre non attesté libre de droits, non traité ; 20 = PDF sans couche de texte (scan), non traité, pas d'OCR ; 30 = pas de table des matières exploitable ; 40 = plafond de 3 relances atteint ou date du 2026-12-20 dépassée, j'arrête ; 50 = écart de synthèse de 5 % ou plus des mots gardés, étape stoppée. Chaque erreur écrit un message en français nommant la cause. | W-1, F-3, F-5 | « PDF sans couche de texte (scan), non traité, pas d'OCR » | sourcée |
| S-19 | Acceptance Criteria template (gate-dor) | Modèle Given/When/Then par type de story (la DoR n'est pas définie ici : elle l'est dans le tool-template gate-dor). Type « traitement » (F-1 à F-6) : Given un PDF et une attestation, When je lance l'étape, Then la sortie attendue existe et la condition d'erreur donne le code prévu. Type « correction » (F-8, F-9) : Given un retrait faux listé, When je change la règle et relance, Then le passage n'est plus listé et le compteur a augmenté, au plus 3. Type « écoute » (F-10) : Given le M4B, When j'écoute chapitre 1 et 3 extraits, Then un verdict oui ou non existe, donné par moi. | F-5, F-8, F-10 | « écouter l'audio final selon le protocole fixé à l'avance (chapitre 1 en entier, puis 3 extraits tirés au hasard) » | supposée |
| S-20 | Technical Debt (aucun) | Dettes connues et compromis : (H) la qualité de la voix et le respect de 95 % ne se jugent qu'à l'écoute, aucune mesure automatique ; (M) règles de marges et de notes heuristiques, un livre à la mise en page atypique demandera des règles nouvelles et consommera des relances ; (M) renvois réécrits par motifs, les formulations rares restent listées « non réécrit » ; (M) livre sans signets : arrêt code 30, pas de repli ; (M) temps de synthèse et taille de fichier non mesurés (inconnu) ; (L) pas d'OCR, v1 limitée aux PDF avec couche de texte. Boy Scout : nettoyer les règles à chaque relance réussie. | F-3, F-4, F-6, F-5 | « chaque mot du texte gardé soit lu, sans résumé ni coupe » | supposée |
| S-21 | Deployment Constraints (aucun) | Environnement unique : ma machine, exécution locale, hors ligne après installation de Python, PyMuPDF, ffmpeg et du modèle de voix. Pas de serveur, pas de scaling, pas d'environnement de test distinct ; le dossier de travail par livre fait office de déploiement. Contraintes : aucun abonnement, dépense cumulée au plus 10 USD, horizon 1 semaine, arrêt au 2026-12-20. | N-1, E-3 | « aucun abonnement à un service de livres audio ; budget total de 10 USD ; horizon de 1 semaine » | sourcée |
| S-22 | Deployment Constraints (aucun) | inconnu : cibles de performance (durée de traitement), de sécurité et d'accès. Le parent n'en fournit aucune et le projet est personnel et non commercial (n = 1) ; aucune cible n'est posée en v1. | N-2 | « Cibles chiffrées de performance, de sécurité et d'accès : inconnu » | supposée |

## Choix et jointures

### S-1 — module livre2audio-cli (orchestrateur de pipeline)
Options rejetées : Application web ou service avec API HTTP (un seul utilisateur local (n = 1) ; le serveur ajoute hébergement et maintenance sans aucun critère du parent qui l'exige) ; Notebook interactif unique (le plafond de relances et le protocole d'écoute exigent un état persistant et des étapes rejouables, que des cellules non ordonnées garantissent mal)
Jointure : pré un PDF et un dossier de travail existent ; la vérification de libre disposition est faite · post un fichier M4B unique, la liste des passages retirés et le journal des relances existent dans le dossier de travail · invariant l'état du traitement vit uniquement dans les fichiers du dossier de travail ; aucune étape ne contacte un service externe payant

### S-2 — module licence-gate
Options rejetées : Détection automatique de la licence à partir des métadonnées du PDF (les métadonnées PDF sont absentes ou peu fiables et le droit français ne se juge pas par script ; je suis l'approbateur unique, une attestation explicite suffit et reste auditable)
Jointure : pré le chemin d'un PDF est fourni · post licence.json valide existe, ou l'exécution s'arrête avec le code d'erreur 10 sans rien traiter · invariant aucun traitement n'a lieu sur un livre sans attestation de libre disposition

### S-3 — module extraction
Options rejetées : OCR de secours pour les PDF scannés (explicitement hors v1 dans le parent (« pas de scan, pas d'OCR ») ; ajouterait un moteur et du temps sans critère qui le demande) ; Extraction du texte brut sans coordonnées (les marges haut et bas et les numéros de page ne se retirent de façon fiable qu'avec la position des blocs)
Jointure : pré licence.json valide ; PDF lisible · post blocks.json (blocs, page, position, police) écrit, ou arrêt code 20 si pas de couche de texte · invariant le PDF source n'est jamais modifié ; l'extraction est déterministe pour un même PDF

### S-4 — module chapitres
Options rejetées : Détection des titres par heuristique de taille de police (fragile et fausse les repères ; le parent demande les chapitres de la table des matières, donc la source structurée du PDF est préférable)
Jointure : pré blocks.json et signets du PDF disponibles · post chapters.json : liste ordonnée {numéro, titre, page de début}, un élément par chapitre de premier niveau · invariant les numéros de chapitre sont consécutifs à partir de 1 et le nombre de chapitres égale celui du premier niveau de la table des matières

### S-5 — module filtre
Options rejetées : Filtrage par un modèle de langage (coût par appel qui menace le budget de 10 USD à chaque relance, résultat non déterministe, et risque de résumé ou de coupe contraire à F-5) ; Règles codées en dur dans le programme (corriger un retrait faux (F-8) doit se faire en changeant la règle sans toucher au code ; un fichier de règles éditable le permet)
Jointure : pré blocks.json, chapters.json et rules.yaml existent · post kept.json et removed.json écrits ; chaque bloc extrait est dans exactement l'un des deux · invariant aucun bloc gardé n'est modifié ni abrégé, sauf par la réécriture de renvoi de S-6 ; la somme gardés + retirés égale les blocs extraits

### S-6 — module renvois
Options rejetées : Réécriture des phrases par un modèle de langage (coût et variance à chaque relance, risque de dériver du texte de l'auteur ; des règles de remplacement tiennent le critère d'une phrase qui ne cite plus l'élément absent)
Jointure : pré kept.json et la liste des éléments retirés existent · post kept.json mis à jour sans renvoi vers un élément retiré, ou renvois non réécrits listés dans removed.json · invariant seule la formule de renvoi change ; le reste de la phrase de l'auteur est conservé mot pour mot

### S-7 — module liste-retires
Options rejetées : Interface graphique d'édition des passages retirés (le parent exige une liste consultable et non modifiable ; l'édition directe contournerait la correction par règle (F-8))
Jointure : pré removed.json produit par le filtre · post removed.md en lecture seule existe avant toute synthèse · invariant la liste n'est jamais modifiée à la main ; elle est régénérée à chaque relance depuis removed.json

### S-8 — module relances
Options rejetées : Compteur purement manuel noté de ma main (le plafond doit être observable et tenu ; sans blocage par l'outil, la tentation de relancer encore l'emporte) ; Relance automatique en boucle jusqu'à un score de fidélité (contraire au parent : je refuse de relancer un grand nombre de fois, et aucun contrôle automatique ne fait autorité sur le verdict)
Jointure : pré state.json existe ; rules.yaml éventuellement modifié · post compteur incrémenté et affiché, filtre rejoué ; ou refus code 40 · invariant compteur ≤ 3 relances ; la date du 2026-12-20 est vérifiée avant chaque relance

### S-9 — module synthese
Options rejetées : Sauter les phrases en échec et continuer (produit des coupes silencieuses, donc des écarts invisibles par rapport à la tolérance de 95 %) ; Synthèse du livre en un seul appel (un échec tardif obligerait à tout refaire ; la reprise par phrase ou chapitre garde les relances rapides)
Jointure : pré kept.json final validé par moi après consultation de removed.md · post un fichier audio par chapitre, écart entre mots synthétisés et mots gardés sous 5 %, chaque échec listé au journal · invariant l'ordre des phrases est celui du livre ; aucune phrase gardée n'est omise sans être listée

### S-10 — module empaquetage
Options rejetées : Un fichier MP3 par chapitre (le parent exige un seul fichier M4B à chapitres)
Jointure : pré audios de chapitre complets et chapters.json · post un seul livre.m4b avec autant de repères que de chapitres de premier niveau · invariant un repère = un chapitre, intitulé « Chapitre N - Titre », dans l'ordre de la table des matières

### S-11 — module protocole-ecoute
Options rejetées : Contrôle automatique de fidélité par reconnaissance vocale faisant autorité (le parent veut un verdict donné par moi seul, sans contrôle automatique faisant autorité) ; Choisir moi-même les extraits (le tirage au hasard évite que je ne choisisse que des passages favorables)
Jointure : pré livre.m4b existe · post fichiers du chapitre 1 et de 3 extraits, graine journalisée ; ensuite verdict.json avec valeur oui ou non · invariant le protocole est fixé avant l'écoute ; le verdict est écrit par moi seul

### S-12 — module pile-orchestration
Options rejetées : Node.js avec pdf.js (extraction des coordonnées et des signets moins directe, et l'écosystème de synthèse vocale locale est plus pauvre) ; pdftotext en ligne de commande (pas d'accès simple aux signets ni aux coordonnées par bloc, nécessaires à F-3 et au retrait des marges) ; Base SQLite pour l'état (sur-ingénierie pour un livre à la fois et n = 1 ; des fichiers JSON lisibles à la main suffisent)
Jointure : pré Python 3 et les paquets installés localement · post toutes les étapes s'exécutent sans réseau payant · invariant coût cumulé en outils et services ≤ 10 USD

### S-13 — module moteur-tts
Options rejetées : API de synthèse vocale en ligne facturée au caractère (le coût d'un livre complet multiplié par jusqu'à 4 synthèses peut dépasser 10 USD et le prix exact est inconnu ici ; un compte payant frôle l'abonnement refusé) ; Abonnement à un service de livres audio (explicitement refusé (N-1) et le livre voulu est absent des catalogues) ; Synthèse vocale intégrée au système d'exploitation (qualité de voix française variable et non reproductible d'une machine à l'autre, peu adaptée à une écoute longue)
Jointure : pré modèle de voix française téléchargé une fois, licence du modèle vérifiée par moi · post audio WAV par phrase, en français · invariant aucun appel réseau ni coût à la synthèse

### S-14 — module outil-empaquetage
Options rejetées : Bibliothèque Python dédiée à l'écriture de M4B (dépendance de plus pour ce que ffmpeg fait déjà, avec un entretien incertain) ; Livrer MP3 plus fichier de playlist (ne donne pas un seul fichier M4B à chapitres)
Jointure : pré ffmpeg installé et dans le chemin · post un M4B AAC avec repères · invariant un seul binaire externe, gratuit, appelé en local

### S-15 — module modele-donnees
Options rejetées : Base relationnelle SQLite (un livre à la fois, n = 1 ; les fichiers JSON se relisent à la main et se versionnent simplement) ; Modèle de données conçu par entités avant les événements (fige des préjugés ; partir des événements des parcours évite d'inventer des entités sans parent PRD)
Jointure : pré un dossier de travail par livre · post les fichiers d'agrégats reflètent l'état de la dernière étape réussie · invariant chaque agrégat appartient à un seul livre ; l'ordre des événements est celui du parcours W-1

### S-16 — module contraintes-integrite
Options rejetées : Aucune validation, confiance aux fichiers (un schéma sans contraintes donne des données incohérentes, par exemple un retrait sans règle ou un verdict sur un livre non produit)
Jointure : pré fichiers d'agrégats chargés · post chaque étape valide les contraintes qui la concernent avant d'écrire · invariant les sept contraintes tiennent à la fin de chaque étape, sinon l'étape échoue avec son code d'erreur

### S-17 — module interface-cli
Options rejetées : API REST décrite en OpenAPI (aucun client autre que moi, sur ma machine ; un serveur local n'apporte rien au parcours) ; Une seule commande qui fait tout (le parcours exige de consulter la liste des retirés avant la synthèse et de pouvoir relancer ; des étapes séparées le permettent)
Jointure : pré commande lancée depuis le dossier de travail du livre · post code de sortie 0 en cas de succès, un code d'erreur documenté sinon · invariant chaque commande est rejouable sans corrompre l'état ; seule `relancer` incrémente le compteur

### S-18 — module codes-erreur
Options rejetées : Continuer en dégradé après une erreur (un traitement dégradé produirait un audio infidèle sans que je le sache ; l'arrêt net garde chaque edge case lisible)
Jointure : pré une étape détecte une condition d'edge case · post arrêt avec le code et le message correspondants, état précédent conservé · invariant un code d'erreur = une cause unique ; aucune erreur n'est avalée

### S-19 — module gabarit-criteres
Options rejetées : Redéfinir la DoR dans le SRD (la DoR a un propriétaire unique, la fiche gate-dor ; la dupliquer ici créerait deux définitions divergentes) ; Critères de fidélité mesurés automatiquement (la fidélité de 95 % se constate à l'écoute et le verdict reste le mien)
Jointure : pré une story du PRD avec son critère · post un critère Given/When/Then vérifiable à la main · invariant chaque critère renvoie au critère du PRD sans le contredire

### S-20 — module registre-dette
Options rejetées : Corriger toutes les dettes avant la première écoute (hors budget d'une semaine ; le verdict d'écoute sert justement à décider si cela vaut la peine)
Jointure : pré le pipeline v1 existe · post chaque compromis est listé avec sa gravité H, M ou L · invariant aucune dette n'est cachée ; chaque dette a un déclencheur de traitement, la relance ou le verdict « non »

### S-21 — module environnement-local
Options rejetées : Hébergement infonuagique pour la synthèse (coût et abonnement contraires à N-1, pour un seul livre à la fois) ; Conteneur Docker (isolation inutile pour un usage solo sur une machine ; ajoute une couche sans critère du parent)
Jointure : pré outils installés sur ma machine · post le pipeline tourne de bout en bout hors ligne · invariant dépense cumulée ≤ 10 USD, aucun abonnement souscrit

### S-22 — module sans objet (projet personnel, n = 1)
Options rejetées : Inventer des cibles de performance ou de sécurité (le parent n'en pose aucune ; les fabriquer violerait la règle d'honnêteté de la chaîne)
Jointure : pré aucune cible fournie par le parent · post section laissée « inconnu » · invariant aucune cible n'est posée tant que le PRD n'en fournit pas


## Hors V1

- Traitement d'un PDF scanné (OCR). (⮌ W-1) : v1 limitée aux PDF avec une couche de texte (« pas de scan, pas d'OCR »).
- Acheter un livre en ligne pour le transformer en audio. (⮌ O-2) : v1 limitée aux livres libres de droits (« pour l'instant »).
- Ouvrir l'outil ou les livres produits à d'autres personnes. (⮌ O-1) : Exclu tant que je n'ai pas écouté 10 livres audio de ma collection.
- Intégrer l'écoute audio à ma routine quotidienne si l'outil fonctionne. (⮌ O-3) : Ambition conditionnelle à un résultat validé, non mesurée en v1.
- Mesurer l'augmentation du nombre de livres lus par an. (⮌ P-1) : Aucun KR chiffré : métrique, baseline et cible inconnues ; non mesuré en v1.
- Releases au-delà de la release 1. (⮌ S-1) : Inconnu : aucune release datée, révision envisagée après 10 livres audio écoutés.

## Part propre au métier (epsilon_metier)

Propre au livre audio : transformer le texte d'un livre libre de droits en une écoute fidèle et agréable pendant la course, que seule l'écoute de l'audio final peut juger ; borne : usage personnel non commercial (n = 1), livres libres de droits, tant que 10 livres audio ne sont pas écoutés.

## success-metrics

- metrique: mon verdict oui ou non après l'écoute du livre
- seuil: oui

