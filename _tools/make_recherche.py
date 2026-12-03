"""Génère recherche.json, l'index de la loupe de recherche.

À relancer après chaque ajout ou modification de cours :
    python _tools/make_recherche.py

Pour un nouveau cours, ajouter ses pages dans PAGES ci-dessous.
"""
import json
import pathlib
import re
import unicodedata
from html.parser import HTMLParser

RACINE = pathlib.Path(__file__).resolve().parent.parent
SORTIE = RACINE / "recherche.json"

PAGES = [
    ("physio.html", "Physiologie"),
    ("cours1.html", "Cours 1 · Homéostasie"),
    ("cours2.html", "Cours 2 · Système nerveux"),
    ("cours3.html", "Cours 3 · Locomotion"),
    ("synthese.html", "Synthèse · Les liens"),
    ("chimie.html", "Chimie"),
    ("chimie1.html", "Chimie 1 · Atomes et liaisons"),
    ("chimie2.html", "Chimie 2 · Acides et bases"),
    ("chimie3.html", "Chimie 3 · Oxydoréduction"),
    ("chimie4.html", "Chimie 4 · Chimie organique"),
    ("chimie5.html", "Chimie 5 · Isomérie"),
    ("chimie6.html", "Chimie 6 · Biomolécules"),
    ("mesure.html", "Mesures et modélisation"),
    ("mesure1.html", "Mesures 1 · La lumière"),
    ("mesure2.html", "Mesures 2 · Lentilles et œil"),
    ("mesure3.html", "Mesures 3 · Numérisation"),
    ("sae.html", "SAé · Alerte à l'ypérite"),
    ("bio.html", "Biologie cellulaire"),
    ("bio1.html", "Bio 1 · La cellule"),
    ("bio2.html", "Bio 2 · Système endomembranaire"),
    ("bio3.html", "Bio 3 · Mitochondries et peroxysomes"),
    ("bio4.html", "Bio 4 · Imagerie en fluorescence"),
]

VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BALISES_IGNOREES = {"svg", "script", "style"}
CLASSES_IGNOREES = {"src", "num", "etym", "tag"}
MOTS_VIDES = set(
    "les des une est que qui pas par sur pour dans avec son ses ton tes mon mes aux ces cette cet "
    "elle elles ils leur leurs nous vous mais donc comme plus moins tout tous toute toutes etre "
    "sont ont fait faire peut entre sans sous vers ainsi alors aussi tres bien cela ceci".split()
)
LONGUEUR_EXTRAIT = 120
LONGUEUR_TITRE = 64


class Noeud:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.enfants = []

    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())

    @property
    def id(self):
        return self.attrs.get("id")

    def tous(self, test):
        for e in self.enfants:
            if isinstance(e, Noeud):
                if test(e):
                    yield e
                yield from e.tous(test)

    def premier(self, test):
        return next(self.tous(test), None)

    def texte(self):
        morceaux = []
        for e in self.enfants:
            if isinstance(e, str):
                morceaux.append(e)
            elif e.tag not in BALISES_IGNOREES and not e.classes & CLASSES_IGNOREES:
                morceaux.append(e.texte())
        return re.sub(r"\s+", " ", "".join(morceaux)).strip()

    def ancre(self):
        n = self
        while n is not None and not (n.tag in ("article", "section") and n.id):
            n = n.parent
        return n.id if n is not None else ""


