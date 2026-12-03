import html
STORE = "https://apps.apple.com/app/apple-store/id6810444787?pt=129434986&mt=8&ct=site"
HEAD = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Work+Sans:wght@400;600&display=swap">
<link rel="stylesheet" href="style.css"></head><body>
<header class="site"><div class="wrap"><a class="brand" href="index.html">Rodo<span>.</span></a><nav class="top"><a href="index.html">Conseils</a><a href="{store}">App Store</a></nav></div></header>
<main><div class="wrap">"""
CTA = """<div class="cta"><h2>Gardez tout ça sans y penser</h2>
<p>Rodo est le carnet d'entretien de votre voiture : rappels au bon kilométrage, historique des pièces et des prix, dossier de vente PDF. Gratuit sur iPhone et iPad.</p>
<a class="btn" href="{store}">Télécharger Rodo</a></div>"""
FOOT = """</div></main><footer class="site"><div class="wrap">Rodo — carnet d'entretien automobile. <a href="{store}">Disponible sur l'App Store</a> · <a href="support.html">Assistance</a> · <a href="confidentialite.html">Confidentialité</a></div></footer></body></html>"""

def page(fn, title, desc, h1, lede, body, cta=True):
    out = HEAD.format(title=html.escape(title), desc=html.escape(desc), store=STORE)
    out += f"<h1>{h1}</h1><p class=\"lede\">{lede}</p>{body}" + (CTA.format(store=STORE) if cta else "") + FOOT.format(store=STORE)
    open(fn, "w", encoding="utf-8").write(out)

page("vidange-quand-la-faire.html",
 "Vidange : à quel kilométrage et tous les combien de temps ? — Rodo",
 "Les repères pour savoir quand faire la vidange de sa voiture : kilométrage, durée, usage en ville ou par forte chaleur, et comment ne plus l'oublier.",
 "Vidange : à quel kilométrage, et tous les combien de temps ?",
 "Il n'existe pas de chiffre magique. Mais il existe des repères simples, et une règle qui évite la plupart des erreurs.",
 """<h2>La règle d'abord : le carnet du constructeur fait foi</h2>
<p>Chaque moteur a son propre intervalle, indiqué dans le carnet d'entretien ou le manuel de votre voiture. Les repères ci-dessous servent à vous situer, pas à remplacer cette consigne.</p>
<h2>Les repères habituels</h2>
<ul><li><strong>Moteur essence récent :</strong> en général entre 10 000 et 15 000 km, ou une fois par an.</li>
<li><strong>Moteur diesel :</strong> souvent le même ordre de grandeur, parfois plus court quand la voiture a un filtre à particules.</li>
<li><strong>Huile longue durée :</strong> certains constructeurs annoncent des intervalles plus longs. Ne les appliquez que s'ils figurent dans le carnet de votre modèle.</li></ul>
<h2>Pourquoi « ou une fois par an »</h2>
<p>L'huile vieillit même quand la voiture roule peu. Si vous faites moins de 10 000 km par an, c'est la durée, et non le kilométrage, qui décide.</p>
<h2>Quand raccourcir l'intervalle</h2>
<p>Certains usages fatiguent l'huile plus vite : petits trajets en ville où le moteur ne chauffe jamais complètement, embouteillages, grosse chaleur, routes poussiéreuses, remorquage. Dans ces cas, rapprochez la vidange, par exemple vers 7 500 à 10 000 km.</p>
<div class="note">Ce sont des repères généraux. En cas de doute, demandez à votre garagiste ce que recommande le constructeur pour votre modèle.</div>
<h2>Ne plus se tromper : tout noter, une fois</h2>
<p>L'erreur la plus fréquente n'est pas de choisir le mauvais intervalle, c'est de ne pas savoir quand la dernière vidange a été faite. Notez à chaque passage au garage la date et le kilométrage, et gardez la photo de la facture. Vous saurez toujours où vous en êtes, et vous éviterez de payer deux fois pour rien.</p>""")

