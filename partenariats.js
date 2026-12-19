/* Pompio — formulaire de partenariat.
   Prépare un e-mail (lien mailto:) : rien n'est envoyé depuis ce site, aucune
   requête réseau, aucun cookie, aucun stockage. La saisie reste en mémoire
   dans la page et disparaît à sa fermeture. */
(function () {
  "use strict";
  var form = document.getElementById("partenariat");
  if (!form) return;
  var TO = form.getAttribute("data-to");
  var handedOver = false;
  var busy = false;
  var submitButton = document.getElementById("open");

  function field(name) { return form.elements[name]; }
  function value(name) { return (field(name).value || "").trim(); }
  function isEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); }
  function setError(id, input, text) {
    var el = document.getElementById(id);
    if (el) el.textContent = text || "";
    if (input) {
      if (text) input.setAttribute("aria-invalid", "true");
      else input.removeAttribute("aria-invalid");
    }
  }

  function request() {
    return {
      organisation: value("organisation"),
      name: value("name"),
      email: value("email"),
      website: value("website"),
      type: value("type"),
      zone: value("zone"),
      proposal: value("proposal")
    };
  }

  function body(r) {
    var lines = [
      "Bonjour,", "",
      "Je vous écris au sujet d’un partenariat avec Pompio.", "",
      "Organisation : " + r.organisation,
      "Contact : " + r.name,
      "E-mail : " + r.email
    ];
    if (r.website) lines.push("Site : " + r.website);
    lines.push("Type de partenariat : " + (r.type || "Non précisé"));
    if (r.zone) lines.push("Zone géographique : " + r.zone);
    lines.push("", "Proposition :", r.proposal, "");
    // Les zones de texte rendent « \n » : tous les sauts de ligne passent en CRLF.
    return lines.join("\n").replace(/\r?\n/g, "\r\n");
  }
  function subject(r) { return "[Pompio-web] Partenariat · " + r.organisation; }
  function fullMessage(r) {
    return "À : " + TO + "\r\nObjet : " + subject(r) + "\r\n\r\n" + body(r);
  }
  function mailto(r) {
    return "mailto:" + TO + "?subject=" + encodeURIComponent(subject(r)) +
      "&body=" + encodeURIComponent(body(r));
  }

  /* Contrôle : affiche les erreurs et donne le focus au premier champ à corriger. */
  function validate(needAck) {
    var r = request();
    var first = null;
    function check(ok, id, input, text) {
      setError(id, input, ok ? "" : text);
      if (!ok && !first) first = input;
    }
    check(r.organisation !== "", "e-organisation", field("organisation"), "À renseigner");
    check(r.name !== "", "e-name", field("name"), "À renseigner");
    check(isEmail(r.email), "e-email", field("email"), "Adresse e-mail à vérifier");
    check(r.type !== "", "e-type", field("type"), "Choisissez un type");
    check(r.proposal !== "", "e-proposal", field("proposal"), "À renseigner");
    if (needAck) check(field("ack").checked, "e-ack", field("ack"), "À cocher pour continuer");
    else setError("e-ack", field("ack"), "");
    if (first) first.focus();
    return first === null;
  }

  function say(text) { document.getElementById("status").textContent = text; }

  function copy(text, done) {
    function fallback() {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(area);
      done(ok);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    } else {
      fallback();
    }
  }

  /* Toute modification : le message n'est plus celui confié à la messagerie ;
     l'erreur du champ modifié disparaît. */
  function edited(e) {
    handedOver = false;
    var t = e.target;
    if (!t || !t.id) return;
    if (t.id === "proposal") {
      document.getElementById("count").textContent = t.value.length + " / 1200 caractères";
    }
    setError("e-" + t.id, t, "");
  }
  form.addEventListener("input", edited);
  form.addEventListener("change", edited);

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (busy || !validate(true)) return;
    busy = true;
    submitButton.setAttribute("aria-disabled", "true");
    window.location.href = mailto(request());
    handedOver = true;
    say("Votre messagerie devrait s’ouvrir avec le message. Relisez-le puis envoyez-le vous-même : ce site ne peut pas savoir s’il a été envoyé. Si rien ne s’ouvre, utilisez « Autres solutions » ci-dessous.");
    window.setTimeout(function () { busy = false; submitButton.removeAttribute("aria-disabled"); }, 1500);
  });

  document.getElementById("copy-address").addEventListener("click", function () {
    copy(TO, function (ok) { say(ok ? "Adresse copiée." : "Copie impossible. Utilisez le lien Contact en bas de page."); });
  });
  document.getElementById("copy-message").addEventListener("click", function () {
    if (!validate(false)) { say("Complétez les champs obligatoires pour copier le message."); return; }
    copy(fullMessage(request()), function (ok) {
      say(ok ? "Message copié, à coller dans votre messagerie." : "Copie impossible : sélectionnez et copiez le texte à la main.");
    });
  });

  submitButton.disabled = false;

  /* Quitter avec une saisie non transmise à la messagerie : demander confirmation. */
  window.addEventListener("beforeunload", function (e) {
    var r = request();
    var any = r.organisation || r.name || r.email || r.website || r.type || r.zone || r.proposal;
    if (any && !handedOver) { e.preventDefault(); e.returnValue = ""; }
  });
})();
