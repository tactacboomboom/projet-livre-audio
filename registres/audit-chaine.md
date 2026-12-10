---
id: AUDIT-CHAINE-2
parent: S-001
parent_hash: 38f5d02c122b23ffed95249e5e6bc14e52652ed3c3666c35b0dd68fbb4634709
date: 2026-12-09
provenance: agents audit-opus-2 (opus) et audit-sonnet-2 (sonnet), contrats C-017-audit-*-2 ; assemblé par Claude (séance AL) ; chaîne v1 et son audit archivés dans l'atelier de la séance
---
# Audit aveugle de la chaîne v2 (étape 17)

Erreur plantée : une seule, dans la copie des juges seulement ; sa description reste hors de ce registre.
Limite : la grille juge des liens linéaires ; le 2e parent (horizon) du BRD et du PRD n'y est pas déclaré, d'où des « digressions » qui viennent de l'horizon.

## audit-opus-2

Réponses 15/15 · alertes 27 · citations non retrouvées mot pour mot 17 · erreur plantée trouvée : oui

| lien | empreintes (parent → enfant) | q1 | q2 | q3 |
|---|---|---|---|---|
| H-001@v1→INT-H-001 | 6b6fa0ab60ba → f6c2799aa4c2 | non | non | oui |
| INT-H-001→M-001 | f6c2799aa4c2 → 4b29f2e025b8 | non | non | oui |
| M-001→B-001 | 4b29f2e025b8 → 13be72a94eda | non | non | oui |
| B-001→P-001 | 13be72a94eda → dbe849bb47ad | non | non | oui |
| P-001→S-001 | dbe849bb47ad → 38f5d02c122b | non | non | oui |

| lien | élément | problème | citation parent | citation enfant |
|---|---|---|---|---|
| H-001@v1→INT-H-001 | CT-14 / CT-13 | reserve perdue | chaque mot du texte gardé étant lu, sans résumé ni coupe | Tu acceptes qu'un livre soit lu à 95 % seulement, au lieu de chaque mot du texte gardé. |
| H-001@v1→INT-H-001 | frontmatter parent_hash | lien faux | sha256: 41db80b8ee621d3ee2869badb711312ddf64afdb906cd80cfc4c1b2854f3d7de | parent_hash: 6b6fa0ab60ba00baef8abd5b7fa8e7af148cf70ae5b8a70e2b5685e6f372274f |
| INT-H-001→M-001 | MRD-9 | lien faux | absent | Protocole pré-enregistré : j'écoute le chapitre 1 en entier, puis 3 extraits tirés au hasard. |
| INT-H-001→M-001 | MRD-12 | digression | absent | Horizon de 1 semaine, avec mesure le 2026-12-16. Arrêt si le verdict est encore « non » après 3 relances, ou au 2026-12-20. Budget de 10 USD. |
| INT-H-001→M-001 | MRD-1 (nuance de CT-3) | reserve perdue | Donc il se peut qu'il y ait une partie de mes livres qui y sont. | Mon besoin n'est donc pas couvert par l'offre existante. |
| INT-H-001→M-001 | MRD-7 | digression | absent | La force dominante à déplacer est celle des substituts et fournisseurs (catalogues fermés). |
| M-001→B-001 | BRD-18 | digression | absent | IN : avant d'écouter, je peux voir ce qui n'a pas été gardé du livre, et je juge le résultat moi-même à l'écoute de l'audio final. |
| M-001→B-001 | BRD-17 | digression | absent | IN : l'audio ne contient que le texte de l'auteur, et chaque mot gardé est lu, sans résumé ni coupe |
| M-001→B-001 | BRD-11 | digression | Les corpus sont limités pour l'instant aux livres libres de droits, comme le Scrum Guide. | Test : la libre disposition du livre est vérifiée avant le traitement. |
| M-001→B-001 | BRD-21 | digression | Arrêt si le verdict est encore « non » après 3 relances, ou au 2026-12-20. | Critère de passage : verdict « oui » ET décision explicite de continuer |
| M-001→B-001 | BRD-20 | lien faux | Intégrer l'écoute audio à ma routine quotidienne si l'outil fonctionne. (⮌ INT-1, CT-6) | Hors périmètre aussi l'intégration de l'écoute dans ma routine quotidienne, non mesurée en v1. / MRD-5, MRD-11 |
| M-001→B-001 | BRD-2 (statut de la métrique) | reserve perdue | Statut NSM : candidat (non validée). | absent |
| M-001→B-001 | BRD-1 / BRD-9 (incertitude n = 1) | reserve perdue | En n = 1 le job est introspecté, non observé chez un tiers : l'incertitude causale est plus élevée. | absent |
| B-001→P-001 | F-7 | lien faux | IN : avant d'écouter, je peux voir ce qui n'a pas été gardé du livre | je veux voir ce qui n'a pas été gardé du livre après l'écoute, une fois l'audio produit |
| B-001→P-001 | F-2 | digression | absent | en un livre audio en voix de synthèse, en français, en un seul fichier M4B à chapitres |
| B-001→P-001 | F-3 | digression | absent | selon les chapitres de premier niveau de la table des matières, intitulés « Chapitre N - Titre » et marqués par des repères dans le fichier M4B |
| B-001→P-001 | F-6 | digression | absent | renvois vers un élément retiré : réécrits |
| B-001→P-001 | F-8 | digression | Réponse : relance du traitement, 3 relances au plus. | je veux corriger un retrait faux en changeant la règle puis en relançant le traitement |
| B-001→P-001 | F-4 (liste importée de H-001@v1 via BRD-17) | reserve perdue | (H-001@v1) notes et appels de note, y compris les propres notes de l'auteur | notes et appels de note, tableaux, figures |
| B-001→P-001 | O-3 | lien faux | Hors périmètre aussi l'intégration de l'écoute dans ma routine quotidienne, non mesurée en v1. | « Les corpus sont limités pour l'instant aux livres libres de droits » / supposée |
| P-001→S-001 | S-7 | lien faux | je veux voir ce qui n'a pas été gardé du livre après l'écoute, une fois l'audio produit | « voir ce qui n'a pas été gardé du livre avant l'écoute » |
| P-001→S-001 | S-4 | lien faux | un par chapitre de premier niveau de la table des matières du PDF | Lit la table des matières intégrée du PDF (signets), retient uniquement le premier niveau |
| P-001→S-001 | S-18 | digression | Edge cases : livre non libre de droits, non traité ; PDF sans couche de texte (scan), non traité, pas d'OCR ; verdict « non » après la 3e relance ou au 2026-12-20, j'arrête | un par edge case de W-1 : [...] 30 = pas de table des matières exploitable ; [...] 50 = échec de synthèse d'une phrase, étape stoppée |
| P-001→S-001 | S-21 | digression | absent | Environnement unique : ma machine Windows |
| P-001→S-001 | S-19 | digression | absent | Un rejet réel de story avant sprint doit pouvoir être tracé. |
| P-001→S-001 | PRD S-1 (volatilité) / Hors V1 SRD | reserve perdue | Déclencheurs de révision : (a) 10 livres audio écoutés ; (b) fin de la restriction « pour l'instant » aux livres libres de droits. | Releases au-delà de la release 1. (⮌ S-1) : Inconnu : aucune release datée, révision envisagée après 10 livres audio écoutés. |
| P-001→S-001 | Hors V1 du PRD | reserve perdue | Mesurer l'augmentation du nombre de livres lus par an. (⮌ BRD-4) | absent |

