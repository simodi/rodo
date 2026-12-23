// Site Rodo : petites animations qui demandent du JavaScript. Sans lui, tout reste lisible (voir style.css).
document.documentElement.classList.add("js");
const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;

document.addEventListener("DOMContentLoaded", () => {
  // Récit de l'accueil : l'étape au centre de l'écran choisit la capture affichée dans le téléphone.
  const etapes = [...document.querySelectorAll(".step")];
  const ecrans = [...document.querySelectorAll(".sticky-phone .screen")];
  if (etapes.length && ecrans.length) {
    const montre = (i) => {
      etapes.forEach((e, j) => e.classList.toggle("on", j === i));
      ecrans.forEach((e, j) => e.classList.toggle("on", j === i));
    };
    montre(0);
    const io = new IntersectionObserver((entrees) => {
      entrees.forEach((en) => { if (en.isIntersecting) montre(+en.target.dataset.shot); });
    }, { rootMargin: "-45% 0px -45% 0px" });
    etapes.forEach((e) => io.observe(e));
  }

  // Compteur kilométrique : défile jusqu'à sa valeur la première fois qu'il apparaît.
  const nf = new Intl.NumberFormat(document.documentElement.lang === "en" ? "en-GB" : "fr-FR");
  document.querySelectorAll(".count[data-to]").forEach((el) => {
    if (calme) return;
    const fin = +el.dataset.to;
    const io = new IntersectionObserver(([en]) => {
      if (!en.isIntersecting) return;
      io.disconnect();
      const t0 = performance.now(), duree = 1600;
      const pas = (t) => {
        const p = Math.min(1, (t - t0) / duree), e = 1 - Math.pow(1 - p, 4);
        el.textContent = nf.format(Math.round(fin * e));
        if (p < 1) requestAnimationFrame(pas);
      };
      requestAnimationFrame(pas);
    }, { threshold: 0.5 });
    io.observe(el);
  });

  // Papiers : sélecteur France / Maroc. Le pays de départ vient de l'adresse (#maroc) ou du fuseau horaire de l'appareil ;
  // rien n'est envoyé ni enregistré, comme le promettent les mentions légales.
  const choix = document.getElementById("choix-pays");
  if (choix) {
    const boutons = [...choix.querySelectorAll("button")], pays = boutons.map((b) => b.dataset.pays);
    const montre = (p) => {
      boutons.forEach((b) => b.setAttribute("aria-pressed", b.dataset.pays === p));
      pays.forEach((q) => { document.getElementById(q).hidden = q !== p; });
    };
    const adresse = () => pays.find((p) => location.hash === `#${p}`);
    const fuseau = Intl.DateTimeFormat().resolvedOptions().timeZone;
    choix.hidden = false;
    choix.parentElement.classList.add("choisi");
    montre(adresse() || (fuseau === "Africa/Casablanca" || fuseau === "Africa/El_Aaiun" ? "maroc" : "france"));
    boutons.forEach((b) => b.addEventListener("click", () => montre(b.dataset.pays)));
    const suit = () => { const p = adresse(); if (p) { montre(p); document.getElementById("conseils").scrollIntoView(); } };
    addEventListener("hashchange", suit);
    suit();
  }

  // Vignette : montant selon la puissance et le carburant (même barème que le tableau de l'article).
  const calcul = document.getElementById("calcul-vignette");
  if (calcul) {
    const bareme = [["350", "700"], ["650", "1\u202f500"], ["3\u202f000", "6\u202f000"], ["8\u202f000", "20\u202f000"]];
    const cv = document.getElementById("v-cv"), carb = document.getElementById("v-carb");
    const note = calcul.querySelector(".resultat span"), delai = note.textContent;
    const maj = () => {
      const electrique = carb.value === "2";
      document.getElementById("v-montant").textContent = electrique ? "Exonérée" : `${bareme[cv.value][carb.value]}\u00a0DH`;
      note.textContent = electrique ? "pas de vignette à payer" : delai;
    };
    cv.addEventListener("change", maj); carb.addEventListener("change", maj);
    maj(); calcul.hidden = false;
  }

  // Articles : le sommaire suit la lecture.
  const liens = [...document.querySelectorAll(".toc a")];
  if (liens.length) {
    const par = new Map(liens.map((a) => [a.getAttribute("href").slice(1), a]));
    const io = new IntersectionObserver((entrees) => {
      entrees.forEach((en) => {
        if (!en.isIntersecting) return;
        liens.forEach((a) => a.classList.remove("on"));
        par.get(en.target.id)?.classList.add("on");
      });
    }, { rootMargin: "0px 0px -70% 0px" });
    par.forEach((_, id) => { const h = document.getElementById(id); if (h) io.observe(h); });
  }
});
