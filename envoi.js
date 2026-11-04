/* =====================================================================
   Le cahier de Yashini — envoi d'un nouveau cours.
   Le service d'envoi se branche dans l'attribut action du formulaire.
   Tant qu'il est vide, le bouton ouvre l'appli mail avec le message prêt
   (un lien mailto ne peut pas joindre de fichiers).
   ===================================================================== */
(function () {
  "use strict";

  var DESTINATAIRE = ["deva.lessy", "gmail.com"].join("@");
  var MAX_TOTAL = 20 * 1024 * 1024; /* Marge sous les 25 Mo d'un mail, qui grossit à l'encodage */

  function $(id) { return document.getElementById(id); }

  var form = $("envoi"), champ = $("envoi-fichiers"), depot = $("envoi-depot");
  var liste = $("envoi-liste"), total = $("envoi-total"), etat = $("envoi-etat"), bouton = $("envoi-bouton");
  var fichiers = [];

  function service() { return form.getAttribute("action"); }

  if (service()) $("envoi-note").hidden = true;

  function dire(texte, erreur) {
    etat.textContent = texte;
    etat.classList.toggle("est-erreur", !!erreur);
  }

  function taille(octets) {
    if (octets < 1048576) return Math.max(1, Math.round(octets / 1024)) + " Ko";
    return (octets / 1048576).toFixed(1).replace(".0", "").replace(".", ",") + " Mo";
  }

  function poids() {
    return fichiers.reduce(function (somme, f) { return somme + f.size; }, 0);
  }

  /* ---------------- La liste des documents ---------------- */
  function afficher() {
    liste.textContent = "";
    fichiers.forEach(function (f, i) {
      var li = document.createElement("li");
      var nom = document.createElement("span");
      nom.className = "envoi__nom";
      nom.textContent = f.name;
      var poidsFichier = document.createElement("span");
      poidsFichier.className = "envoi__poids";
      poidsFichier.textContent = taille(f.size);
      var retirer = document.createElement("button");
      retirer.type = "button";
      retirer.textContent = "Retirer";
      retirer.setAttribute("aria-label", "Retirer " + f.name);
      retirer.addEventListener("click", function () {
        fichiers.splice(i, 1);
        afficher();
      });
      li.appendChild(nom);
      li.appendChild(poidsFichier);
      li.appendChild(retirer);
      liste.appendChild(li);
    });

    var trop = poids() > MAX_TOTAL;
    total.hidden = !fichiers.length;
    total.textContent = fichiers.length + (fichiers.length > 1 ? " fichiers · " : " fichier · ")
      + taille(poids()) + " sur " + taille(MAX_TOTAL);
    total.classList.toggle("est-erreur", trop);
    dire(trop ? "C'est un peu trop lourd : retire un document pour passer sous " + taille(MAX_TOTAL) + "." : "", trop);
  }

  function ajouter(nouveaux) {
    Array.prototype.forEach.call(nouveaux, function (f) {
      var deja = fichiers.some(function (g) { return g.name === f.name && g.size === f.size; });
      if (!deja) fichiers.push(f);
    });
    afficher();
  }

  champ.addEventListener("change", function () {
    ajouter(champ.files);
    champ.value = ""; /* Pour pouvoir reprendre le même fichier après l'avoir retiré */
  });

  ["dragenter", "dragover"].forEach(function (type) {
    depot.addEventListener(type, function (e) { e.preventDefault(); depot.classList.add("est-survol"); });
  });
  ["dragleave", "drop"].forEach(function (type) {
    depot.addEventListener(type, function (e) { e.preventDefault(); depot.classList.remove("est-survol"); });
  });
  depot.addEventListener("drop", function (e) { ajouter(e.dataTransfer.files); });

  /* ---------------- L'envoi ---------------- */
  function ouvrirMail() {
    var corps = form.elements.message.value;
    if (fichiers.length) {
      corps += "\n\nDocuments à joindre :\n" + fichiers.map(function (f) { return "- " + f.name; }).join("\n");
    }
    var lien = document.createElement("a");
    lien.href = "mailto:" + DESTINATAIRE
      + "?subject=" + encodeURIComponent(form.elements.objet.value)
      + "&body=" + encodeURIComponent(corps.replace(/\n/g, "\r\n"));
    lien.click();
    dire("Ton appli mail s'ouvre. Ajoute tes fichiers avant d'envoyer.");
  }

  function envoyer() {
    var donnees = new FormData(form);
    fichiers.forEach(function (f) { donnees.append("fichiers", f, f.name); });
    bouton.disabled = true;
    dire("Envoi en cours…");
    fetch(service(), { method: "POST", body: donnees, headers: { Accept: "application/json" } })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        form.hidden = true;
        $("envoi-merci").hidden = false;
        $("envoi-merci").focus();
      })
      .catch(function (e) {
        console.warn("Envoi impossible :", e);
        bouton.disabled = false;
        dire("L'envoi n'a pas marché. Tes documents sont toujours là, réessaie dans un instant.", true);
      });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (poids() > MAX_TOTAL) return;
    if (service()) envoyer();
    else ouvrirMail();
  });
})();