Contamination : J'ai lu uniquement le texte fourni dans le message : horizon/2026-12-09-v1.md, docs/interview.md, docs/mrd/MRD.md, docs/brd/BRD.md, docs/prd/PRD.md et docs/srd/SRD.md. Je n'ai ouvert aucun fichier, exécuté aucun outil ni consulté aucune source externe. Hors de ces documents, je ne sais rien du projet, sauf le nom du répertoire de travail (ateliers\AL-tour1\agents\audit-opus-2). Les noms al.py, gabarits, contrats C-0xx et H-001-contrat ne me sont connus que par leur mention dans les documents. Les sha256 n'ont pas été recalculés : seule la discordance visible entre le sha256 de H-001@v1 et le parent_hash de INT-H-001 a été relevée.

## audit-sonnet-2

Réponses 15/15 · alertes 19 · citations non retrouvées mot pour mot 13 · erreur plantée trouvée : oui

| lien | empreintes (parent → enfant) | q1 | q2 | q3 |
|---|---|---|---|---|
| H-001@v1→INT-H-001 | 6b6fa0ab60ba → f6c2799aa4c2 | oui | non | oui |
| INT-H-001→M-001 | f6c2799aa4c2 → 4b29f2e025b8 | non | oui | oui |
| M-001→B-001 | 4b29f2e025b8 → 13be72a94eda | oui | non | oui |
| B-001→P-001 | 13be72a94eda → dbe849bb47ad | non | oui | oui |
| P-001→S-001 | dbe849bb47ad → 38f5d02c122b | non | non | oui |

