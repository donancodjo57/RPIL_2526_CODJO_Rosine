// =============================================================================
// IFRI_MentorLink — logique frontend
// Envoie la recherche au backend Flask (/api/rechercher) et affiche les
// mentors compatibles renvoyes par l'algorithme de matching.
// =============================================================================

const form = document.getElementById("form-recherche");
const etatEl = document.getElementById("etat-recherche");
const resultatsEl = document.getElementById("resultats");
const tplCarte = document.getElementById("tpl-mentor-card");

const GAUGE_CIRCONFERENCE = 169.6; // 2 * PI * rayon(27)

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const matieres = document.getElementById("matieres").value.trim();
  const jour = document.getElementById("jour").value;
  const heure = document.getElementById("heure").value;
  const filiere = document.getElementById("filiere").value.trim();

  if (!matieres) {
    afficherEtat("Veuillez indiquer au moins une matière ou compétence.", true);
    return;
  }

  afficherEtat("Recherche des mentors compatibles…", false);
  resultatsEl.innerHTML = "";

  try {
    const reponse = await fetch("/api/rechercher", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ matieres, jour, heure, filiere }),
    });

    const donnees = await reponse.json();

    if (!reponse.ok) {
      afficherEtat(donnees.erreur || "Une erreur est survenue.", true);
      return;
    }

    afficherResultats(donnees);
  } catch (err) {
    afficherEtat("Impossible de contacter le serveur. Vérifiez que l'application Flask est démarrée.", true);
  }
});

function afficherEtat(message, estErreur) {
  etatEl.hidden = false;
  etatEl.textContent = message;
  etatEl.className = estErreur ? "etat etat--erreur" : "etat";
}

function afficherResultats(donnees) {
  const { nombre_resultats, resultats } = donnees;

  if (nombre_resultats === 0) {
    afficherEtat("", false);
    etatEl.hidden = true;
    resultatsEl.innerHTML = `
      <div class="vide">
        Aucun mentor compatible pour cette recherche.<br>
        Essayez une autre matière ou élargissez le créneau horaire.
      </div>`;
    return;
  }

  etatEl.hidden = true;
  resultatsEl.innerHTML = `<p class="resultats__meta">${nombre_resultats} mentor(s) compatible(s), triés par score</p>`;

  resultats.forEach((mentor) => {
    const carte = construireCarte(mentor);
    resultatsEl.appendChild(carte);
  });
}

function construireCarte(mentor) {
  const noeud = tplCarte.content.cloneNode(true);

  noeud.querySelector(".carte-mentor__nom").textContent = mentor.nom;
  noeud.querySelector(".carte-mentor__filiere").textContent = mentor.filiere;

  // Score / jauge circulaire
  const offset = GAUGE_CIRCONFERENCE - (GAUGE_CIRCONFERENCE * mentor.score) / 100;
  const gaugeFill = noeud.querySelector(".gauge__fill");
  gaugeFill.style.strokeDashoffset = offset;
  noeud.querySelector(".gauge__label").textContent = `${mentor.score}%`;

  // Matieres en commun
  const matieresEl = noeud.querySelector(".pastilles--matieres");
  mentor.matieres_communes.forEach((matiere) => {
    const span = document.createElement("span");
    span.textContent = matiere;
    matieresEl.appendChild(span);
  });

  // Disponibilites
  const dispoEl = noeud.querySelector(".pastilles--dispo");
  mentor.disponibilites.forEach((creneau) => {
    const span = document.createElement("span");
    span.textContent = `${creneau.jour} ${creneau.debut}–${creneau.fin}`;
    dispoEl.appendChild(span);
  });

  noeud.querySelector(".format-badge").textContent = mentor.format_mentorat;

  return noeud;
}
