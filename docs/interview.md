---
id: INT-H-001
parent: H-001@v1
parent_hash: 6b6fa0ab60ba00baef8abd5b7fa8e7af148cf70ae5b8a70e2b5685e6f372274f
date: 2026-12-09
provenance: questions agents q01-q04 (sonnet) ; réponses brutes de l'utilisateur ; restitution agent restitution-2 (sonnet) ; marquage de l'utilisateur ; assemblé par al.py (séance AL)
---
# Interview de l'horizon H-001 (étape 11)

Minuteur : 30 min ; écoulé 32 min à la réponse INT-4 (temps de réponse compris). INT-5 et INT-6 : correction et réponses aux tensions données par l'utilisateur après la restitution 1.

## Questions et réponses brutes

### INT-1 (contexte)
Q : Qu'est-ce qui t'a donné l'idée de ce projet, et quelle situation concrète vit derrière ton besoin de transformer des livres en audio ?

Réponse brute :
````text
Q1 Je cours souvent, et c'est un moment où je peux écouter des livres audios. Je n'ai ni envie de payer un abonnement à un service. Et les livres que je veux écouter sont souvent absent de leur catalogue. Alors je voulais transformer ma liste de livres à lire en audiobook. Pour ma propre utilisation. Pas commerciale. Et si il faut pour cela que j'achète le livre en ligne, alors à l'avenir, Si le produit est fonctionnel, alors je vais pouvoir faire entrer dans ma routine quotidienne des lecteure par audio et augmenter de ce fait ma collection de livre lu par an.
````

### INT-2 (utilisateurs)
Q : Qui d'autre que toi pourrait être amené à utiliser cet outil ou à écouter les livres audio qu'il produit, et comment cela se passerait-il ?

Réponse brute :
````text
Q2 Pour l'instant personne. Tant que je n'ai pas lu au moins 10 livres en audio de ma collection.
````

### INT-3 (limites)
Q : Quelles limites te fixes-tu pour ce projet, ce que l'outil ne doit pas faire ou ce que tu refuses d'y mettre ?

Réponse brute :
````text
Q3 - Que ce soit parfait genre vendable sans plaintes de clients pour remboursement. Je fais ce projet pour moi-même. Donc si en écoutant un livre audio il y a des bugs ou des écarts je m'en fiche.
````

### INT-4 (relance) — retirée par l'utilisateur, remplacée par INT-5
Q : Une fois ce seuil de dix livres écoutés atteint, qu'est-ce qui pourrait changer pour ce projet et pour les personnes autour de toi ?

Réponse brute :
````text
Q4 rien. Je m'en fou de ce projet. Je veux construire le système qui permet de faire passer une intention dans le réel par allé retour. En collaboration entre un humain et une IA. En remplaçant l'altérité d'une équipe humaine par des contrôles. Et en utilisant scrum pour faire avancer le projet vers l'horizon. Le reste pour l'instant c'est un détail
````

### INT-5 (correction de INT-4 par l'utilisateur)
Q : Une fois ce seuil de dix livres écoutés atteint, qu'est-ce qui pourrait changer pour ce projet et pour les personnes autour de toi ?

Réponse brute :
````text
Attends, désolé, j'avais pas capté que on parlait du projet alors j'ai parlé du squelette. En vrai on peut supprimer la dernière question par cette réponse : "Une fois ce seuil de dix livres écoutés atteint, qu'est-ce qui pourrait changer pour ce projet et pour les personnes autour de toi ?" Ce qui peut changer c'est ma façon d'apprendre. J'utilise aujourd'hui beaucoup l'IA pour me former. Et je me rends compte que cela implique des problèmes de sources et de complaisance. Alors que écouter un livre d'un auteur qui à fait ses preuves comme le manuel Scrum Guide est plus véridique que d'apprendre scrum avec l'IA.
````

### INT-6 (réponse aux tensions CT-6, CT-13, CT-15 à CT-20 de la restitution 1)
Q : Tensions signalées par la restitution 1 : CT-6 (acheter le livre / libre de droits), CT-13 (bugs indifférents / chaque mot lu), CT-15 (projet indifférent / besoin concret), CT-18 (contrôles / aucun contrôle automatique ne fait autorité).

Réponse brute :
````text
Pour le reste des tenstions : 6 Pour l'instant tu as raison je vais utiliser uniquement des livre lbre de droits comme le scrum guide. 13 chaque mot lu, mais je ne vais pas faire 100 tours pour que ça fonctionne. Si 95 % du livre est lu ça me va. 15 Non j'ai corrigé ma réponse. De 15 à 20 c'est plus d'actualité car ma réponse à tout fait changer donc met à jour.
````

