/* =====================================================================
   Le cahier de Yashini — petites attentions de la page d'accueil :
   le bonjour, l'heure en direct, la prochaine étape du programme, le post-it.
   ===================================================================== */
(function () {
  "use strict";

  function $(id) { return document.getElementById(id); }

  /* ---------------- Le bonjour et l'heure en direct ---------------- */
  /* L'heure vient de l'appareil : exacte, à son fuseau, et sans serveur à contacter */
  function aiguille(id, angle) { $(id).setAttribute("transform", "rotate(" + angle + " 50 50)"); }

  function tic() {
    var t = new Date();
    var h = t.getHours(), m = t.getMinutes(), s = t.getSeconds();
    var jour = t.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
    $("salut").textContent = (h >= 18 || h < 5) ? "Bonsoir" : "Bonjour";
    $("date").textContent = jour.charAt(0).toUpperCase() + jour.slice(1);
    $("heure").textContent = t.toLocaleTimeString("fr-FR");
    aiguille("aiguille-h", (h % 12 + m / 60) * 30);
    aiguille("aiguille-m", (m + s / 60) * 6);
    aiguille("aiguille-s", s * 6);
    window.setTimeout(tic, 1000 - t.getMilliseconds());
  }
  tic();

  /* ---------------- Programme 7 jours (cases cochées sur physio.html) ---------------- */
  var PROG_KEY = "ra1-programme";
  var coche = {};
  try { coche = JSON.parse(window.localStorage.getItem(PROG_KEY) || "{}") || {}; } catch (e) { coche = {}; }

  function afficherSuivi(faites, total) {
    $("prog-faites").textContent = faites;
    $("prog-total").textContent = total;
    $("prog-barre").style.width = Math.round(100 * faites / total) + "%";
  }
  afficherSuivi(Object.keys(coche).length, Number($("prog-total").textContent));

  /* Le programme vit dans physio.html : on le relit plutôt que d'en garder une copie ici.
     Si la lecture échoue, la carte garde son texte de départ, qui reste un lien valable. */
  function afficherEtape(page) {
    var boites = page.querySelectorAll(".prog input[type='checkbox']");
    if (!boites.length) return;
    var faites = 0, suivante = null;
    Array.prototype.forEach.call(boites, function (b) {
      if (coche[b.id]) faites += 1;
      else if (!suivante) suivante = b;
    });
    afficherSuivi(faites, boites.length);

    if (!suivante) {
      $("etape-quand").textContent = "Programme terminé";
      $("etape-quoi").textContent = "Bravo, tout est coché !";
      $("etape-go").textContent = "Revoir le programme";
      return;
    }
    var label = page.querySelector("label[for='" + suivante.id + "']");
    var lien = label.querySelector("a");
    var jour = suivante.closest(".day");
    $("etape-quand").textContent = "Ta prochaine étape · Jour " + jour.querySelector(".day__n").textContent.slice(1);
    $("etape-quoi").textContent = label.textContent;
    if (lien) $("etape").href = lien.getAttribute("href");
  }

  if (window.fetch && window.DOMParser) {
    fetch("physio.html")
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (html) { afficherEtape(new DOMParser().parseFromString(html, "text/html")); })
      .catch(function (e) { console.warn("Programme non lu :", e); });
  }

  /* ---------------- Post-it ---------------- */
  var NOTE_KEY = "cahier-postit";
  var note = $("postit-texte");
  try { note.value = window.localStorage.getItem(NOTE_KEY) || ""; } catch (e) { /* stockage indisponible */ }
  note.addEventListener("input", function () {
    try { window.localStorage.setItem(NOTE_KEY, note.value); } catch (e) { /* stockage indisponible */ }
  });
})();
