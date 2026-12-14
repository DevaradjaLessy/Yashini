#!/usr/bin/env python3
"""Outils d'analyse de marché de la compétence « finances-investissement ».

Uniquement la bibliothèque standard de Python : aucun paquet à installer.
Les résultats sortent en tableaux Markdown, prêts à être recopiés.

Commandes :
  analyse       indicateurs d'une série de cours (performances, volatilité,
                perte maximale, moyennes mobiles, RSI, plus haut et plus bas)
  backtest      « et si j'avais investi X € chaque mois depuis telle date ? »
  scenarios     versements mensuels à rendement fixe (4, 7, 10 %...)
  montecarlo    fourchette de résultats probables avec des années bonnes et mauvaises
  objectif      versement mensuel nécessaire, ou durée nécessaire, pour un montant visé
  plan-action   achat mensuel d'une action vers plusieurs cours cibles
  repartition   contrôle cœur / satellites / crypto / épargne de secours

Données de cours : --csv FICHIER (colonnes date et clôture, séparateur , ; ou
tabulation, décimales avec point ou virgule) ou --ticker CODE (téléchargement
sur stooq.com, par exemple nvda.us, si le réseau l'autorise).

Exemples :
  python marche.py analyse --csv nvda.csv
  python marche.py backtest --ticker nvda.us --mensuel 50 --debut 2024-01-01
  python marche.py scenarios --mensuel 300 --annees 30 --depart 255
  python marche.py montecarlo --mensuel 300 --annees 10
  python marche.py objectif --cible 300000 --annees 5
  python marche.py plan-action --mensuel 50 --cours 125.57 --cibles 88,154,190 --creux 88
  python marche.py repartition portefeuille.csv --depenses 1500
"""

import argparse
import csv
import io
import math
import os
import random
import re
import ssl
import statistics
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

AVERTISSEMENT = ("_Ces chiffres décrivent le passé ou des hypothèses : "
                 "ils ne prédisent pas l'avenir._")


# ---------------------------------------------------------------- formatage

def eur(x, dec=0):
    """1234.5 -> '1 235 €' (espaces pour les milliers, virgule décimale)."""
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    return f"{s} €"


def pct(x, signe=True, dec=1):
    if x is None:
        return "—"
    s = f"{x * 100:+.{dec}f}" if signe else f"{x * 100:.{dec}f}"
    return s.replace(".", ",") + " %"


def nb(x, dec=2):
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")


def tableau(entetes, lignes):
    sortie = ["| " + " | ".join(entetes) + " |",
              "|" + "|".join("---" for _ in entetes) + "|"]
    sortie += ["| " + " | ".join(str(c) for c in ligne) + " |" for ligne in lignes]
    return "\n".join(sortie)


def liste_nombres(texte):
    """'4,7,10' ou '4;7;10' ou '4 7 10' -> [4.0, 7.0, 10.0] (décimales avec un point)."""
    return [float(x) for x in re.split(r"[,;\s]+", texte.strip()) if x]


# ------------------------------------------------------------------ données

def lire_nombre(s):
    s = (s or "").strip()
    for c in (" ", "\xa0", " ", "€", "$", "%"):
        s = s.replace(c, "")
    if not s or s in ("-", "null", "N/A", "nan"):
        raise ValueError("valeur vide")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    return float(s)


def lire_date(s):
    s = s.strip().split("T")[0].split(" ")[0]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%Y/%m/%d", "%d-%m-%Y", "%Y%m%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"date illisible : {s!r}")


COLONNES_COURS = ("adj close", "adj. close", "close", "clôture", "cloture", "fermeture",
                  "dernier", "dernier cours", "cours", "price", "prix", "schluss", "zamkniecie")