page("calendrier-entretien-voiture.html",
 "Calendrier d'entretien d'une voiture : quoi faire et quand — Rodo",
 "Un calendrier d'entretien simple : pneus, huile, filtres, freins, liquides, courroie, batterie. Les repères habituels pour ne rien oublier.",
 "Calendrier d'entretien d'une voiture : quoi faire, et quand",
 "Un tableau de repères pour ne rien oublier. Les chiffres sont indicatifs : le carnet de votre voiture prime toujours.",
 """<div class="tbl"><table><thead><tr><th>Élément</th><th>Repère habituel</th><th>À savoir</th></tr></thead><tbody>
<tr><td>Pression des pneus</td><td>Une fois par mois, et avant un long trajet</td><td>Mesurez à froid, jamais juste après avoir roulé.</td></tr>
<tr><td>Niveaux</td><td>Une fois par mois</td><td>Huile, liquide de refroidissement, lave-glace.</td></tr>
<tr><td>Huile moteur et filtre à huile</td><td>10 000 à 15 000 km, ou 1 an</td><td>Plus souvent en ville, par forte chaleur ou sur routes poussiéreuses.</td></tr>
<tr><td>Filtre à air</td><td>15 000 à 30 000 km</td><td>Plus tôt si vous roulez dans la poussière.</td></tr>
<tr><td>Filtre d'habitacle</td><td>1 an environ</td><td>Il influence l'air et la climatisation.</td></tr>
<tr><td>Plaquettes de frein</td><td>Contrôle à chaque révision</td><td>Le remplacement dépend de l'usure et de votre conduite.</td></tr>
<tr><td>Liquide de frein</td><td>Tous les 2 ans environ</td><td>Il absorbe l'humidité avec le temps.</td></tr>
<tr><td>Liquide de refroidissement</td><td>Selon constructeur, souvent 4 à 5 ans</td><td>Vérifiez le niveau régulièrement l'été.</td></tr>
<tr><td>Courroie de distribution</td><td>Selon constructeur, souvent entre 100 000 et 150 000 km ou 5 à 10 ans</td><td>Ne la repoussez jamais : sa casse peut détruire le moteur.</td></tr>
<tr><td>Batterie</td><td>4 à 5 ans en moyenne</td><td>La forte chaleur l'use plus vite.</td></tr>
<tr><td>Pneus</td><td>Contrôle de l'usure et de l'âge</td><td>Surveillez les témoins d'usure et les fissures.</td></tr>
</tbody></table></div>
<div class="note">Ces repères sont généraux. Chaque modèle a ses propres intervalles, indiqués dans son carnet d'entretien.</div>
<h2>Les échéances qui ne sont pas mécaniques</h2>
<p>Pensez aussi aux dates : assurance, contrôle technique, carte grise. Elles se rappellent par le calendrier plutôt que par le kilométrage, et ce sont celles qu'on oublie le plus souvent.</p>""")

page("vendre-voiture-prouver-entretien.html",
 "Vendre sa voiture d'occasion : comment prouver son entretien — Rodo",
 "Ce que demande un acheteur d'occasion et comment montrer que votre voiture a été bien entretenue : historique daté, factures, papiers à jour, kilométrage cohérent.",
 "Vendre sa voiture d'occasion : comment prouver son entretien",
 "« Elle a toujours été bien entretenue » ne convainc personne. Ce qui convainc, c'est de pouvoir le montrer.",
 """<h2>Ce que cherche vraiment l'acheteur</h2>
<p>Un acheteur d'occasion a peur de deux choses : la panne cachée et le kilométrage qui ne correspond pas à l'état de la voiture. Tout ce que vous pouvez montrer pour lever ces doutes améliore votre position quand vient le moment de négocier.</p>
<h2>Les quatre preuves qui comptent</h2>
<ol><li><strong>Un historique daté :</strong> chaque entretien avec sa date, son kilométrage et les pièces changées.</li>
<li><strong>Les factures :</strong> une copie lisible vaut mieux qu'un souvenir. Photographiez-les au fur et à mesure.</li>
<li><strong>Des papiers à jour :</strong> carte grise, attestation d'assurance, justificatif de contrôle technique.</li>
<li><strong>Un kilométrage cohérent :</strong> des relevés réguliers dans le temps montrent une progression crédible.</li></ol>
<h2>Le problème du carnet papier</h2>
<p>Il se perd, se froisse, se tache, et personne ne peut vérifier qu'il est complet. Un dossier propre, daté et facile à lire rassure bien davantage.</p>
<h2>Comment présenter le dossier</h2>
<p>Mettez-le dans l'annonce plutôt que d'attendre qu'on vous le demande. Une annonce qui annonce « historique complet disponible » attire des acheteurs plus sérieux et fait gagner du temps aux deux côtés.</p>
<div class="note">Pour les formalités administratives de la vente elle-même, renseignez-vous auprès des services compétents : elles peuvent évoluer.</div>
<h2>Comment Rodo vous aide</h2>
<p>Rodo garde l'historique au fil de l'eau et génère en un tap un dossier PDF : entretiens, attestation de kilométrage, scans des documents. Le jour de la vente, il est déjà prêt.</p>""")


