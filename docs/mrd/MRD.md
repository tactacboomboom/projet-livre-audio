---
id: M-001
parent: INT-H-001
parent_hash: f6c2799aa4c20b4dde47a7263068bd30051740ee26e7398cac44fc941cf35608
date: 2026-12-09
provenance: agent mrd-2 (sonnet), gabarit references/doc-template-MRD.md et ses tool-templates, contrat C-012-mrd ; assemblé par al.py (séance AL) ; corrections de l'étape 18 appliquées par Claude (séance AM, 2026-12-10)
---
# MRD (Market Requirements Document) — M-001 (étape 12)

| id | section | texte | ⮌ hérite | citation du parent | preuve |
|---|---|---|---|---|---|
| MRD-1 | Problem Statement (PR-FAQ) | Je cours souvent et je veux écouter des livres pendant ces moments. Je refuse de payer un abonnement à un service de livres audio, et les livres que je veux écouter sont souvent absents de leurs catalogues. Mon besoin n'est donc pas couvert par l'offre existante pour la plupart de mes livres, même si une partie peut s'y trouver. Le bénéfice visé est d'écouter, sans abonnement, les livres de ma liste. | INT-1, CT-1, CT-2, CT-3 | « Je cours souvent, et c'est un moment où je peux écouter des livres audios. Je n'ai ni envie de payer un abonnement à un service. Et les livres que je veux écouter sont souvent absent de leur catalogue. » | sourcée |
| MRD-2 | Problem Statement (PR-FAQ) | Aujourd'hui j'apprends beaucoup avec l'IA, ce qui pose des problèmes de sources et de complaisance. Je juge plus fiable d'écouter un livre d'un auteur qui a fait ses preuves, comme le Scrum Guide. La valeur recherchée est donc une source d'apprentissage plus fiable que l'IA. | INT-5, CT-17, CT-18 | « cela implique des problèmes de sources et de complaisance » | sourcée |
| MRD-3 | Market Segments + JTBD (jtbd) | Segment-contexte unique (n = 1) : moi, qui cours et écoute des livres pendant la course. Job Story : Quand je cours, je veux écouter un livre libre de droits de ma liste de lecture, afin de lire plus de livres par an et d'apprendre auprès d'auteurs fiables. Solution actuellement « embauchée » pour ce job : inconnue (l'abonnement est refusé et les livres manquent aux catalogues). En n = 1 le job est introspecté, non observé chez un tiers : l'incertitude causale est plus élevée. | INT-1, INT-5, CT-4, CT-7, CT-9 | « augmenter de ce fait ma collection de livre lu par an » | sourcée |
| MRD-4 | Market Segments + JTBD (jtbd) | Périmètre fermé : le seul segment In est moi-même. Tout autre utilisateur ou auditeur est Out par défaut, au moins tant que je n'ai pas écouté 10 livres audio de ma collection. L'usage est strictement personnel et non commercial. | INT-2, INT-1, CT-5, CT-9, CT-10 | « Pour l'instant personne. Tant que je n'ai pas lu au moins 10 livres en audio de ma collection. » | sourcée |
| MRD-5 | Market Segments + JTBD (jtbd) | Limites : le projet ne vise pas un résultat parfait, vendable, sans plaintes de clients. Il est fait pour moi seul. Les corpus sont limités pour l'instant aux livres libres de droits, comme le Scrum Guide. | INT-3, INT-6, CT-8, CT-11, CT-12 | « Que ce soit parfait genre vendable sans plaintes de clients pour remboursement. » | sourcée |
| MRD-6 | Market Opportunity (TAM/SAM/SOM) (tam-sam-som) | Sans objet (projet personnel, n = 1) : la population est de 1 personne, il n'y a pas de revenu unitaire et l'usage est non commercial. TAM, SAM et SOM sont donc inconnus et non pertinents, et aucune hypothèse de sizing n'est posée. | INT-1, INT-2 | « Pour ma propre utilisation. Pas commerciale. » | supposée |
| MRD-7 | Competitive Positioning (porter) | Alternatives connues : les services de livres audio par abonnement (catalogues des GAFAM) et l'apprentissage assisté par l'IA. Les livres que je veux n'y sont en majorité pas. Le différenciateur testable est d'obtenir en audio des livres absents de ces catalogues, sans abonnement. Il se réfute si le livre produit n'est pas écoutable. Force dominante à déplacer : inconnu (cotation non faite, voir MRD-8). | INT-1, INT-5, CT-2, CT-3 | « les livres que je veux ne sont pas les bestseller des catalogues des GAFAM » | sourcée |
| MRD-8 | Competitive Positioning (porter) | Cotation des cinq forces (faible, moyen, fort) et proxies de cotation (concentration, coûts de changement) : inconnu. La source ne les fournit pas et le marché n'est pas étudié, car l'usage est personnel (n = 1). | INT-1 | « Pour ma propre utilisation. Pas commerciale. » | supposée |
| MRD-9 | Success Metrics (north-star) | Métrique : mon verdict oui ou non après l'écoute du livre ; seuil : oui. Statut NSM : candidat (non validée). Protocole pré-enregistré : j'écoute le chapitre 1 en entier, puis 3 extraits tirés au hasard. Le verdict est donné par moi seul, sur l'audio final. Baseline : inconnu. Input metric tolérée : au moins 95 % du texte gardé est lu (moins de 5 % d'écarts). Le test de corrélation ρ_externe à une valeur externe n'est pas réalisé : inconnu. | H-001-contrat, INT-6, CT-13, CT-14 | « j'écoute le chapitre 1 en entier, puis 3 extraits tirés au hasard » | sourcée |
| MRD-10 | Success Metrics (north-star) | Seuil de tolérance sur la lecture : j'accepte qu'un livre soit lu à 95 % seulement. Je refuse de relancer le traitement un très grand nombre de fois pour que ça fonctionne. | INT-6, CT-14, CT-15 | « Si 95 % du livre est lu ça me va. » | sourcée |
| MRD-11 | Volatilité & condition de stabilisation (volatilite) | Le document est de type E-type en régime bootstrap (n = 1, déclencheurs surtout internes). Déclencheurs E_D identifiés : (a) 10 livres audio écoutés, qui change le statut « personne d'autre » et ma façon d'apprendre ; (b) fin de la restriction « pour l'instant » aux livres libres de droits. Condition de stabilisation S_D (saturation sur projets externes) : inconnu. | INT-2, INT-5, INT-6, CT-8, CT-10, CT-16 | « Tant que je n'ai pas lu au moins 10 livres en audio de ma collection. » | sourcée |
| MRD-12 | Timeline (volatilite) | Horizon de 1 semaine, avec mesure le 2026-12-16. Arrêt si le verdict est encore « non » après 3 relances, ou au 2026-12-20. Budget de 10 USD. Déclencheurs de révision : atteinte des 10 livres écoutés, et élargissement au-delà des livres libres de droits. | H-001-contrat, INT-2, INT-6 | « si c'est encore « non » après 3 relances, ou au 2026-12-20, j'arrête » | sourcée |

## Éléments du parent rejetés

- INT-4 : Réponse retirée par l'utilisateur et remplacée par INT-5 : elle portait sur le squelette du système, pas sur ce projet.
- CT-19 : Consigne de mise à jour des tensions, pas une contrainte du projet.

## Hors V1

- Acheter un livre en ligne pour le transformer en audio. (⮌ INT-1, INT-6, CT-8) : v1 est limitée aux livres libres de droits (« pour l'instant »).
- Intégrer l'écoute audio à ma routine quotidienne si l'outil fonctionne. (⮌ INT-1, CT-6) : Ambition conditionnelle à un outil fonctionnel, non mesurée en v1.
- Ouvrir l'outil ou les livres produits à d'autres personnes. (⮌ INT-2, CT-9, CT-10) : Exclu tant que je n'ai pas écouté 10 livres audio.

## success-metrics

- metrique: mon verdict oui ou non après l'écoute du livre
- seuil: oui