def lire_csv(texte):
    """Renvoie une liste triée de (date, cours de clôture)."""
    texte = texte.lstrip("﻿")
    premiere = texte.splitlines()[0] if texte.strip() else ""
    sep = ";" if ";" in premiere else ("\t" if "\t" in premiere else ",")
    lignes = list(csv.reader(io.StringIO(texte), delimiter=sep))
    if len(lignes) < 3:
        raise ValueError("fichier trop court : il faut au moins deux lignes de cours")
    entete = [c.strip().lower() for c in lignes[0]]
    i_date = next((i for i, c in enumerate(entete) if "date" in c or "datum" in c or c in ("jour", "day")), None)
    i_cours = None
    for nom in COLONNES_COURS:
        if nom in entete:
            i_cours = entete.index(nom)
            break
    if i_date is None or i_cours is None:
        raise ValueError(f"colonnes date et clôture introuvables dans l'en-tête : {lignes[0]}")
    serie = {}
    for ligne in lignes[1:]:
        try:
            serie[lire_date(ligne[i_date])] = lire_nombre(ligne[i_cours])
        except (ValueError, IndexError):
            continue
    serie = sorted((d, c) for d, c in serie.items() if c > 0)
    if len(serie) < 2:
        raise ValueError("moins de deux cours lisibles dans le fichier")
    return serie


def contexte_ssl():
    for var in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        chemin = os.environ.get(var)
        if chemin and os.path.exists(chemin):
            return ssl.create_default_context(cafile=chemin)
    return ssl.create_default_context()


def telecharger_stooq(ticker):
    url = f"https://stooq.com/q/d/l/?s={urllib.parse.quote(ticker.lower())}&i=d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (analyse-marche)"})
    try:
        with urllib.request.urlopen(req, timeout=30, context=contexte_ssl()) as r:
            texte = r.read().decode("utf-8", errors="replace")
    except Exception as e:  # réseau bloqué, hôte refusé, délai dépassé...
        raise SystemExit(
            f"Téléchargement impossible depuis stooq.com ({e}).\n"
            "Solution : télécharger l'historique en CSV (stooq.com, page du titre, "
            "« Téléchargement des données », ou ton courtier) puis relancer avec --csv FICHIER.")
    if "javascript" in texte.lower() or texte.lstrip().lower().startswith("<!doctype"):
        raise SystemExit("stooq.com demande une vérification de navigateur : un script ne peut pas "
                         "télécharger les cours. Télécharge le CSV depuis ton navigateur (stooq.com, "
                         "Yahoo Finance ou ton courtier) puis relance avec --csv FICHIER.")
    if not texte.lower().startswith("date"):
        raise SystemExit(f"Réponse inattendue de stooq.com pour {ticker!r} : {texte[:120]!r}\n"
                         "Vérifie le code (ex. nvda.us, aapl.us) ou utilise --csv.")
    return lire_csv(texte)


def charger(args):
    if getattr(args, "csv", None):
        with open(args.csv, encoding="utf-8-sig", errors="replace") as f:
            serie = lire_csv(f.read())
    elif getattr(args, "ticker", None):
        serie = telecharger_stooq(args.ticker)
    else:
        raise SystemExit("Indique --csv FICHIER ou --ticker CODE.")
    if getattr(args, "debut", None):
        d0 = lire_date(args.debut)
        serie = [p for p in serie if p[0] >= d0]
    if getattr(args, "fin", None):
        d1 = lire_date(args.fin)
        serie = [p for p in serie if p[0] <= d1]
    if len(serie) < 2:
        raise SystemExit("Pas assez de cours sur la période choisie.")
    return serie


# -------------------------------------------------------------- indicateurs

def cours_a_date(serie, cible):
    """Dernier cours connu à la date cible ou juste avant (None si avant le début)."""
    if cible < serie[0][0]:
        return None
    lo, hi = 0, len(serie) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if serie[mid][0] <= cible:
            lo = mid
        else:
            hi = mid - 1
    return serie[lo][1]


def volatilite_annuelle(cours):
    rend = [math.log(b / a) for a, b in zip(cours, cours[1:])]
    if len(rend) < 2:
        return None
    return statistics.stdev(rend) * math.sqrt(252)