page("support.html",
 "Assistance — Rodo",
 "Besoin d'aide avec Rodo ? Contact, sauvegarde du garage, synchronisation iCloud et questions fréquentes.",
 "De l'aide pour votre garage.",
 "Rodo est un carnet d'entretien qui vit sur votre téléphone. Si quelque chose coince, deux minutes suffisent en général pour le résoudre.",
 """<h2>Nous contacter</h2>
<div class="note"><strong>mohamedberrada31@gmail.com</strong><br>Décrivez le souci, avec le modèle de votre iPhone et la version de Rodo (visible dans Réglages → À propos).<br><br><a class="btn" href="mailto:mohamedberrada31@gmail.com?subject=Assistance%20Rodo">Écrire un email</a></div>
<ul><li>Une réponse arrive en général sous 48h.</li><li>Une capture d'écran aide presque toujours à comprendre plus vite.</li></ul>
<h2>Questions fréquentes</h2>
<h3>Comment sauvegarder mon garage ?</h3>
<p>Depuis l'écran principal, ouvrez <code>Réglages → Compte &amp; sauvegarde</code> et touchez « Exporter ». Un fichier reprenant tout votre garage (voitures, historique, documents) est généré, à conserver où vous voulez.</p>
<h3>Comment retrouver mon garage sur un autre appareil ?</h3>
<p>Depuis <code>Réglages → Compte &amp; sauvegarde</code>, connectez-vous avec Apple. C'est entièrement facultatif : vos données se synchronisent alors via votre propre espace iCloud, jamais via un serveur de l'app.</p>
<h3>Rodo fonctionne-t-il sans connexion internet ?</h3>
<p>Oui, entièrement. La connexion n'est utile que si vous activez la synchronisation iCloud entre appareils.</p>
<h3>Comment changer le jour du check-day hebdomadaire ?</h3>
<p>Ouvrez l'écran Check-day, puis le menu <code>···</code> en haut à droite → « Personnaliser » : vous y choisissez le jour et les éléments à vérifier.</p>
<h3>J'ai supprimé une voiture par erreur, puis-je la récupérer ?</h3>
<p>Seule une sauvegarde exportée au préalable permet de la restaurer — voir la première question. Sans export, la suppression est définitive.</p>""",
 cta=False)

page("confidentialite.html",
 "Politique de confidentialité — Rodo",
 "Politique de confidentialité de Rodo : données locales par défaut, synchronisation iCloud facultative, autorisations demandées.",
 "Politique de confidentialité",
 "Dernière mise à jour · 13 septembre 2026",
 """<div class="note"><strong>Par défaut, rien ne quitte votre téléphone.</strong> Voitures, historique d'entretien, documents et photos restent uniquement dans l'app, sur cet appareil.</div>
<h2>Données locales</h2>
<p>Sans connexion à un compte, Rodo fonctionne entièrement en local : aucune donnée n'est envoyée où que ce soit, ni vers un serveur de l'éditeur, ni vers un tiers. Désinstaller l'app sans avoir exporté de sauvegarde efface ces données définitivement — c'est pour cette raison que Rodo propose un export manuel (<code>Réglages → Compte &amp; sauvegarde</code>).</p>
<h2>Synchronisation iCloud (facultative)</h2>
<p>En vous connectant avec Apple depuis les réglages de l'app, vous pouvez synchroniser votre garage entre vos appareils. Cette synchronisation passe exclusivement par <strong>votre propre espace iCloud personnel</strong> — jamais par un serveur appartenant à l'éditeur de Rodo ni à un tiers. L'éditeur n'a, à aucun moment, accès au contenu de cet espace.</p>
<p>Vous pouvez vous déconnecter à tout moment. Vos données restent alors sur l'appareil ; seule la synchronisation future s'arrête.</p>
<h2>Autorisations demandées</h2>
<p>Chacune de ces autorisations sert uniquement à la fonctionnalité correspondante, et peut être refusée sans empêcher le reste de l'app de fonctionner :</p>
<ul><li><strong>Appareil photo :</strong> scanner un compteur kilométrique, un numéro VIN, ou un document administratif.</li>
<li><strong>Notifications :</strong> vous prévenir d'une échéance d'entretien ou administrative à l'approche.</li>
<li><strong>Calendrier :</strong> ajouter, si vous l'activez, vos échéances administratives à votre calendrier personnel.</li></ul>
<h2>Ce que Rodo ne fait pas</h2>
<p>Aucun outil d'analyse d'usage, de suivi publicitaire ou de revente de données n'est intégré à l'app. Rodo ne contient aucune publicité.</p>
<h2>Contact</h2>
<p>Pour toute question sur cette politique ou vos données, écrivez à <strong>mohamedberrada31@gmail.com</strong>.</p>""",
 cta=False)

open("index.html","w",encoding="utf-8").write(
 HEAD.format(title="Conseils d'entretien automobile — Rodo", desc="Des conseils simples pour entretenir sa voiture : vidange, calendrier d'entretien, vente d'occasion.", store=STORE)
 + """<h1>Conseils d'entretien automobile</h1><p class="lede">Des repères clairs pour entretenir sa voiture, sans jargon.</p>
<div class="cards">
<a class="card" href="vidange-quand-la-faire.html"><strong>Vidange : à quel kilométrage ?</strong><span>Les repères, et quand raccourcir l'intervalle.</span></a>
<a class="card" href="calendrier-entretien-voiture.html"><strong>Calendrier d'entretien</strong><span>Quoi faire et quand, élément par élément.</span></a>
<a class="card" href="vendre-voiture-prouver-entretien.html"><strong>Vendre sa voiture d'occasion</strong><span>Comment prouver son entretien à l'acheteur.</span></a>
</div>""" + CTA.format(store=STORE) + FOOT.format(store=STORE))