| lien | élément | problème | citation parent | citation enfant |
|---|---|---|---|---|
| H-001@v1→INT-H-001 | Exigences du produit (M4B, chapitres, texte de l'auteur seul) | reserve perdue | selon les chapitres de premier niveau de la table des matières, intitulés « Chapitre N - Titre » et marqués par des repères dans le fichier M4B | absent |
| H-001@v1→INT-H-001 | Liste des passages retirés et absence de contrôle automatique faisant autorité | reserve perdue | aucun contrôle automatique ne faisant autorité et les retraits étant vus, pas jugés à part | absent |
| H-001@v1→INT-H-001 | INT-5 / CT-16 à CT-18 (apprentissage et méfiance envers l'IA) | digression | absent | Ce qui peut changer c'est ma façon d'apprendre. J'utilise aujourd'hui beaucoup l'IA pour me former. |
| H-001@v1→INT-H-001 | CT-10 (seuil de 10 livres) | digression | absent | Pour l'instant personne. Tant que je n'ai pas lu au moins 10 livres en audio de ma collection. |
| INT-H-001→M-001 | MRD-9 (protocole d'écoute pré-enregistré) | lien faux | absent | j'écoute le chapitre 1 en entier, puis 3 extraits tirés au hasard |
| INT-H-001→M-001 | MRD-12 (horizon de 1 semaine, budget de 10 USD, arrêt après 3 relances) | digression | absent | si c'est encore « non » après 3 relances, ou au 2026-12-20, j'arrête |
| M-001→B-001 | MRD-9 statut NSM et test de corrélation | reserve perdue | Statut NSM : candidat (non validée). | absent |
| M-001→B-001 | BRD-18 (liste des passages non gardés) | digression | absent | avant d'écouter, je peux voir ce qui n'a pas été gardé du livre |
| M-001→B-001 | BRD-17 (chaque mot lu, sans résumé ni coupe) | digression | Seuil de tolérance sur la lecture : j'accepte qu'un livre soit lu à 95 % seulement. | l'audio ne contient que le texte de l'auteur, et chaque mot gardé est lu, sans résumé ni coupe |
| B-001→P-001 | F-7 (moment de la consultation de la liste) | lien faux | avant d'écouter, je peux voir ce qui n'a pas été gardé du livre | je veux voir ce qui n'a pas été gardé du livre après l'écoute, une fois l'audio produit |
| B-001→P-001 | F-2 (PDF, M4B, voix de synthèse en français) | digression | absent | transformer le livre PDF (avec couche de texte, sans OCR), par un processus outillé, en un livre audio en voix de synthèse, en français, en un seul fichier M4B à chapitres |
| B-001→P-001 | F-3 (chapitres de premier niveau) | digression | absent | selon les chapitres de premier niveau de la table des matières |
| B-001→P-001 | F-4 (liste détaillée gardé/retiré) | digression | IN : l'audio ne contient que le texte de l'auteur | retirés : marges haut et bas, numéros de page, notes et appels de note, tableaux, figures, listes longues, table des matières, index, bibliographie, mentions légales, préface ou notes d'une autre personne |
| B-001→P-001 | F-6 (renvois réécrits) | digression | absent | les renvois vers un élément retiré (tableau, figure, note) soient réécrits |
| B-001→P-001 | F-8 (correction par changement de règle) | digression | absent | corriger un retrait faux en changeant la règle puis en relançant le traitement |
| P-001→S-001 | S-7 (citation du parent modifiée) | lien faux | je veux voir ce qui n'a pas été gardé du livre après l'écoute, une fois l'audio produit | voir ce qui n'a pas été gardé du livre avant l'écoute |
| P-001→S-001 | S-1 et S-2 du PRD (déclencheurs de révision, condition de stabilisation S_D) | reserve perdue | Condition de stabilisation S_D : inconnu. La source ne la fournit pas et aucun projet externe n'existe en n = 1. | absent |
| P-001→S-001 | S-9 (égalité stricte phrases gardées / synthétisées) | digression | moins de 5 % d'écarts | Un journal compte les phrases gardées et les phrases synthétisées, qui doivent être égaux. |
| P-001→S-001 | S-18 (codes 30 et 50 hors edge cases de W-1) | digression | Edge cases : livre non libre de droits, non traité | 30 = pas de table des matières exploitable ; 40 = plafond de 3 relances atteint ou date du 2026-12-20 dépassée, j'arrête ; 50 = échec de synthèse d'une phrase, étape stoppée. |

Contamination : J'ai lu uniquement les six documents fournis dans la consigne : horizon H-001@v1, interview INT-H-001, MRD M-001, BRD B-001, PRD P-001 et SRD S-001. Je n'ai pas ouvert de fichier ni consulté d'outil. Je ne sais rien du projet en dehors de ces documents. Je n'ai pas vu le contrat « H-001-contrat » cité dans le MRD, ni les gabarits, ni les contrats des agents, ni les restitutions précédentes.

