"""Fabrique les pages des nouvelles matières à partir des sources _sources/*.txt.

À relancer après chaque modification d'une source :
    python _tools/make_cours.py            (toutes les sources)
    python _tools/make_cours.py chimie1    (une seule)

Une source commence par un en-tête entre deux lignes « --- » (fichier, titre,
matière…), puis le contenu écrit avec quelques conventions simples :

  == id | surtitre | Titre de partie [| libellé court du sommaire]
  === id | 1.1 | Titre de notion [| diapos] [| libellé court]
  ==== Sous-titre
  - élément de liste            1. élément de liste numérotée
  !lead texte                   !marge texte (étymologie dans la marge)
  <html brut>                   toute autre ligne devient un paragraphe

  :::def | Étiquette   (aussi ex, piege, mnemo, plus, lien, nuance, retenir)
  :::duo  :::steps  :::objectifs Titre  :::table Légende  :::schema Légende
  :::serie id | Titre | consigne
  :::qcm B,C | N1      question, puis « A) option || explication »
  :::vf V              question, puis la correction
  :::qc [E1]           question, puis la solution
  :::lexique           « Terme | définition | origine »
  :::recap             « - point à retenir »
  :::                  ferme le dernier bloc ouvert

En ligne : **gras**, [[diapo 3]] (source), ~H2SO4~ ou ~SO4^2-~ (formule
chimique : chiffres en indice, charges en exposant), _{indice}, ^{exposant}.

Pages de type « hub » (accueil d'une matière) : == id | surtitre | Titre,
puis :::hub [two] avec des lignes
  @bloc lien | apprendre|entrainer|memoriser | étiquette | Titre | description | lien →
et @finding où | texte  pour « Ce que j'ai repéré ».
"""
import html
import pathlib
import re
import sys
import unicodedata

RACINE = pathlib.Path(__file__).resolve().parent.parent
SOURCES = RACINE / "_sources"

POLICES = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
           '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Mono:wght@400;600;700'
           '&family=Atkinson+Hyperlegible+Next:ital,wght@0,400;0,600;0,700;1,400'
           '&family=Literata:ital,opsz,wght@0,7..72,400..800;1,7..72,400..600&display=swap">')

MATIERES = {
    "chimie": {
        "mark": "UE3", "sub": "Chimie pour le vivant",
        "pages": [
            ("index.html", "Mon cahier"),
            ("chimie.html", "Chimie"),
            ("chimie1.html", "1 · Atomes"),
            ("chimie2.html", "2 · Acides-bases"),
            ("chimie3.html", "3 · Rédox"),
            ("chimie4.html", "4 · Organique"),
            ("chimie5.html", "5 · Isomérie"),
            ("chimie6.html", "6 · Biomolécules"),
        ],
    },
    "mesure": {
        "mark": "RA2", "sub": "Mesures et modélisation",
        "pages": [
            ("index.html", "Mon cahier"),
            ("mesure.html", "Mesure & modélisation"),
            ("mesure1.html", "1 · Optique"),
            ("mesure2.html", "2 · Lentilles"),
            ("mesure3.html", "3 · Imagerie"),
        ],
    },
    "bio": {
        "mark": "UE2", "sub": "Biologie cellulaire",
        "pages": [
            ("index.html", "Mon cahier"),
            ("bio.html", "Biologie cellulaire"),
            ("bio1.html", "1 · La cellule"),
            ("bio2.html", "2 · Endomembranes"),
            ("bio3.html", "3 · Mitochondries"),
            ("bio4.html", "4 · Fluorescence"),
        ],
    },
    "sae": {
        "mark": "SAé", "sub": "Alerte à l'ypérite",
        "pages": [
            ("index.html", "Mon cahier"),
            ("sae.html", "Alerte à l'ypérite"),
        ],
    },
}

NOTES = {"def", "ex", "piege", "mnemo", "plus", "lien", "nuance", "retenir"}
LEGENDE = ('<div class="legende" aria-label="Légende des encadrés">'
           '<span class="note-pill def">Définition</span>'
           '<span class="note-pill ex">Exemple concret</span>'
           '<span class="note-pill piege">Piège</span>'
           '<span class="note-pill mnemo">Mnémo</span>'
           '<span class="note-pill plus">Complément hors cours</span>'
           '<span class="note-pill lien">Lien entre cours</span>'
           '<span class="note-pill nuance">Nuance</span>'
           '<span class="note-pill retenir">À retenir</span></div>')


