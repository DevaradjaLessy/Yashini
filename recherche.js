/* =====================================================================
   Le cahier de Yashini — la loupe de recherche, sur toutes les pages.
   Un clic ou Ctrl+K ouvre le panneau. L'index recherche.json, généré par
   _tools/make_recherche.py, n'est chargé qu'à la première ouverture.
   ===================================================================== */
(function () {
  "use strict";

  var MAX_RESULTATS = 12;
  var CIBLE_KEY = "recherche-cible";
  var ORDRE = { "Cours": 0, "Lexique": 1, "Notion": 2, "Partie": 3, "Piège": 4, "Mnémo": 5 };
  var ICONE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';

  var index = null, chargement = null;
  var dialogue, champ, liste, message, actif = -1;

  function el(tag, classe, texte) {
    var n = document.createElement(tag);
    if (classe) n.className = classe;
    if (texte) n.textContent = texte;
    return n;
  }

  /* Sans accents ni majuscules : « coeur » trouve « cœur », « myeline » trouve « myéline » */
  function plier(s) {
    return s.toLowerCase().replace(/œ/g, "oe").replace(/æ/g, "ae")
      .normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  /* ---------------- L'index ---------------- */
  function charger() {
    if (chargement) return chargement;
    chargement = fetch("recherche.json")
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) {
        data.forEach(function (e) {
          e.titre = plier(e.t).replace(/[^a-z0-9]+/g, " ").trim();
          e.tout = " " + plier([e.t, e.x, e.m, e.l].join(" ")).replace(/[^a-z0-9]+/g, " ") + " ";
        });
        index = data;
      })
      .catch(function (e) { chargement = null; throw e; });
    return chargement;
  }

  /* Un terme très court (« pH », « 3 ») doit être un mot entier, sinon il se trouve partout */
  function contient(tout, terme) {
    return tout.indexOf(terme.length <= 2 ? " " + terme + " " : terme) >= 0;
  }

  /* Plus la note est basse, plus le résultat remonte */
  function note(e, termes) {
    if (!termes.every(function (t) { return contient(e.tout, t); })) return -1;
    var q = termes.join(" "), rang = 4;
    if (e.titre === q) rang = 0;
    else if (e.titre.indexOf(q) === 0) rang = 1;
    else if ((" " + e.titre).indexOf(" " + q) >= 0) rang = 2;
    else if (e.titre.indexOf(q) >= 0) rang = 3;
    return rang * 10 + ORDRE[e.k];
  }

  function chercher(requete) {
    var termes = plier(requete).split(/[^a-z0-9]+/).filter(Boolean);
    /* « l'hypophyse » : on oublie le « l » tant qu'il reste un vrai mot */
    if (termes.length > 1) termes = termes.filter(function (t) { return t.length > 1 || /\d/.test(t); });
    if (!termes.length) return { termes: termes, resultats: [] };
    var notes = [];
    index.forEach(function (e) {
      var n = note(e, termes);
      if (n >= 0) notes.push({ e: e, n: n });
    });
    notes.sort(function (a, b) { return a.n - b.n || a.e.t.length - b.e.t.length; });
    return { termes: termes, resultats: notes.slice(0, MAX_RESULTATS).map(function (x) { return x.e; }) };
  }

  /* ---------------- L'affichage ---------------- */
  function surligner(parent, texte, termes) {
    var plie = "", positions = [], i;
    for (i = 0; i < texte.length; i++) {
      var p = plier(texte[i]);
      for (var j = 0; j < p.length; j++) positions.push(i);
      plie += p;
    }
    var marque = [];
    termes.forEach(function (t) {
      var d = plie.indexOf(t);
      while (d >= 0) {
        for (var k = positions[d]; k <= positions[d + t.length - 1]; k++) marque[k] = true;
        d = plie.indexOf(t, d + t.length);
      }
    });
    var debut = 0;
    for (i = 1; i <= texte.length; i++) {
      if (i === texte.length || !!marque[i] !== !!marque[debut]) {
        var morceau = texte.slice(debut, i);
        parent.appendChild(marque[debut] ? el("mark", "", morceau) : document.createTextNode(morceau));
        debut = i;
      }
    }
  }

  function dire(texte) {
    message.textContent = texte;
    message.hidden = !texte;
  }

  function activer(i) {
    var options = liste.children;
    if (actif >= 0 && options[actif]) options[actif].classList.remove("est-actif");
    actif = i;
    if (actif >= 0 && options[actif]) {
      options[actif].classList.add("est-actif");
      options[actif].scrollIntoView({ block: "nearest" });
      champ.setAttribute("aria-activedescendant", options[actif].id);
    } else {
      champ.removeAttribute("aria-activedescendant");
    }
  }

  function afficher() {
    var requete = champ.value.trim();
    liste.textContent = "";
    actif = -1;
    champ.removeAttribute("aria-activedescendant");
    if (!requete) {
      champ.setAttribute("aria-expanded", "false");
      dire("Un mot, une notion, un piège : « myéline », « synapse », « homéostasie »…");
      return;
    }
    if (!index) { dire("Chargement…"); return; }
    var trouve = chercher(requete);
    var marques = trouve.termes.filter(function (t) { return t.length > 2; });
    trouve.resultats.forEach(function (e, i) {
      var li = el("li");
      li.id = "rech-option-" + i;
      li.setAttribute("role", "option");
      var a = el("a");
      a.href = e.p;
      var tete = el("span", "rech__tete");
      tete.appendChild(el("span", "rech__sorte", e.k));
      tete.appendChild(el("span", "rech__ou", e.l));
      var titre = el("span", "rech__titre");
      surligner(titre, e.t, marques);
      a.appendChild(tete);
      a.appendChild(titre);
      if (e.x) {
        var extrait = el("span", "rech__extrait");
        surligner(extrait, e.x, marques);
        a.appendChild(extrait);
      }
      a.addEventListener("click", function (ev) { aller(ev, e); });
      li.appendChild(a);
      liste.appendChild(li);
    });
    champ.setAttribute("aria-expanded", trouve.resultats.length ? "true" : "false");
    dire(trouve.resultats.length ? "" : "Rien trouvé pour « " + requete + " ». Essaie un mot plus court.");
  }

  /* ---------------- Aller au résultat ---------------- */
  function surMemePage(e) {
    var ici = location.pathname.split("/").pop() || "index.html";
    return e.p.split("#")[0] === ici;
  }

  function montrerCible(terme) {
    var dt = Array.prototype.filter.call(document.querySelectorAll("dl.lexique dt"), function (d) {
      return d.textContent.trim() === terme;
    })[0];
    if (!dt) return;
    var bloc = dt.parentNode;
    bloc.scrollIntoView({ block: "center" });
    bloc.classList.add("rech-cible");
    window.setTimeout(function () { bloc.classList.remove("rech-cible"); }, 2600);
  }

  function aller(ev, e) {
    dialogue.close();
    if (!e.c) return;
    if (surMemePage(e)) {
      ev.preventDefault();
      montrerCible(e.c);
      return;
    }
    try { window.sessionStorage.setItem(CIBLE_KEY, e.c); } catch (err) { /* stockage indisponible */ }
  }

  /* À l'arrivée sur une page, après le saut natif vers l'ancre */
  function suivreCible() {
    var terme = null;
    try {
      terme = window.sessionStorage.getItem(CIBLE_KEY);
      window.sessionStorage.removeItem(CIBLE_KEY);
    } catch (e) { /* stockage indisponible */ }
    if (terme) window.setTimeout(function () { montrerCible(terme); }, 80);
  }

  /* ---------------- Le panneau ---------------- */
  function creerPanneau() {
    dialogue = el("dialog", "rech");
    dialogue.setAttribute("aria-label", "Rechercher dans le cahier");
    var barre = el("div", "rech__barre");
    var icone = el("span", "rech__icone");
    icone.innerHTML = ICONE;
    champ = el("input");
    champ.type = "search";
    champ.placeholder = "Rechercher dans le cahier";
    champ.autocomplete = "off";
    champ.spellcheck = false;
    champ.setAttribute("role", "combobox");
    champ.setAttribute("aria-label", "Rechercher dans le cahier");
    champ.setAttribute("aria-expanded", "false");
    champ.setAttribute("aria-autocomplete", "list");
    champ.setAttribute("aria-controls", "rech-resultats");
    var fermer = el("button", "rech__fermer", "Fermer");
    fermer.type = "button";
    fermer.addEventListener("click", function () { dialogue.close(); });
    barre.appendChild(icone);
    barre.appendChild(champ);
    barre.appendChild(fermer);
    liste = el("ul", "rech__liste");
    liste.id = "rech-resultats";
    liste.setAttribute("role", "listbox");
    liste.setAttribute("aria-label", "Résultats");
    message = el("p", "rech__message");
    message.setAttribute("role", "status");
    dialogue.appendChild(barre);
    dialogue.appendChild(liste);
    dialogue.appendChild(message);
    document.body.appendChild(dialogue);

    champ.addEventListener("input", afficher);
    champ.addEventListener("keydown", function (e) {
      var n = liste.children.length;
      if (e.key === "ArrowDown" && n) { e.preventDefault(); activer((actif + 1) % n); }
      else if (e.key === "ArrowUp" && n) { e.preventDefault(); activer((actif - 1 + n) % n); }
      else if (e.key === "Enter" && n) {
        e.preventDefault();
        liste.children[actif < 0 ? 0 : actif].querySelector("a").click();
      }
      /* Dans un champ de recherche, Chrome garde Échap pour vider le texte : on ferme directement */
      else if (e.key === "Escape") { e.preventDefault(); dialogue.close(); }
    });
    /* Un clic à côté du panneau le referme */
    dialogue.addEventListener("click", function (e) { if (e.target === dialogue) dialogue.close(); });
  }

  function ouvrir() {
    if (!dialogue) creerPanneau();
    if (dialogue.open) return;
    dialogue.showModal();
    champ.value = "";
    afficher();
    champ.focus();
    if (index) return;
    charger().then(afficher).catch(function (e) {
      console.warn("Index de recherche non lu :", e);
      dire("La recherche n'est pas disponible pour le moment.");
    });
  }

  /* ---------------- La loupe ---------------- */
  function creerLoupe() {
    var bouton = el("button", "loupe");
    bouton.type = "button";
    bouton.innerHTML = ICONE;
    bouton.title = "Rechercher (Ctrl+K)";
    bouton.setAttribute("aria-label", "Rechercher dans le cahier");
    bouton.addEventListener("click", ouvrir);
    var barre = document.querySelector(".topbar__in");
    if (barre) {
      bouton.classList.add("loupe--barre");
      barre.insertBefore(bouton, barre.querySelector(".brand").nextSibling);
    } else {
      bouton.classList.add("loupe--flottante");
      document.body.appendChild(bouton);
    }
  }

  var style = el("link");
  style.rel = "stylesheet";
  style.href = "recherche.css";
  document.head.appendChild(style);

  creerLoupe();
  suivreCible();
  document.addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      ouvrir();
    }
  });
})();
