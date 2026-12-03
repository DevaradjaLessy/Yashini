# Le cahier de Yashini

L1 Sciences pour la Santé · Université de La Réunion

**Site interactif : https://devaradjalessy.github.io/Yashini/**

La page d'accueil est un cahier général qui range les cours par matière. Cinq matières y sont rangées :

- **Physiologie** (UE1 – RA1, Grandes fonctions physiologiques) : les fiches des trois cours, reprises notion par notion, avec des exercices corrigés.
- **Chimie** (UE3 – RA1, Chimie pour le vivant) : 6 chapitres, de l'atome aux biomolécules, expliqués simplement sans rien supprimer ni changer les mots scientifiques ; TD et CC corrigés, QCM sur 3 niveaux.
- **Mesures et modélisation** (UE3 – RA2) : optique géométrique, lentilles, œil et instruments, numérisation et imagerie ; tous les TD corrigés pas à pas.
- **SAé « Alerte à l'ypérite : l'enquête des 47 »** : le cours court de la SAé (scénario, mécanisme, symptômes, prise de sang J0/J4, pH, test t apparié, rapport), seulement l'essentiel, avec QCM.
- **Biologie cellulaire** (UE2 – RA1) : ordres de grandeur et cellule, système endomembranaire, mitochondries et peroxysomes, imagerie en fluorescence ; 35 schémas redessinés d'après les diapos, tous les quiz des diapos corrigés, QCM jusqu'au niveau type examen.

| | |
|---|---|
| Cours 1 | Introduction à la physiologie et à l'homéostasie |
| Cours 2 | Le système nerveux : anatomie et fonctions |
| Cours 3 | La fonction locomotrice : os, articulations, muscles, commande nerveuse |
| Synthèse | Les liens entre les cours, les pièges, les mnémos, l'examen blanc |

En tout : 64 schémas, 313 mots au lexique, 114 QCM, 32 Vrai/Faux et 47 questions courtes, tous corrigés.

## Nouveaux cours par mail

Chaque soir, une tâche planifiée regarde si Yashini a envoyé un mail contenant **`#cahier`**. Si oui, elle crée le cours à partir des pièces jointes en suivant les consignes du mail, le publie sur le site et répond à Yashini avec le lien. Les règles suivies sont écrites dans `CLAUDE.md`.

## Les fichiers

- `index.html` : le cahier général, la page d'accueil du site. Le mode d'emploi pour ajouter un cours est écrit en commentaire dans ce fichier.
- `cahier.css`, `cahier.js`, `dessins/` : le style, les petites attentions (prochaine étape, post-it) et les illustrations du cahier.
- `nouveau-cours.html`, `envoi.js` : la page pour envoyer les documents d'un nouveau cours. Le service d'envoi se branche dans l'attribut `action` du formulaire.
- `recherche.js`, `recherche.css`, `recherche.json` : la loupe de recherche, présente sur toutes les pages. L'index se régénère avec `python _tools/make_recherche.py`.
- `chimie.html`, `chimie1.html` à `chimie6.html` : la chimie (accueil et 6 chapitres).
- `mesure.html`, `mesure1.html` à `mesure3.html` : Mesures et modélisation (accueil et 3 cours).
- `sae.html` : le cours de la SAé.
- `bio.html`, `bio1.html` à `bio4.html` : la biologie cellulaire (accueil et 4 cours).
- `_sources/*.txt`, `_tools/make_cours.py`, `matiere.css` : les pages de chimie, de mesures, de la SAé et de biologie cellulaire sont écrites dans `_sources/` avec quelques conventions simples (expliquées en tête de `make_cours.py`) puis fabriquées avec `python _tools/make_cours.py`. Après une modification, relancer aussi `python _tools/make_recherche.py`.
- `physio.html` : l'accueil de la physiologie, avec un bloc vers chaque ressource (cours, exercices, lexiques, résumés, mnémos, pièges, PDF).
- `cours1.html`, `cours2.html`, `cours3.html`, `synthese.html` : les fiches interactives (QCM corrigés au clic, vue essentielle, lexique en flashcards, mémoire des questions ratées).
- `pdf/RA1-1-Fiches-de-cours.pdf` : les cours à imprimer.
- `pdf/RA1-2-Cahier-d-exercices.pdf` : tous les exercices, sans les réponses.
- `pdf/RA1-3-Corriges.pdf` : toutes les réponses expliquées.

## Comment réviser

1. Lis une notion avec son schéma, puis redis-la sans regarder.
2. Fais les exercices des diapos, puis l'entraînement niveau 1 → 2 → 3.
3. Refais les questions ratées 1, 3 puis 7 jours plus tard.
4. Termine par l'examen blanc, qui mélange les trois cours.

## Programme 7 jours

Environ 2 h à 2 h 30 par jour. La page `physio.html` contient ce programme avec des cases à cocher et un lien vers chaque tâche.

- J1 : cours 1 en entier, exercices des diapos, niveau 1
- J2 : cours 2, parties 1 et 2 ; niveau 2 du cours 1 sans relire
- J3 : cours 2, partie 3, exercices des diapos, niveau 1 ; niveau 3 du cours 1
- J4 : cours 3 en entier, exercices des diapos, niveau 1 ; niveau 2 du cours 2
- J5 : niveaux 2 et 3 du cours 3, niveau 3 du cours 2, lexiques 1 et 2 en flashcards
- J6 : synthèse (frisson, liens, pièges, mnémos), premier examen blanc, questions Moodle
- J7 : « Revoir seulement mes erreurs », lexique 3, vue essentielle, deuxième examen blanc (objectif 18/24), « L'essentiel », se coucher tôt

Les ajouts qui ne sont pas sur les diapos sont toujours signalés « Complément hors diapo ». En chimie, en mesures et dans la SAé, chaque cours se termine aussi par une partie « Au cas où (hors cours) » : les notions voisines qui peuvent tomber (gaz du sang, Nernst, SN1/SN2, incertitudes, Shannon, tests statistiques…), avec leurs QCM. Les diapos et polycopiés originaux des enseignants ne sont pas inclus : ils sont à diffusion interdite. Les erreurs repérées dans les supports sont listées dans « Analyse de tes documents » sur l'accueil de chaque matière.
