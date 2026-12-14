---
name: finances-investissement
description: Méthode et repères pour les questions de finances personnelles et d'investissement du propriétaire du dépôt, en France. Bourse, actions, ETF, PEA, compte-titres, assurance-vie, Livret A, LDDS, LEP, crypto, BoursoBank, Trade Republic, impôts sur les placements, calculs de versements mensuels et de rendement, analyse de cours (performances, volatilité, pire chute, moyennes mobiles, RSI), backtests, simulations Monte-Carlo, contrôle de répartition, avis d'analystes, captures d'écran de comptes ou de cours. À utiliser dès qu'une question porte sur l'argent ou l'investissement. Sans rapport avec le cahier de révision de Yashini : ne jamais s'en servir pour fabriquer un cours.
---

# Finances et investissement

Cette compétence rassemble la façon de répondre et les repères établis au fil des conversations sur les placements du propriétaire du dépôt. Les chiffres datés sont à **revérifier** avant chaque usage : taux, frais et offres changent souvent.

## 1. Façon de répondre

- **Français**, en **tutoyant**, phrases courtes, mots simples. Expliquer les mots techniques la première fois (brut / net, capitalisant, ordre à cours limité, plus-value latente).
- **Tableaux** pour les scénarios. Toujours montrer : **total versé**, **valeur finale**, **gain ou perte**, et **après impôts** quand on revend.
- **Vérifier chaque calcul avec Python** (formules en section 7). Arrondir pour la lecture.
- **Données de marché** (cours, objectifs d'analystes, taux, frais, offres des courtiers) : toujours les **chercher sur le web**, donner leur **date** et les **sources** en liens, signaler quand les sources ne sont pas d'accord. Ne jamais donner un cours de mémoire. Si une recherche est interrompue, le dire et repartir des dernières données connues en précisant leur date.
- **Personne ne connaît le cours de demain ni le point le plus bas.** Le dire, puis proposer une méthode : alerte de prix, ordre à cours limité, plan mensuel, date limite fixée à l'avance. Si on le demande, programmer une vérification après la clôture de la bourse concernée.
- **Captures d'écran** : lire les chiffres, refaire les calculs (prix de revient × quantité, plus-value), signaler les incohérences, ne jamais recopier un numéro de compte ou un nom, et conseiller de les masquer avant de partager.
- **Corriger franchement** une erreur donnée plus tôt dans la conversation.

## 2. Conflits d'intérêts (obligatoire)

Claude est fait par Anthropic. Pour **Anthropic** (Nasdaq : ANT) et pour les entreprises qui ont investi dans Anthropic ou ont un partenariat important avec elle (notamment **Nvidia**, **Amazon**, **Alphabet / Google**, **Microsoft** ; liste à revérifier) :

- annoncer le lien en une phrase ;
- donner les faits, les chiffres et les scénarios ;
- ne **jamais** dire d'acheter, de vendre ou d'attendre.

## 3. Pas de conseil personnalisé définitif

Donner des repères, une méthode et des calculs, en rappelant qu'on ne connaît pas toute la situation (revenus, dépenses, projets, âge). Pour une grosse somme, conseiller un **conseiller en investissements financiers (CIF)** enregistré auprès de l'AMF et **payé par honoraires**, pas à la commission.

## 4. La méthode de base

1. **Épargne de secours** d'abord : 3 à 6 mois de dépenses, disponible tout de suite (Livret A, LDDS, LEP si les revenus le permettent).
2. **Le cœur, 90 à 95 %** : un **ETF Monde capitalisant** à frais bas (environ 0,20 % par an) dans le **PEA**, acheté chaque mois par un **plan d'investissement programmé sans frais**. On garde, on ne vend pas pendant les baisses. On ne vend que pour un projet (commencer 2 à 3 ans avant, vers du sans risque) ou pour des revenus futurs.
3. **Les satellites, 5 à 10 % maximum** : actions seules, ETF thématiques (marchés émergents, santé, petites entreprises), sur le compte-titres quand ils ne sont pas éligibles au PEA. **Crypto : 5 % maximum**, avec de l'argent qu'on accepte de voir divisé par trois ou quatre.
4. **Règle d'or** : jamais sur une seule action plus que ce qu'on accepte de voir tomber à zéro.
5. **Pas de pari sur le bon moment.** Investir chaque mois (lissage) ; fixer à l'avance son prix d'achat et une date limite.
6. **À éviter** : produits à effet de levier (CFD, turbos, warrants : selon l'AMF, la grande majorité des particuliers y perdent), promesses de rendement, « conseillers » sur Instagram ou WhatsApp, plateformes qui « garantissent » des gains.

Quand on part de petites sommes, le moteur est **ce qu'on met de côté chaque mois** ; le rendement est l'accélérateur, qui n'agit vraiment qu'avec le temps.

## 5. Repères France (valeurs au 14 décembre 2026, à revérifier)

| Sujet | Repère |
|---|---|
| Flat tax (PFU) | **31,4 %** depuis le 1er janvier 2026 (12,8 % d'impôt + 18,6 % de prélèvements sociaux). Reste à 30 % pour l'assurance-vie (les sources divergent pour le PEL et le CEL). Option pour le barème possible : si non imposable, seuls les prélèvements sociaux restent. |
| PEA | **Un seul par personne.** Plafond de versements 150 000 €. Après 5 ans, les gains ne paient que les prélèvements sociaux. Un retrait avant 5 ans ferme en général le plan et rend les gains imposables ; après 5 ans, retraits partiels possibles sans fermer. L'ouvrir tôt, même avec peu, pour lancer le compteur. Transfert possible en gardant la date d'ouverture. Seulement actions européennes et ETF éligibles. |
| Assurance-vie | Fiscalité allégée après 8 ans : l'ouvrir tôt. Fonds euros (sans risque) et unités de compte (ETF). |
| Compte-titres | Gains imposés à la revente, dividendes imposés chaque année. Moins-values déductibles des gains pendant 10 ans. |
| Livret A et LDDS | **1,7 %** sans impôt depuis le 1er août 2026 ; prochaine révision le 1er février 2027. Plafonds 22 950 € et 12 000 €. |
| LEP | **2,5 %** sans impôt, sous conditions de revenus, plafond 10 000 €. |
| Compte à l'étranger | Pour un courtier étranger (Trade Republic par exemple), vérifier l'obligation de déclarer le compte (formulaire 3916). |

## 6. Courtiers (à revérifier)

**BoursoBank**
- PEA, plan d'investissement programmé **dès 10 € par mois sans frais de courtage** sur une sélection d'ETF.
- Offre Découverte : **1,99 € par ordre** jusqu'à 500 €.
- Achat **sans courtage** des ETF Amundi (badge « 0 » dans l'appli) depuis le 5 octobre 2026, peut-être jusqu'au 31 décembre 2026. L'ETF iShares WPEA n'a pas ce badge.

**Trade Republic**
- **1 € par ordre** ; **plans d'investissement gratuits** ; achat de **fractions d'action**.
- Compte espèces : environ **2,5 % brut** (suit le taux de la BCE), **3 %** pour les nouveaux clients jusqu'à 50 000 €. Intérêts imposés (flat tax), donc environ 1,7 % net, à comparer au Livret A. Les espèces laissées dans un PEA Trade Republic ne rapportent rien.
- Actions américaines : meilleurs prix pendant la séance de New York (15 h 30 à 22 h, heure de Paris).

**ETF repérés**

| ETF | Code / ISIN | Frais par an | Remarque |
|---|---|---|---|
| iShares MSCI World Swap PEA | WPEA / IE0002XZSHO1 | 0,20 % | ETF Monde éligible PEA, capitalisant |
| Amundi PEA Monde | DCAM / FR001400U5Q4 | 0,20 % | ETF Monde éligible PEA, capitalisant |
| Amundi CAC Transition Climat | CF1 / FR0010655704 | 0,25 % | France seulement, très petit encours (≈ 12 M€) |
| Amundi MSCI EMU Small Cap | LU1598689153 | ≈ 0,30 à 0,40 % | Petites entreprises zone euro, éligibilité PEA à vérifier |
| Amundi Russell 2000 | RS2K | à vérifier | Petites entreprises américaines, éligibilité PEA à vérifier |

## 7. Calculs

Pour les cas courants, préférer les commandes de la section 8, qui reprennent ces formules.


```python
def valeur(mensuel, annees, taux, depart=0.0):
    """Versement en début de mois, rendement annuel moyen `taux`."""
    m = (1 + taux) ** (1 / 12) - 1
    v = depart
    for _ in range(12 * annees):
        v = (v + mensuel) * (1 + m)
    return v

def apres_impots(valeur_finale, verse, impot=0.314):
    """Compte-titres : impôt seulement sur le gain, rien sur une perte."""
    gain = valeur_finale - verse
    return verse + gain * (1 - impot) if gain > 0 else valeur_finale

def plan_action(mensuel, prix_depart, prix_fin, mois=12):
    """Achat mensuel d'une action dont le cours va de prix_depart à prix_fin."""
    prix = [prix_depart * (prix_fin / prix_depart) ** (i / mois) for i in range(mois + 1)]
    parts = sum(mensuel / prix[i] for i in range(mois))
    return parts * prix[mois]
```

- **ETF Monde** : scénarios à 4 %, 7 % (moyenne historique approximative) et 10 % par an, plus un scénario de chute (par exemple −25 % la dernière année) pour montrer le risque sur peu d'années.
- **Action seule** : partir du cours du jour et des objectifs d'analystes datés, ajouter des scénarios de baisse **marqués comme des exemples, pas des prévisions**, et un scénario « baisse puis retour au point de départ » qui montre l'intérêt d'acheter chaque mois.
- **Repères** : règle de 72 (à 7 % par an, l'argent double en environ 10 ans) ; retirer 3 à 4 % par an permet en général de faire durer un capital très longtemps.

## 8. Outils d'analyse de marché

Script `scripts/marche.py` : uniquement la bibliothèque standard de Python, résultats en tableaux Markdown. Le lancer depuis la racine du dépôt avec `python3 .claude/skills/finances-investissement/scripts/marche.py <commande> ...` (ou depuis le dossier de la compétence là où elle est installée). `--help` donne toutes les options.

| Commande | Question à laquelle elle répond |
|---|---|
| `analyse --csv F` ou `--ticker nvda.us` | Comment le titre s'est comporté : performances de 1 mois à 10 ans, rendement annuel moyen, volatilité, pire chute, écart avec le plus haut, plus haut et plus bas sur 1 an, moyennes des 50 et 200 séances, RSI 14 |
| `backtest --mensuel 300 --debut AAAA-MM-JJ [--frais 1 --impot 31.4]` | « Et si j'avais investi X € chaque mois depuis… » : versé, valeur, rendement annuel équivalent, pire moment en cours de route, comparaison avec tout investir d'un coup |
| `scenarios --mensuel 300 --annees 30 [--depart 255 --taux 4,7,10]` | Versements mensuels à rendements fixes |
| `montecarlo --mensuel 300 --annees 10 [--rendement 7 --volatilite 15]` | Fourchette réaliste (mauvais cas, cas médian, bon cas) et risque de finir en perte selon la durée |
| `objectif --cible 300000 --annees 5` ou `--mensuel 300` | Versement mensuel nécessaire, ou durée nécessaire |
| `plan-action --mensuel 50 --cours 125.57 --cibles 88,154,190 [--creux 88]` | Achat mensuel d'une action vers des cours cibles (objectifs d'analystes), avec le résultat après impôts |
| `repartition portefeuille.csv --depenses 1500` | Contrôle cœur / satellites / crypto / épargne de secours, avec alertes |

**Données de cours**
- **Le plus fiable : un fichier CSV** que le propriétaire télécharge depuis son navigateur (page « historique » du titre sur stooq.com ou Yahoo Finance, ou export de son courtier), puis `--csv`. Pour le cours du jour et les nouvelles, utiliser la recherche web.
- `--ticker` essaie de télécharger l'historique sur stooq.com (codes du type `nvda.us`). Au 14 décembre 2026, stooq.com impose une vérification de navigateur qui bloque les scripts : le script le signale, demander alors un CSV.
- `--csv` accepte les exports de stooq.com, de Yahoo Finance, d'un courtier ou d'un tableur : une colonne de date et une colonne de clôture, séparateur `,` ou `;`, décimales avec point ou virgule.
- Fichier de `repartition` : une ligne par placement, `nom;montant;categorie`, avec la catégorie `epargne`, `coeur`, `satellite` ou `crypto`. Il contient des montants personnels : le créer dans un dossier temporaire, **jamais dans ce dépôt**.

**Bon usage**
- Les indicateurs décrivent le passé. Ne jamais les présenter comme une prévision ni comme un signal d'achat : un RSI élevé ou un cours sous sa moyenne des 200 séances veut seulement dire que le cours a beaucoup monté, ou baissé, récemment.
- Pour `montecarlo` : 7 % de rendement et 15 % de volatilité pour un ETF Monde ; pour une action seule, reprendre la volatilité mesurée par `analyse` (souvent 30 à 60 %).
- Toujours rappeler la devise du titre et l'effet du taux de change pour un titre en dollars ou en yens.
- La règle de conflits d'intérêts de la section 2 s'applique aussi aux résultats de ces outils.

## 9. Biais et pièges à expliquer

- **Ancrage** (« elle valait plus avant, elle va revenir »), **récence** (« elle a monté, elle va remonter »), **disponibilité** (on en parle partout), **belle histoire** (une excellente entreprise n'est pas forcément un excellent placement à ce prix), **biais du survivant**, peur de rater le train.
- Exemples parlants : Cisco en 2000 (plus de 20 ans sans retrouver son record), Amazon en 2000-2001 (−94 % avant de devenir une immense réussite).
- Étude de Hendrik Bessembinder (actions américaines, 1926-2016) : environ **4 %** des entreprises ont produit tout l'enrichissement net ; plus de la moitié des actions ont fait moins bien qu'un placement sans risque.
- **Asymétrie** : après −50 %, il faut +100 % pour revenir ; après −90 %, +900 %.
- **Arnaques** : vérifier toute personne ou plateforme sur le site de l'AMF (listes noires) ; se méfier du « pump and dump » sur les petites actions.

## 10. Confidentialité

Ce dépôt est **public**. N'y écrire **aucun** montant, solde, numéro de compte, nom ou autre détail personnel du propriétaire. Les données personnelles restent dans la conversation.