def perte_maximale(serie):
    sommet_d, sommet_c = serie[0]
    pire = (0.0, serie[0][0], serie[0][0])
    for d, c in serie:
        if c > sommet_c:
            sommet_d, sommet_c = d, c
        baisse = c / sommet_c - 1
        if baisse < pire[0]:
            pire = (baisse, sommet_d, d)
    return pire


def rsi(cours, n=14):
    if len(cours) <= n:
        return None
    hausses = [max(b - a, 0) for a, b in zip(cours, cours[1:])]
    baisses = [max(a - b, 0) for a, b in zip(cours, cours[1:])]
    mh, mb = sum(hausses[:n]) / n, sum(baisses[:n]) / n
    for h, b in zip(hausses[n:], baisses[n:]):
        mh = (mh * (n - 1) + h) / n
        mb = (mb * (n - 1) + b) / n
    if mb == 0:
        return 100.0
    return 100 - 100 / (1 + mh / mb)


def cmd_analyse(args):
    serie = charger(args)
    dates = [d for d, _ in serie]
    cours = [c for _, c in serie]
    dernier_d, dernier = serie[-1]
    nom = args.nom or args.ticker or os.path.basename(args.csv or "")
    print(f"### Analyse : {nom}\n")
    print(f"Du {serie[0][0]:%d/%m/%Y} au {dernier_d:%d/%m/%Y}, {len(serie)} séances. "
          f"Dernier cours : **{nb(dernier)}** (dans la devise du titre).\n")

    lignes = []
    for libelle, jours in (("1 mois", 30), ("3 mois", 91), ("6 mois", 182), ("1 an", 365),
                           ("3 ans", 1095), ("5 ans", 1826), ("10 ans", 3652)):
        avant = cours_a_date(serie, dernier_d - timedelta(days=jours))
        if avant:
            lignes.append((libelle, pct(dernier / avant - 1)))
    annees = (dernier_d - serie[0][0]).days / 365.25
    lignes.append(("Toute la période", pct(dernier / cours[0] - 1)))
    if annees >= 1:
        lignes.append(("Par an en moyenne (toute la période)", pct((dernier / cours[0]) ** (1 / annees) - 1)))
    print(tableau(["Performance", "Variation"], lignes) + "\n")

    un_an = [c for d, c in serie if d >= dernier_d - timedelta(days=365)]
    baisse, d_sommet, d_creux = perte_maximale(serie)
    plus_haut = max(cours)
    risque = [
        ("Volatilité sur 1 an (par an)", pct(volatilite_annuelle(un_an), signe=False)),
        ("Volatilité sur toute la période (par an)", pct(volatilite_annuelle(cours), signe=False)),
        ("Pire chute de la période", f"{pct(baisse)} (du {d_sommet:%d/%m/%Y} au {d_creux:%d/%m/%Y})"),
        ("Écart avec le plus haut de la période", f"{pct(dernier / plus_haut - 1)} (plus haut : {nb(plus_haut)})"),
    ]
    print(tableau(["Risque", "Valeur"], risque) + "\n")

    h52, b52 = max(un_an), min(un_an)
    tech = [("Plus haut sur 1 an", f"{nb(h52)} (cours actuel {pct(dernier / h52 - 1)})"),
            ("Plus bas sur 1 an", f"{nb(b52)} (cours actuel {pct(dernier / b52 - 1)})")]
    for n in (50, 200):
        if len(cours) >= n:
            mm = sum(cours[-n:]) / n
            position = "au-dessus" if dernier > mm else "en dessous"
            tech.append((f"Moyenne des {n} dernières séances", f"{nb(mm)} (cours {position}, {pct(dernier / mm - 1)})"))
    r = rsi(cours)
    if r is not None:
        lecture = ("forte hausse récente, souvent dite « surachat »" if r >= 70 else
                   "forte baisse récente, souvent dite « survente »" if r <= 30 else "zone neutre")
        tech.append(("RSI 14 séances", f"{nb(r, 0)} ({lecture})"))
    print(tableau(["Repère technique", "Valeur"], tech) + "\n")
    print(AVERTISSEMENT)


# ----------------------------------------------------------------- backtest