class Arbre(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = self.courant = Noeud("racine")

    def handle_starttag(self, tag, attrs):
        n = Noeud(tag, attrs, self.courant)
        self.courant.enfants.append(n)
        if tag not in VIDES:
            self.courant = n

    def handle_endtag(self, tag):
        n = self.courant
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.courant = n.parent

    def handle_data(self, data):
        self.courant.enfants.append(data)


def mots_cles(texte):
    """Tous les mots d'un texte, sans accents ni doublons : la phrase n'a pas besoin d'être stockée."""
    plie = unicodedata.normalize("NFD", texte.lower().replace("œ", "oe").replace("æ", "ae"))
    plie = "".join(c for c in plie if not unicodedata.combining(c))
    return " ".join(sorted({m for m in re.findall(r"[a-z0-9]+", plie) if len(m) >= 3 and m not in MOTS_VIDES}))


def extrait(texte):
    if len(texte) <= LONGUEUR_EXTRAIT:
        return texte
    return texte[:LONGUEUR_EXTRAIT].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def titre_et_suite(texte):
    """Découpe un encadré : sa première phrase sert de titre, le reste d'extrait."""
    phrase = re.split(r"(?<=[.!?…])\s", texte, maxsplit=1)[0]
    if len(phrase) <= LONGUEUR_TITRE:
        return phrase, texte[len(phrase):].strip()
    coupe = phrase[:LONGUEUR_TITRE].rsplit(" ", 1)[0].rstrip(" ,;:")
    return coupe + "…", "…" + texte[len(coupe):].lstrip(" ,;:")


def balise(nom):
    return lambda n: n.tag == nom


def classe(*noms):
    return lambda n: set(noms) <= n.classes


def lire_page(fichier, label):
    arbre = Arbre()
    arbre.feed((RACINE / fichier).read_text(encoding="utf-8"))
    doc = arbre.racine
    entrees = []

    def ajouter(sorte, titre, ancre, texte="", mots=None, cible=None):
        if not titre:
            return
        e = {"k": sorte, "t": titre, "p": fichier + ("#" + ancre if ancre else ""), "l": label}
        if texte:
            e["x"] = extrait(texte)
        if mots:
            e["m"] = mots
        if cible:
            e["c"] = cible
        entrees.append(e)

    ajouter("Cours", label, "")

    for section in doc.tous(lambda n: n.tag == "section" and n.id):
        h2 = section.premier(balise("h2"))
        surtitre = section.premier(classe("eyebrow"))
        if h2:
            titre = h2.texte()
            if surtitre and surtitre.texte().lower() not in titre.lower():
                titre = surtitre.texte() + " : " + titre
            ajouter("Partie", titre, section.id)

    for notion in doc.tous(lambda n: n.tag == "article" and "notion" in n.classes and n.id):
        h3 = notion.premier(balise("h3"))
        intro = next((e for e in notion.enfants if isinstance(e, Noeud) and e.tag == "p" and e.texte()), None)
        ajouter("Notion", h3.texte() if h3 else "", notion.id, intro.texte() if intro else "", mots_cles(notion.texte()))

    for sorte, nom in (("Piège", "piege"), ("Mnémo", "mnemo")):
        for note in doc.tous(classe("note", nom)):
            titre, suite = titre_et_suite(note.texte())
            ajouter(sorte, titre, note.ancre(), suite)

    for ligne in doc.tous(balise("tr")):
        th = next((e for e in ligne.enfants if isinstance(e, Noeud) and e.tag == "th" and e.attrs.get("scope") == "row"), None)
        td = next((e for e in ligne.enfants if isinstance(e, Noeud) and e.tag == "td"), None)
        if th and td and ligne.ancre() in ("pieges", "mnemos"):
            ajouter("Piège" if ligne.ancre() == "pieges" else "Mnémo", th.texte(), ligne.ancre(), td.texte())

    for dl in doc.tous(classe("lexique")):
        for bloc in dl.enfants:
            if not isinstance(bloc, Noeud) or bloc.tag != "div":
                continue
            dt = bloc.premier(balise("dt"))
            dd = bloc.premier(lambda n: n.tag == "dd" and "etym" not in n.classes)
            if dt:
                ajouter("Lexique", dt.texte(), dl.ancre(), dd.texte() if dd else "", cible=dt.texte())

    return entrees


def main():
    index, vus = [], set()
    for fichier, label in PAGES:
        for e in lire_page(fichier, label):
            # La synthèse reprend des encadrés des cours : on garde celui du cours
            cle = (e["k"], e["t"])
            if e["k"] in ("Piège", "Mnémo") and cle in vus:
                continue
            vus.add(cle)
            index.append(e)
    SORTIE.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sortes = {}
    for e in index:
        sortes[e["k"]] = sortes.get(e["k"], 0) + 1
    print(f"{SORTIE.name} : {len(index)} entrees, {SORTIE.stat().st_size // 1024} Ko, {sortes}".encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