# ---------------------------------------------------------------- en ligne
def _formule(m):
    s = m.group(1)
    s = re.sub(r"\^\{([^}]*)\}", lambda k: "<sup>" + k.group(1).replace("-", "−") + "</sup>", s)
    s = re.sub(r"\^([0-9]*[+\-−])", lambda k: "<sup>" + k.group(1).replace("-", "−") + "</sup>", s)
    s = re.sub(r"(?<=[A-Za-z\)\]])(\d+)", r"<sub>\1</sub>", s)
    return s


def inline(t):
    t = re.sub(r"~([^~\s][^~]*)~", _formule, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", t)
    t = re.sub(r"\^\{([^}]*)\}", r"<sup>\1</sup>", t)
    t = re.sub(r"\[\[(.+?)\]\]", r'<span class="src">\1</span>', t)
    return t


def texte_brut(t):
    return re.sub(r"<[^>]+>", "", inline(t))


def plier(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


# ---------------------------------------------------------------- blocs
def blocs(lignes):
    """Découpe une liste de lignes en éléments : ('ligne', l) ou ('bloc', tete, contenu)."""
    sortie, i = [], 0
    while i < len(lignes):
        l = lignes[i]
        if l.startswith(":::") and l.strip() != ":::":
            prof, j = 1, i + 1
            while j < len(lignes):
                s = lignes[j].strip()
                if s.startswith(":::") and s != ":::":
                    prof += 1
                elif s == ":::":
                    prof -= 1
                    if prof == 0:
                        break
                j += 1
            if j >= len(lignes):
                raise SystemExit(f"Bloc non fermé : {l}")
            sortie.append(("bloc", l[3:].strip(), lignes[i + 1:j]))
            i = j + 1
        else:
            sortie.append(("ligne", l))
            i += 1
    return sortie


class Rendu:
    def __init__(self):
        self.num = 0       # numéro des questions dans la série en cours
        self.compte = {"qcm": 0, "vf": 0, "qc": 0, "notion": 0, "schema": 0, "lex": 0}

    # Paragraphes, listes, titres et blocs
    def corps(self, lignes):
        out, liste, typ = [], [], None

        def vider():
            nonlocal liste, typ
            if liste:
                out.append(f"<{typ}>" + "".join(f"<li>{inline(x)}</li>" for x in liste) + f"</{typ}>")
            liste, typ = [], None

        for el in blocs(lignes):
            if el[0] == "bloc":
                vider()
                out.append(self.bloc(el[1], el[2]))
                continue
            l = el[1].strip()
            if not l:
                vider()
            elif l.startswith("- "):
                if typ != "ul":
                    vider()
                typ = "ul"
                liste.append(l[2:])
            elif re.match(r"^\d+\. ", l):
                if typ != "ol":
                    vider()
                typ = "ol"
                liste.append(l.split(". ", 1)[1])
            else:
                vider()
                if l.startswith("<"):
                    out.append(inline(l))
                elif l.startswith("==== "):
                    out.append(f"<h4>{inline(l[5:])}</h4>")
                elif l.startswith("!lead "):
                    out.append(f'<p class="lead">{inline(l[6:])}</p>')
                elif l.startswith("!marge "):
                    out.append(f'<p class="marge"><span class="etym">{inline(l[7:])}</span></p>')
                elif l.startswith("@finding "):
                    ou, txt = [x.strip() for x in l[9:].split("|", 1)]
                    out.append(f'<div class="finding"><p class="where">{inline(ou)}</p><div><p>{inline(txt)}</p></div></div>')
                elif l.startswith("@bloc "):
                    out.append(self.bloc_hub(l[6:]))
                else:
                    out.append(f"<p>{inline(l)}</p>")
        vider()
        return "\n".join(out)

    def bloc_hub(self, l):
        lien, sorte, etiq, titre, desc, go = [x.strip() for x in l.split("|")]
        return (f'<a class="block" href="{lien}"><span class="kind {sorte}">{inline(etiq)}</span>'
                f'<h3>{inline(titre)}</h3><p class="desc">{inline(desc)}</p><span class="go">{inline(go)}</span></a>')

    def bloc(self, tete, contenu):
        nom, _, reste = tete.partition(" ")
        if "|" in nom:
            nom, reste = nom.split("|", 1)[0], tete.split("|", 1)[1]
        nom = nom.strip()
        reste = reste.strip().lstrip("|").strip()

        if nom in NOTES:
            tag = inline(reste) if reste else {"def": "Définition", "ex": "Exemple concret", "piege": "Piège",
                                               "mnemo": "Mnémo", "plus": "Complément hors cours",
                                               "lien": "Lien entre cours", "nuance": "Nuance",
                                               "retenir": "À retenir"}[nom]
            return f'<div class="note {nom}">\n<p class="tag">{tag}</p>\n{self.corps(contenu)}\n</div>'
        if nom == "duo":
            return f'<div class="duo">\n{self.corps(contenu)}\n</div>'
        if nom == "hub":
            return f'<div class="hub {reste}">\n{self.corps(contenu)}\n</div>'
        if nom == "findings":
            return f'<div class="findings">\n{self.corps(contenu)}\n</div>'
        if nom == "steps":
            items = [x.strip()[2:] for x in contenu if x.strip().startswith("- ")]
            return '<ol class="steps">' + "".join(f"<li><span>{inline(x)}</span></li>" for x in items) + "</ol>"
        if nom == "objectifs":
            return f'<div class="objectifs">\n<h2>{inline(reste)}</h2>\n{self.corps(contenu)}\n</div>'
        if nom == "table":
            lignes = [[c.strip() for c in x.split("|")] for x in contenu if x.strip()]
            tete_t, corps_t = lignes[0], lignes[1:]
            h = '<div class="table-wrap"><table>'
            if reste:
                h += f"<caption>{inline(reste)}</caption>"
            h += "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in tete_t) + "</tr></thead><tbody>"
            for r in corps_t:
                h += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
            return h + "</tbody></table></div>"
        if nom == "schema":
            self.compte["schema"] += 1
            svg = "\n".join(contenu)
            cap = f"<figcaption>{inline(reste)}</figcaption>" if reste else ""
            return f'<figure class="schema">\n<div class="schema__scroll">\n{svg}\n</div>\n{cap}\n</figure>'
        if nom == "serie":
            parts = [x.strip() for x in reste.split("|")]
            ident, titre = parts[0], parts[1]
            consigne = parts[2] if len(parts) > 2 else ""
            self.num = 0
            h = f'<div class="serie" id="{ident}">\n<header><h3>{inline(titre)}</h3></header>\n'
            if consigne:
                h += f'<p class="consigne">{inline(consigne)}</p>\n'
            return h + self.corps(contenu) + "\n</div>"
        if nom == "qcm":
            return self.qcm(reste, contenu)
        if nom == "vf":
            return self.vf(reste, contenu)
        if nom == "qc":
            return self.qc(reste, contenu)
        if nom == "lexique":
            return self.lexique(contenu)
        if nom == "recap":
            items = [x.strip()[2:] for x in contenu if x.strip().startswith("- ")]
            return '<ol class="recap">' + "".join(f"<li><span>{inline(x)}</span></li>" for x in items) + "</ol>"
        if nom == "div":
            return f'<div class="{reste}">\n{self.corps(contenu)}\n</div>'
        raise SystemExit(f"Bloc inconnu : {tete}")

    def question(self, texte, niveau=""):
        self.num += 1
        lvl = f'<span class="lvl {niveau.lower()}">{niveau}</span>' if niveau else ""
        return f'<p class="q"><span class="qn">{self.num}</span><span class="q-body">{inline(texte)}</span>{lvl}</p>'

    def qcm(self, reste, contenu):
        self.compte["qcm"] += 1
        rep, _, niveau = reste.partition("|")
        bonnes = [x.strip().upper() for x in rep.split(",") if x.strip()]
        enonce, opts = [], []
        for l in contenu:
            m = re.match(r"^\s*([A-F])\) (.*)$", l)
            if m:
                txt, _, pourquoi = m.group(2).partition("||")
                opts.append((m.group(1), txt.strip(), pourquoi.strip()))
            elif opts and l.strip():
                k, t, p = opts[-1]
                opts[-1] = (k, t, (p + " " + l.strip()).strip())
            else:
                enonce.append(l)
        texte = enonce[0].strip() if enonce else ""
        suite = self.corps(enonce[1:])
        h = f'<div class="qcm" data-answer="{",".join(bonnes)}">\n{self.question(texte, niveau.strip())}\n{suite}\n<ol class="opts">'
        h += "".join(f'<li data-k="{k}">{inline(t)}</li>' for k, t, _ in opts) + "</ol>\n"
        h += '<div class="corr"><p class="tag">Correction</p><ul class="why">'
        for k, t, p in opts:
            ok = k in bonnes
            h += f'<li class="{"ok" if ok else "ko"}"><b>{k} — {"Vrai" if ok else "Faux"}.</b> {inline(p)}</li>'
        return h + "</ul></div>\n</div>"

    def vf(self, reste, contenu):
        self.compte["vf"] += 1
        rep = reste.strip().upper()[:1]
        lignes = [l for l in contenu]
        q = lignes[0].strip()
        corr = self.corps(lignes[1:])
        mot = "Vrai." if rep == "V" else "Faux."
        corr = re.sub(r"^<p>", f"<p><b>{mot}</b> ", corr, count=1)
        return (f'<div class="vf" data-answer="{rep}">\n{self.question(q)}\n'
                f'<div class="corr"><p class="tag">Correction</p>\n{corr}\n</div>\n</div>')

    def qc(self, reste, contenu):
        self.compte["qc"] += 1
        self.num += 1
        label = reste.strip() or f"Q{self.num}"
        q = contenu[0].strip()
        sol = self.corps(contenu[1:])
        return (f'<div class="qc">\n<p class="q"><span class="qn">{label}</span><span class="q-body">{inline(q)}</span></p>\n'
                f'<details><summary>Voir la solution</summary><div class="sol">\n{sol}\n</div></details>\n</div>')

    def lexique(self, contenu):
        mots = []
        for l in contenu:
            if not l.strip():
                continue
            parts = [x.strip() for x in l.split("|")]
            mots.append(parts + [""] * (3 - len(parts)))
        mots.sort(key=lambda p: plier(texte_brut(p[0])))
        self.compte["lex"] += len(mots)
        h = '<dl class="lexique">'
        for t, d, e in mots:
            h += f"<div><dt>{inline(t)}</dt><dd>{inline(d)}</dd>"
            if e:
                h += f'<dd class="etym">{inline(e)}</dd>'
            h += "</div>"
        return h + "</dl>"


# ---------------------------------------------------------------- page
def lire_source(chemin):
    txt = chemin.read_text(encoding="utf-8").splitlines()
    if txt[0].strip() != "---":
        raise SystemExit(f"{chemin.name} : en-tête manquant")
    fin = txt.index("---", 1)
    meta = {}
    for l in txt[1:fin]:
        if ":" in l:
            k, v = l.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, txt[fin + 1:]


def topbar(meta):
    m = MATIERES[meta["matiere"]]
    nav = []
    for lien, nom in m["pages"]:
        cur = ' aria-current="page"' if lien == meta["fichier"] else ""
        nav.append(f'      <a href="{lien}"{cur}>{html.escape(nom)}</a>')
    hub = m["pages"][1][0]
    return (f'<header class="topbar">\n  <div class="topbar__in">\n'
            f'    <a class="brand" href="{hub}"><span class="brand__mark">{m["mark"]}</span>'
            f'<span class="brand__sub">{html.escape(m["sub"])}</span></a>\n'
            f'    <nav class="nav" aria-label="Pages">\n' + "\n".join(nav) + "\n    </nav>\n  </div>\n</header>")


def pied(meta):
    pager = ""
    if meta.get("precedent") or meta.get("suivant"):
        liens = []
        for cle in ("precedent", "suivant"):
            if meta.get(cle):
                lien, nom = [x.strip() for x in meta[cle].split("|", 1)]
                liens.append(f'      <a href="{lien}">{html.escape(nom)}</a>')
        pager = '    <nav class="pager" aria-label="Pages voisines">\n' + "\n".join(liens) + "\n    </nav>\n"
    source = meta.get("source", "D'après les documents du cours (diffusion interdite) · compléments signalés « hors cours »")
    return (pager + '    <footer class="foot">\n'
            '      <span>Fiches de révision personnelles · L1 Sciences pour la Santé · Université de La Réunion</span>\n'
            f'      <span>{html.escape(source)}</span>\n    </footer>')


def page_cours(meta, lignes):
    r = Rendu()
    sections, intro = [], []
    cur_sec, cur_art = None, None

    for l in lignes:
        if l.startswith("== "):
            parts = [x.strip() for x in l[3:].split("|")]
            cur_sec = {"id": parts[0], "eyebrow": parts[1], "titre": parts[2],
                       "toc": parts[3] if len(parts) > 3 else parts[2], "corps": [], "arts": []}
            sections.append(cur_sec)
            cur_art = None
        elif l.startswith("=== "):
            parts = [x.strip() for x in l[4:].split("|")]
            cur_art = {"id": parts[0], "num": parts[1], "titre": parts[2],
                       "src": parts[3] if len(parts) > 3 else "",
                       "toc": parts[4] if len(parts) > 4 else parts[2], "corps": []}
            cur_sec["arts"].append(cur_art)
        elif cur_art is not None:
            cur_art["corps"].append(l)
        elif cur_sec is not None:
            cur_sec["corps"].append(l)
        else:
            intro.append(l)

    # Sommaire
    toc = ['    <details>', '      <summary>Sommaire du cours</summary>', '      <ol>']
    for s in sections:
        if s["arts"]:
            toc.append(f'        <li><a href="#{s["id"]}">{texte_brut(s["toc"])}</a>\n          <ol>')
            for a in s["arts"]:
                toc.append(f'            <li><a href="#{a["id"]}">{a["num"]} {texte_brut(a["toc"])}</a></li>')
            toc.append("          </ol>\n        </li>")
        else:
            toc.append(f'        <li><a href="#{s["id"]}">{texte_brut(s["toc"])}</a></li>')
    toc += ["      </ol>", "    </details>"]

    corps = []
    corps.append('    <section class="cours-head">')
    corps.append(f'      <p class="eyebrow">{inline(meta["eyebrow"])}</p>')
    corps.append(f'      <h1>{inline(meta["h1"])}</h1>')
    corps.append(r.corps(intro))
    corps.append("      " + LEGENDE)
    corps.append("    </section>")
    for s in sections:
        corps.append(f'\n    <section class="chap" id="{s["id"]}">')
        corps.append(f'      <header>\n        <p class="eyebrow">{inline(s["eyebrow"])}</p>\n        <h2>{inline(s["titre"])}</h2>\n      </header>')
        corps.append(r.corps(s["corps"]))
        for a in s["arts"]:
            r.compte["notion"] += 1
            src = f' <span class="src">{inline(a["src"])}</span>' if a["src"] else ""
            corps.append(f'      <article class="notion" id="{a["id"]}">')
            corps.append(f'        <h3><span class="num">{a["num"]}</span> {inline(a["titre"])}{src}</h3>')
            corps.append(r.corps(a["corps"]))
            corps.append("      </article>")
        corps.append("    </section>")

    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(meta["titre"])}</title>
<meta name="description" content="{html.escape(meta.get("description", ""))}">
{POLICES}
<link rel="stylesheet" href="style.css">
</head>
<body>

{topbar(meta)}

<div class="page">

  <aside class="toc">
{chr(10).join(toc)}
  </aside>

  <main class="doc">
{chr(10).join(corps)}

{pied(meta)}
  </main>
</div>

<script src="quiz.js"></script>
<script src="recherche.js"></script>
</body>
</html>
"""
    return page, r.compte


def page_hub(meta, lignes):
    r = Rendu()
    sections, intro, cur = [], [], None
    for l in lignes:
        if l.startswith("== "):
            parts = [x.strip() for x in l[3:].split("|")]
            cur = {"id": parts[0], "eyebrow": parts[1], "titre": parts[2], "corps": []}
            sections.append(cur)
        elif cur is not None:
            cur["corps"].append(l)
        else:
            intro.append(l)
    corps = ['  <section class="hero">',
             f'    <p class="eyebrow">{inline(meta["eyebrow"])}</p>',
             f'    <h1>{inline(meta["h1"])}</h1>',
             f'    <div class="lame lame--{meta["matiere"]}" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>',
             r.corps(intro), "  </section>"]
    for s in sections:
        corps.append(f'\n  <section aria-labelledby="h-{s["id"]}" id="{s["id"]}">')
        corps.append(f'    <div class="sec-head">\n      <p class="eyebrow">{inline(s["eyebrow"])}</p>\n'
                     f'      <h2 id="h-{s["id"]}">{inline(s["titre"])}</h2>\n    </div>')
        corps.append(r.corps(s["corps"]))
        corps.append("  </section>")
    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(meta["titre"])}</title>
<meta name="description" content="{html.escape(meta.get("description", ""))}">
{POLICES}
<link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="matiere.css">
</head>
<body>
{topbar(meta)}

<main class="home">
{chr(10).join(corps)}

{pied(meta)}
</main>

<script src="quiz.js"></script>
<script src="recherche.js"></script>
</body>
</html>
"""
    return page, r.compte


def main():
    noms = sys.argv[1:]
    sources = sorted(SOURCES.glob("*.txt"))
    if noms:
        sources = [s for s in sources if s.stem in noms]
    for src in sources:
        meta, lignes = lire_source(src)
        if meta.get("type") == "hub":
            page, compte = page_hub(meta, lignes)
        else:
            page, compte = page_cours(meta, lignes)
        (RACINE / meta["fichier"]).write_text(page, encoding="utf-8")
        resume = ", ".join(f"{k} {v}" for k, v in compte.items() if v)
        print(f"{meta['fichier']} : {len(page) // 1024} Ko · {resume}")


if __name__ == "__main__":
    main()