def xirr(flux):
    """Taux annuel tel que la somme actualisée des flux (date, montant) soit nulle."""
    d0 = flux[0][0]

    def van(t):
        return sum(m / (1 + t) ** ((d - d0).days / 365.25) for d, m in flux)

    bas, haut = -0.99, 10.0
    if van(bas) * van(haut) > 0:
        return None
    for _ in range(200):
        mid = (bas + haut) / 2
        if van(bas) * van(mid) <= 0:
            haut = mid
        else:
            bas = mid
    return (bas + haut) / 2


def cmd_backtest(args):
    serie = charger(args)
    mensuel, frais = args.mensuel, args.frais
    if mensuel <= frais:
        raise SystemExit("Le versement mensuel doit être supérieur aux frais par achat.")
    achats, mois_vus = [], set()
    for d, c in serie:
        cle = (d.year, d.month)
        if cle not in mois_vus and d.day >= args.jour:
            mois_vus.add(cle)
            achats.append((d, c))
    if not achats:
        raise SystemExit("Aucun achat possible sur la période.")
    parts, verse, flux = 0.0, 0.0, []
    i_achat = 0
    pire = (0.0, 0.0, achats[0][0])
    for d, c in serie:
        while i_achat < len(achats) and achats[i_achat][0] == d:
            parts += (mensuel - frais) / c
            verse += mensuel
            flux.append((d, -mensuel))
            i_achat += 1
        if verse:
            ecart = parts * c - verse
            if ecart < pire[0]:
                pire = (ecart, ecart / verse, d)
    fin_d, fin_c = serie[-1]
    valeur = parts * fin_c
    flux.append((fin_d, valeur))
    taux = xirr(flux)
    d0, c0 = achats[0]
    valeur_unique = (verse - frais) / c0 * fin_c
    nom = args.nom or args.ticker or os.path.basename(args.csv or "")
    print(f"### Et si tu avais investi {eur(mensuel)} par mois dans {nom} ?\n")
    print(f"Un achat par mois (première séance à partir du {args.jour} du mois), "
          f"du {d0:%d/%m/%Y} au {fin_d:%d/%m/%Y}, frais de {eur(frais, 2)} par achat. "
          "Sans impôts ni taux de change.\n")
    lignes = [
        ("Nombre d'achats", str(len(achats))),
        ("Total versé", eur(verse)),
        ("Valeur au dernier cours", eur(valeur)),
        ("Gain ou perte", f"{eur(valeur - verse)} ({pct(valeur / verse - 1)})"),
        ("Rendement annuel équivalent", pct(taux) if taux is not None else "—"),
        ("Pire moment en cours de route", f"{eur(pire[0])} ({pct(pire[1])}) le {pire[2]:%d/%m/%Y}"
         if pire[0] < 0 else "jamais en perte"),
        ("Pour comparer : tout investir au premier achat", f"{eur(valeur_unique)} ({pct(valeur_unique / verse - 1)})"),
    ]
    if args.impot and valeur > verse:
        lignes.insert(4, ("Après impôts si tu revends", eur(verse + (valeur - verse) * (1 - args.impot / 100))))
    print(tableau(["", "Résultat"], lignes) + "\n")
    print(AVERTISSEMENT)


# ------------------------------------------------- scénarios à taux constant

def valeur_plan(mensuel, mois, taux, depart=0.0):
    m = (1 + taux) ** (1 / 12) - 1
    v = depart
    for _ in range(mois):
        v = (v + mensuel) * (1 + m)
    return v


def jalons(annees):
    base = [y for y in (1, 3, 5, 10, 15, 20, 25, 30, 40, 50) if y < annees]
    return base + [annees]


def cmd_scenarios(args):
    taux = [t / 100 for t in liste_nombres(args.taux)]
    print(f"### {eur(args.mensuel)} par mois" + (f", en partant de {eur(args.depart)}" if args.depart else "") + "\n")
    lignes = []
    for y in jalons(args.annees):
        verse = args.depart + args.mensuel * 12 * y
        lignes.append([f"{y} an" + ("s" if y > 1 else ""), eur(verse)] +
                      [eur(valeur_plan(args.mensuel, 12 * y, t, args.depart)) for t in taux])
    print(tableau(["Durée", "Versé"] + [f"À {pct(t, signe=False, dec=0)} par an" for t in taux], lignes) + "\n")
    print(AVERTISSEMENT)