Non posée : « Quand tu parles d'horizon pour ce projet, à quoi ressemble-t-il concrètement pour toi ? » (minuteur de 30 min écoulé (32 min)).

## Contraintes restituées (agent restitution-2) et marquage de l'utilisateur

| id | contrainte | source | marquage |
|---|---|---|---|
| CT-1 | Tu écoutes les livres audio pendant que tu cours. | INT-1 | oui (« Tout oui ») |
| CT-2 | Tu refuses de payer un abonnement à un service de livres audio. | INT-1 | oui (« Tout oui ») |
| CT-3 | Les livres que tu veux écouter sont souvent absents des catalogues des services existants. | INT-1 | oui, nuancé : « pas obligé car mon usage est personnel […] la plus part n'y sont pas » |
| CT-4 | Tu veux transformer ta liste de livres à lire en livres audio. | INT-1 | oui (« Tout oui ») |
| CT-5 | L'usage est strictement personnel et non commercial. | INT-1 | oui (« Tout oui ») |
| CT-6 | Tu veux, si l'outil fonctionne, intégrer l'écoute de livres audio à ta routine quotidienne. | INT-1 | oui (« Tout oui ») |
| CT-7 | Tu veux augmenter le nombre de livres que tu lis par an. | INT-1 | oui (« Tout oui ») |
| CT-8 | Pour l'instant, tu n'utilises que des livres libres de droits (comme le Scrum Guide). | INT-6 | oui (« Tout oui ») |
| CT-9 | Pour l'instant, tu es la seule personne à utiliser l'outil et à écouter les livres produits. | INT-2 | oui (« Tout oui ») |
| CT-10 | Cette situation dure tant que tu n'as pas écouté au moins 10 livres audio de ta collection. | INT-2 | oui (« Tout oui ») |
| CT-11 | Tu refuses que l'outil doive produire un résultat parfait, vendable, sans plaintes de clients. | INT-3 | oui (« Tout oui ») |
| CT-12 | Tu fais ce projet pour toi-même. | INT-3 | oui (« Tout oui ») |
| CT-13 | Des bugs ou des écarts dans un livre audio ne te dérangent pas. | INT-3 | oui : « tant que c'est moins de 5 % du total du texte » |
| CT-14 | Tu acceptes qu'un livre soit lu à 95 % seulement, au lieu de chaque mot du texte gardé. | INT-6 | oui : « un seul de confiance de 95% oui » |
| CT-15 | Tu refuses de relancer le traitement un très grand nombre de fois pour que ça fonctionne. | INT-6 | oui (« Tout oui ») |
| CT-16 | Une fois les dix livres écoutés, ce qui peut changer est ta façon d'apprendre. | INT-5 | oui (« Tout oui ») |
| CT-17 | Tu utilises aujourd'hui beaucoup l'IA pour te former. | INT-5 | oui (« Tout oui ») |
| CT-18 | Tu veux apprendre en écoutant des livres d'auteurs qui ont fait leurs preuves plutôt qu'avec l'IA, que tu juges moins fiable (sources, complaisance). | INT-5 | oui (« Tout oui ») |
| CT-19 | Les tensions 15 à 20 de la restitution 1 ne sont plus d'actualité et doivent être mises à jour. | INT-6 | oui (« Tout oui ») — consigne de mise à jour, pas une contrainte du projet |

Marquage brut :
````text
13 oui tant que c'est moins de 5 % du total du texte. 14 un seul de confiance de 95% oui. Tout oui sauf 3 pas obligé car mon usage est personnel. Mais fondamentalement les livres que je veux ne sont pas les bestseller des catalogues des GAFAM. Donc il se peut qu'il y ait une partie de mes livres qui y sont. Mais la plus part n'y sont pas.
````

## Contrôles

| question | un seul « ? » | souffle (juge neuf) | plusieurs questions (juge neuf) |
|---|---|---|---|
| INT-1 | oui | non  | oui Qu'est-ce qui t'a donné l'idée de ce projet, et quelle situation concrète vit derrière ton besoin de transformer des livres en audio ? |
| INT-2 | oui | non  | oui Qui d'autre que toi pourrait être amené à utiliser cet outil ou à écouter les livres audio qu'il produit, et comment cela se passerait-il ? |
| INT-3 | oui | non  | oui ce que l'outil ne doit pas faire ou ce que tu refuses d'y mettre |
| INT-4 | oui | oui Une fois ce seuil de dix livres écoutés atteint | oui qu'est-ce qui pourrait changer pour ce projet et pour les personnes autour de toi ? |
