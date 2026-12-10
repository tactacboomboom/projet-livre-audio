---
id: H-001-decisions
parent: H-001@v0
parent_hash: 0476db2fb27f89890483da6524b7a4593e8d9454d1f24eaf96a48f4ef176fe5e
date: 2026-12-09
provenance: 3 choix de l'utilisateur, 14 de Claude (séance AJ) ; en-tête complété en AK
---
# Décisions de sens (étape 5)

Provenance : **humain-AH** = mots de l'utilisateur en séance AH (`seances/AH-tour-1-livre-audio/freins-attendus.md`) ; **claude-D2/D3** = tranché par Claude sur sources (kernel AJ, séance AI), parce que l'utilisateur ne veut pas trancher le domaine du projet test ; **humain-AJ** = réponse de l'utilisateur dans cette séance.

| # | Terme (matrice) | Choix | Provenance | Preuve (autre que la phrase) |
|---|---|---|---|---|
| 1 | Transformer | Processus outillé : la personne voit les retraits avant la synthèse | claude-D3 | D3 : « montrer les retraits au juge avant la synthèse » |
| 2 | livre PDF | PDF avec une couche de texte (pas de scan, pas d'OCR) | humain-AH | « FDP texte et voix française » ; « FDP veut dire PDF oui » |
| 3 | libre de droits | Domaine public, ou licence qui autorise l'adaptation (pas de CC ND) ; droit français | claude (domaine) | limite AH : « un livre dont la licence permet l'utilisation comme on veut » |
| 4 | livre PDF libre de droits | idem 2 et 3 | humain-AH + claude | idem |
| 5 | livre audio | Voix de synthèse, pour usage personnel, un fichier M4B à chapitres | humain-AH (usage, voix) + claude (format) | « écouter pour moi » ; « voix française » ; D1 ebook2audiobook ; Apple : chapitres intégrés |
| 6 | en français | Le livre source est déjà en français, lu tel quel, sans traduction | claude (domaine) | « FDP texte et voix française » ; une traduction n'est plus le texte de l'auteur |
| 7 | lu | Voix de synthèse | humain-AH | « voix française » + D1 |
| 8 | lu en entier | Chaque mot du texte gardé est lu, sans résumé ni coupe | humain-AH | « lecture intégrale » |
| 9 | découpé en chapitres comme le livre | Chapitres de premier niveau de la table des matières, « Chapitre N - Titre », repères dans le fichier M4B | claude-D2/D3 | D3 : « chapitres d'après la table des matières » ; D2 : « Chapitre N - Titre » |
| 10 | le livre | L'édition contenue dans ce PDF | claude (domaine) | c'est le seul objet fourni |
| 11 | qui ne garde que le texte de l'auteur | Retirés : marges haut et bas, numéros de page, notes et appels de note, tableaux, figures, listes longues, table des matières, index, bibliographie, mentions légales, préface ou notes d'une autre personne. Gardés : titres de chapitres, préface et dédicace de l'auteur, citations dans le texte. Renvois vers un élément retiré : réécrits | humain-AH + claude-D2 | « ce que l'auteur à écrit dans le texte. Les marges haut et bas de pages à supprimer » ; D2 |
| 12 | ne garde que le texte de l'auteur | idem 11 | idem | idem |
| 13 | texte de l'auteur | Les mots écrits par l'auteur, en français, dans cette édition ; ses propres notes sont retirées (D2) | humain-AH + claude-D2 | idem 11 |
| 14 | je vois ce qui a été retiré | Une liste des passages retirés, en lecture seule ; un retrait faux se corrige en changeant la règle, puis on relance | humain-AJ | réponse « Voir seulement » |
| 15 | avant l'écoute | Avant la synthèse de l'audio | claude-D3 | D3 : « avant la synthèse » |
| 16 | c'est moi qui juge le résultat | L'utilisateur juge l'audio final en l'écoutant ; aucun contrôle automatique ne fait autorité | humain-AJ + humain-AH | réponse « L'audio final » ; « bah oui c'est moi le juge. » |
| 17 | le résultat | L'audio final (les retraits sont vus, pas jugés à part) | humain-AJ | réponse « L'audio final » |

Note : le choix 11 retire la préface écrite par une autre personne ; la séance AI prévoyait de la lire en annonçant son auteur (règle Google). Les mots « ne garde que le texte de l'auteur » l'emportent.