# --------------------------------------------------------------- Monte-Carlo

def centile(valeurs_triees, p):
    k = (len(valeurs_triees) - 1) * p
    f, c = math.floor(k), math.ceil(k)
    return valeurs_triees[f] + (valeurs_triees[c] - valeurs_triees[f]) * (k - f)


def cmd_montecarlo(args):
    rng = random.Random(args.graine)
    mu = math.log(1 + args.rendement / 100) / 12
    sd = args.volatilite / 100 / math.sqrt(12)
    etapes = jalons(args.annees)
    resultats = {y: [] for y in etapes}
    for _ in range(args.simulations):
        v = args.depart
        for mois in range(1, 12 * args.annees + 1):
            v = (v + args.mensuel) * math.exp(rng.gauss(mu, sd))
            if mois % 12 == 0 and mois // 12 in resultats:
                resultats[mois // 12].append(v)
    print(f"### {eur(args.mensuel)} par mois : fourchette probable\n")
    print(f"{args.simulations} simulations, rendement médian {nb(args.rendement, 1)} % par an, "
          f"volatilité {nb(args.volatilite, 1)} % par an (un ETF Monde tourne autour de 15 %).\n")
    lignes = []
    for y in etapes:
        vals = sorted(resultats[y])
        verse = args.depart + args.mensuel * 12 * y
        perte = sum(1 for v in vals if v < verse) / len(vals)
        lignes.append([f"{y} an" + ("s" if y > 1 else ""), eur(verse), eur(centile(vals, 0.10)),
                       eur(centile(vals, 0.50)), eur(centile(vals, 0.90)), pct(perte, signe=False, dec=0)])
    print(tableau(["Durée", "Versé", "Mauvais cas (1 sur 10)", "Cas médian", "Bon cas (1 sur 10)",
                   "Risque de finir en perte"], lignes) + "\n")
    print("Lecture : dans 1 cas sur 10, le résultat est sous la colonne « mauvais cas », "
          "et dans 1 cas sur 10 au-dessus du « bon cas ».\n")
    print(AVERTISSEMENT)


# ------------------------------------------------------------------ objectif

def cmd_objectif(args):
    t = args.taux / 100
    m = (1 + t) ** (1 / 12) - 1
    if args.annees:
        n = 12 * args.annees
        facteur = ((1 + m) ** n - 1) / m * (1 + m) if m else n
        reste = args.cible - args.depart * (1 + m) ** n
        besoin = max(reste, 0) / facteur
        print(f"Pour avoir **{eur(args.cible)}** dans {args.annees} an(s) à {nb(args.taux, 1)} % par an"
              + (f", en partant de {eur(args.depart)}" if args.depart else "")
              + f" : il faut verser environ **{eur(besoin)} par mois** "
              f"(soit {eur(besoin * n + args.depart)} versés au total).")
        print(f"Autre façon : placer environ {eur(args.cible / (1 + t) ** args.annees)} d'un coup aujourd'hui.")
    elif args.mensuel:
        v, mois = args.depart, 0
        while v < args.cible and mois < 12 * 100:
            v = (v + args.mensuel) * (1 + m)
            mois += 1
        if v < args.cible:
            print("Objectif non atteint en 100 ans avec ces hypothèses.")
        else:
            print(f"Avec {eur(args.mensuel)} par mois à {nb(args.taux, 1)} % par an, "
                  f"**{eur(args.cible)}** sont atteints en environ **{mois // 12} ans et {mois % 12} mois** "
                  f"({eur(args.depart + args.mensuel * mois)} versés).")
    else:
        raise SystemExit("Indique --annees (pour trouver le versement) ou --mensuel (pour trouver la durée).")
    print("\n" + AVERTISSEMENT)


# --------------------------------------------------------------- plan-action

def plan_action(mensuel, depart, fin, mois, creux=None):
    if creux:
        moitie = mois // 2
        chemin = [depart * (creux / depart) ** (i / moitie) for i in range(moitie + 1)]
        chemin += [creux * (fin / creux) ** (i / (mois - moitie)) for i in range(1, mois - moitie + 1)]
    else:
        chemin = [depart * (fin / depart) ** (i / mois) for i in range(mois + 1)]
    parts = sum(mensuel / chemin[i] for i in range(mois))
    return parts * chemin[mois]


def cmd_plan_action(args):
    verse = args.mensuel * args.mois
    imp = args.impot / 100
    print(f"### {eur(args.mensuel)} par mois pendant {args.mois} mois ({eur(verse)} versés), "
          f"cours de départ {nb(args.cours)}\n")
    lignes = []
    for cible in liste_nombres(args.cibles):
        v = plan_action(args.mensuel, args.cours, cible, args.mois)
        net = verse + (v - verse) * (1 - imp) if v > verse else v
        lignes.append([nb(cible), eur(v), eur(v - verse), eur(net)])
    if args.creux:
        v = plan_action(args.mensuel, args.cours, args.cours, args.mois, creux=args.creux)
        net = verse + (v - verse) * (1 - imp) if v > verse else v
        lignes.append([f"baisse à {nb(args.creux)} puis retour à {nb(args.cours)}", eur(v), eur(v - verse), eur(net)])
    print(tableau(["Cours à la fin", "Valeur finale", "Gain ou perte", f"Après impôts ({nb(args.impot, 1)} %)"],
                  lignes) + "\n")
    print("Hypothèse : le cours va régulièrement du départ à la cible ; sans taux de change ni frais.\n")
    print(AVERTISSEMENT)


# --------------------------------------------------------------- répartition

CATEGORIES = {"epargne": "Épargne de secours", "coeur": "Cœur (ETF larges)",
              "satellite": "Satellites (actions, ETF thématiques)", "crypto": "Crypto"}


def normaliser_categorie(c):
    c = c.strip().lower().replace("œ", "oe").replace("é", "e").replace("è", "e")
    for cle in CATEGORIES:
        if c.startswith(cle[:4]):
            return cle
    raise ValueError(f"catégorie inconnue : {c!r} (epargne, coeur, satellite ou crypto)")


def cmd_repartition(args):
    with open(args.fichier, encoding="utf-8-sig") as f:
        texte = f.read()
    premiere = texte.splitlines()[0]
    sep = ";" if ";" in premiere else ","
    lignes = list(csv.reader(io.StringIO(texte), delimiter=sep))
    if lignes and not any(ch.isdigit() for ch in "".join(lignes[0][1:2])):
        lignes = lignes[1:]  # en-tête
    postes = [(l[0].strip(), lire_nombre(l[1]), normaliser_categorie(l[2])) for l in lignes if len(l) >= 3]
    totaux = {k: sum(m for _, m, c in postes if c == k) for k in CATEGORIES}
    investi = totaux["coeur"] + totaux["satellite"] + totaux["crypto"]
    print("### Répartition\n")
    lignes_tab = [[CATEGORIES[k], eur(totaux[k]),
                   pct(totaux[k] / investi, signe=False) if k != "epargne" and investi else "—"]
                  for k in CATEGORIES]
    print(tableau(["Catégorie", "Montant", "Part de l'argent investi"], lignes_tab) + "\n")
    alertes = []
    if args.depenses:
        mois = totaux["epargne"] / args.depenses
        if mois < 3:
            alertes.append(f"Épargne de secours : {nb(mois, 1)} mois de dépenses, sous les 3 à 6 mois conseillés.")
    if investi:
        if (totaux["satellite"] + totaux["crypto"]) / investi > 0.10:
            alertes.append("Satellites et crypto dépassent 10 % de l'argent investi.")
        if totaux["crypto"] / investi > 0.05:
            alertes.append("La crypto dépasse 5 % de l'argent investi.")
        for nom, montant, cat in postes:
            if cat in ("satellite", "crypto") and montant / investi > 0.05:
                alertes.append(f"{nom} pèse {pct(montant / investi, signe=False)} à lui seul : "
                               "accepterais-tu de le voir tomber à zéro ?")
    print("**À regarder :**\n" + ("\n".join(f"- {a}" for a in alertes) if alertes
                                   else "- Rien à signaler : la répartition suit la méthode."))


# ---------------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description="Outils d'analyse de marché (finances-investissement).")
    sp = p.add_subparsers(dest="commande", required=True)

    def source(s):
        s.add_argument("--csv", help="fichier CSV de cours (date + clôture)")
        s.add_argument("--ticker", help="code stooq.com, ex. nvda.us")
        s.add_argument("--debut", help="date de début (AAAA-MM-JJ)")
        s.add_argument("--fin", help="date de fin (AAAA-MM-JJ)")
        s.add_argument("--nom", help="nom affiché")

    s = sp.add_parser("analyse", help="indicateurs d'une série de cours")
    source(s)
    s.set_defaults(f=cmd_analyse)

    s = sp.add_parser("backtest", help="investissement mensuel sur des cours passés")
    source(s)
    s.add_argument("--mensuel", type=float, required=True)
    s.add_argument("--frais", type=float, default=0.0, help="frais par achat en euros")
    s.add_argument("--jour", type=int, default=1, help="jour du mois de l'achat (1 à 28)")
    s.add_argument("--impot", type=float, default=0.0, help="taux d'impôt sur le gain, ex. 31.4")
    s.set_defaults(f=cmd_backtest)

    s = sp.add_parser("scenarios", help="versements mensuels à rendements fixes")
    s.add_argument("--mensuel", type=float, required=True)
    s.add_argument("--annees", type=int, required=True)
    s.add_argument("--depart", type=float, default=0.0)
    s.add_argument("--taux", default="4,7,10", help="rendements annuels en %%, ex. 4,7,10")
    s.set_defaults(f=cmd_scenarios)

    s = sp.add_parser("montecarlo", help="fourchette de résultats avec des années bonnes et mauvaises")
    s.add_argument("--mensuel", type=float, required=True)
    s.add_argument("--annees", type=int, required=True)
    s.add_argument("--depart", type=float, default=0.0)
    s.add_argument("--rendement", type=float, default=7.0, help="rendement médian annuel en %%")
    s.add_argument("--volatilite", type=float, default=15.0, help="volatilité annuelle en %%")
    s.add_argument("--simulations", type=int, default=10000)
    s.add_argument("--graine", type=int, default=1)
    s.set_defaults(f=cmd_montecarlo)

    s = sp.add_parser("objectif", help="versement ou durée pour atteindre un montant")
    s.add_argument("--cible", type=float, required=True)
    s.add_argument("--annees", type=int)
    s.add_argument("--mensuel", type=float)
    s.add_argument("--depart", type=float, default=0.0)
    s.add_argument("--taux", type=float, default=7.0)
    s.set_defaults(f=cmd_objectif)

    s = sp.add_parser("plan-action", help="achat mensuel d'une action vers des cours cibles")
    s.add_argument("--mensuel", type=float, required=True)
    s.add_argument("--cours", type=float, required=True, help="cours de départ")
    s.add_argument("--cibles", required=True, help="cours de fin, ex. 88,154,190")
    s.add_argument("--mois", type=int, default=12)
    s.add_argument("--creux", type=float, help="ajoute un scénario baisse puis retour au départ")
    s.add_argument("--impot", type=float, default=31.4)
    s.set_defaults(f=cmd_plan_action)

    s = sp.add_parser("repartition", help="contrôle cœur / satellites / crypto / épargne")
    s.add_argument("fichier", help="CSV : nom;montant;categorie (epargne, coeur, satellite, crypto)")
    s.add_argument("--depenses", type=float, help="dépenses mensuelles, pour l'épargne de secours")
    s.set_defaults(f=cmd_repartition)

    args = p.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
