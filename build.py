"""Générateur du site Rodo (https://simodi.github.io/rodo/) : toutes les pages HTML, le plan du site et la page 404.

Usage : python3 build.py   (puis python3 assets.py si les images changent)

Ce que chaque page reçoit automatiquement (audit du 3 décembre 2026) :
- adresse canonique, image de partage (WhatsApp, Facebook, X), icônes, bannière App Store de Safari sur iPhone ;
- typographie française : espaces insécables avant « : ; ? ! », dans « » et dans les nombres (« 15 000 km » ne se
  coupe plus en fin de ligne sur téléphone) — voir `fr()` ;
- date de mise à jour et liens « À lire aussi » sur les articles ; données structurées (schema.org) pour Google ;
- versions anglaises de l'assistance et de la confidentialité, liées par hreflang : la fiche App Store anglaise y renvoie.
Les liens vers l'App Store portent la source de campagne « site » (voir marketing/canaux/liens_campagne.md).
Chaque article a sa propre image de partage (og/<article>-<empreinte>.jpg, voir `image_article`).
Le fichier google17242706e8476a79.html prouve à Google Search Console que le site est à nous : ne jamais le supprimer.
"""
import datetime, glob, hashlib, html, json, os, re, subprocess

BASE = "https://simodi.github.io/rodo/"
APP_ID = "6810444787"
STORE = f"https://apps.apple.com/app/apple-store/id{APP_ID}?pt=129434986&amp;mt=8&amp;ct=site"
AUJOURDHUI = datetime.date.today().isoformat()
# Date de mise à jour réelle de chaque page (audit SEO du 3 décembre 2026) : avant, toutes les pages prenaient la date du
# dernier build, même sans changement, ce que Google finit par ignorer. dates.json garde pour chaque page l'empreinte de son
# contenu et la date où il a changé pour la dernière fois ; une page ne change de date que si son texte change.
# Une page absente du registre (nouvel article) prend la date passée en paramètre, sinon celle du jour.
DATES_FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dates.json")
DATES = json.load(open(DATES_FICHIER, encoding="utf-8")) if os.path.exists(DATES_FICHIER) else {}


def date_reelle(fn, *contenu, defaut=None):
    empreinte = hashlib.md5(json.dumps(contenu, ensure_ascii=False).encode()).hexdigest()
    connue = DATES.get(fn)
    if connue is None:
        DATES[fn] = {"empreinte": empreinte, "date": defaut or AUJOURDHUI}
    elif connue["empreinte"] != empreinte:
        DATES[fn] = {"empreinte": empreinte, "date": AUJOURDHUI}
    return DATES[fn]["date"]


CONFIDENTIALITE_MAJ = "2026-12-03"     # à changer à la main quand le texte de la politique change (dates.json suit aussi)
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
# Polices hébergées sur le site (fonts/, licence OFL, téléchargées depuis Google Fonts le 3 décembre 2026) : plus aucune
# requête vers Google à chaque visite (adresse IP du visiteur), et un affichage plus rapide. @font-face dans style.css.
# Texte en police système (SF Pro sur iPhone et Mac, comme l'app) ; Fraunces reste celle du logo.
FONTS = '<link rel="preload" href="fonts/fraunces-600.woff2" as="font" type="font/woff2" crossorigin>'
# L'adresse de contact, encodée en entités HTML : lisible pour le visiteur, plus difficile à ramasser pour les robots à spam.
MAIL = "mohamedberrada31@gmail.com"
MAIL_HTML = "".join(f"&#{ord(c)};" for c in MAIL)

# ---------------------------------------------------------------------------------------------------------------
# Pictogrammes des articles, dessinés au trait (viewBox 64 × 64) d'après les symboles courants des voitures : le lecteur
# reconnaît le bouton ou le voyant de sa propre voiture. Les formes exactes varient selon les marques, ce que chaque
# article rappelle sous les pictogrammes.
# ---------------------------------------------------------------------------------------------------------------
_CAISSE = '<path d="M6 42v-5c0-2.5 1.6-4.2 4-4.6l6-1.2 6.5-9.4c1-1.4 2.6-2.3 4.4-2.3h12.6c1.8 0 3.4.9 4.4 2.3l6.1 9.4 3.4.8c2 .5 3.6 2.3 3.6 4.4V42"/><path d="M6 42h52"/>'
_PAREBRISE = '<path d="M8 46c15-6 33-6 48 0L50 20c-11-4-25-4-36 0z"/>'
_DOC = '<path d="M16 6h22l10 10v42H16z"/><path d="M38 6v10h10"/>'
PICTOS = {
    "PICTO_RECIRC": _CAISSE + '<path d="M38 37.5c3-1.2 4.4-4 3.2-6.6-1.4-3.2-6-4.6-10.4-3.2-4.2 1.4-6.4 5-5 8"/><path d="M22.4 32.8l3.4 3.2 3.4-3.6"/>',
    "PICTO_AIR": _CAISSE + '<path d="M2 20h12c4 0 6.5 2.2 7.6 6l2.6 9"/><path d="M20 33.2l4.4 3.6 3.6-4.4"/>',
    "PICTO_CLIM": '<path d="M32 8v48M11.2 20l41.6 24M11.2 44l41.6-24"/><path d="M26 10.5l6 5 6-5M26 53.5l6-5 6 5M10 27.2l7.6-1.4-2.6-7.2M54 36.8l-7.6 1.4 2.6 7.2M15 45.2l2.6-7.2-7.6-1.4M49 18.8l-2.6 7.2 7.6 1.4"/>',
    "PICTO_PAREBRISE": _PAREBRISE + '<path d="M22 56c-3-4 3-7 0-11s3-7 0-11-3-6 0-10M32 56c-3-4 3-7 0-11s3-7 0-11-3-6 0-10M42 56c-3-4 3-7 0-11s3-7 0-11-3-6 0-10"/><path d="M19 27l3-4.5 3 4.5M29 27l3-4.5 3 4.5M39 27l3-4.5 3 4.5"/>',
    # Entretien
    "huile": '<path d="M6 28h12v8H6z"/><path d="M18 26h24l16-6-14 18H18z"/><path d="M28 26v-5M24 21h8"/><path d="M57 30c-2.5 3.5-2.5 6 0 7s2.5-3.5 0-7z"/>',
    "cle": '<path d="M42 8a13 13 0 0 0-12 17.5L9.5 46a5.2 5.2 0 0 0 7.4 7.4L37.5 33A13 13 0 0 0 55 21l-8 8-7-1.5L38.5 20.5l8-8A13 13 0 0 0 42 8z"/>',
    "soleil": '<circle cx="32" cy="32" r="10"/><path d="M32 6v8M32 50v8M6 32h8M50 32h8M13.6 13.6l5.7 5.7M44.7 44.7l5.7 5.7M13.6 50.4l5.7-5.7M44.7 19.3l5.7-5.7"/>',
    "chaleur": '<path d="M27 12a5 5 0 0 1 10 0v26a10 10 0 1 1-10 0z"/><path d="M32 24v20"/><path d="M44 16h6M44 24h6M44 32h6"/>',
    "traces": _PAREBRISE + '<path d="M16 42c5-9 12-14 22-15M22 43c4-7 10-10 18-11M30 44c3-4 7-6 12-7"/>',
    "bruit": _PAREBRISE + '<path d="M34 43L20 25"/><path d="M42 26a6 6 0 0 1 0 8M47 22a12 12 0 0 1 0 16"/>',
    "gouttes": _PAREBRISE + '<path d="M22 30c-2 3-2 5 0 6s2-3 0-6zM34 26c-2 3-2 5 0 6s2-3 0-6zM40 36c-2 3-2 5 0 6s2-3 0-6zM27 38c-2 3-2 5 0 6s2-3 0-6z"/>',
    "carte_grise": _DOC + '<path d="M22 26h20M22 34h20M22 42h10"/><path d="M36 42h6"/>',
    "paiement": '<path d="M21 6h22a4 4 0 0 1 4 4v44a4 4 0 0 1-4 4H21a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z"/><path d="M28 12h8"/><path d="M24 33l6 6 11-12"/>',
    "recu": '<path d="M16 6h32v52l-5.3-4-5.3 4-5.4-4-5.3 4-5.4-4-5.3 4z"/><path d="M23 18h18M23 26h18M23 34h10"/><path d="M35 42h6"/>',
    "historique": '<path d="M18 10h28v48H18z"/><path d="M26 6h12v8H26z"/><path d="M24 26h4M32 26h8M24 36h4M32 36h8M24 46h4M32 46h8"/>',
    "papiers": _DOC + '<path d="M24 36l6 6 11-13"/>',
    "compteur": '<path d="M10 46a22 22 0 1 1 44 0"/><path d="M32 46l11-13"/><circle cx="32" cy="46" r="2.5"/><path d="M15 32l4 2M32 24v4M49 32l-4 2"/><path d="M20 54h24"/>',
    "pneu": '<circle cx="32" cy="32" r="24"/><circle cx="32" cy="32" r="11"/><path d="M32 8v6M32 50v6M8 32h6M50 32h6M15 15l4 4M45 45l4 4M15 49l4-4M45 19l4-4"/>',
    "niveaux": '<path d="M32 6C24 18 16 27 16 37a16 16 0 0 0 32 0C48 27 40 18 32 6z"/><path d="M22 38h20"/>',
    "filtre_air": '<path d="M8 18h48v28H8z"/><path d="M12 46l4-28 4 28 4-28 4 28 4-28 4 28 4-28 4 28 4-28 4 28"/>',
    "ventilateur": '<circle cx="32" cy="32" r="4"/><path d="M32 28c-1-10 3-18 10-17 6 1 5 10-6 18M36 33c9-4 18-2 18 5s-9 7-17-2M29 35c-6 8-14 11-18 5s3-11 15-7"/>',
    "frein": '<circle cx="30" cy="36" r="19"/><circle cx="30" cy="36" r="6"/><path d="M39 13a25 25 0 0 1 14 14"/><path d="M42 7a31 31 0 0 1 15 15"/>',
    "liquide": '<path d="M26 8h12v6H26z"/><path d="M24 14h16l4 8v34H20V22z"/><path d="M20 38c4-3 8 3 12 0s8 3 12 0"/>',
    "refroidissement": '<path d="M28 8a4 4 0 0 1 8 0v26a8 8 0 1 1-8 0z"/><path d="M36 16h6M36 24h6"/><path d="M6 52c4-3 8 3 13 0s8 3 13 0 8 3 13 0 8 3 13 0"/>',
    "courroie": '<circle cx="20" cy="42" r="11"/><circle cx="46" cy="20" r="8"/><circle cx="20" cy="42" r="3"/><circle cx="46" cy="20" r="2.5"/><path d="M11 36L40 14M28 50l25-25"/>',
    "batterie": '<path d="M8 20h48v34H8z"/><path d="M16 14h8v6M40 14h8v6"/><path d="M15 36h10M20 31v10M39 36h10"/>',
    "essuie_glace": _PAREBRISE + '<path d="M32 46L16 26"/><path d="M14 30a24 24 0 0 1 30-8"/>',
    "usure": '<path d="M18 6h28v52H18z"/><path d="M18 14l14 7 14-7M18 27l14 7 14-7M18 40l14 7 14-7"/>',    # Contrôle technique
    "phare": '<path d="M30 14c13 0 24 8 24 18s-11 18-24 18z"/><path d="M8 20h15M8 28h15M8 36h15M8 44h15"/>',
    "impact": _PAREBRISE + '<circle cx="34" cy="32" r="2"/><path d="M34 32l-7-6M34 32l8-5M34 32l-5 8M34 32l9 6"/>',
    "moteur": '<path d="M16 26h6v-6h16v6h6l6 6h4v14h-4l-6 6H26l-4-4h-6z"/><path d="M8 30v16M16 38H8"/><path d="M30 20v-6M24 14h12"/>',
    "ceinture": '<circle cx="30" cy="12" r="5"/><path d="M20 58V30a10 10 0 0 1 20 0v28"/><path d="M18 22l26 32"/>',
    "delai": _DOC + '<circle cx="32" cy="38" r="9"/><path d="M32 33v5l3.5 3"/>',
    "danger": '<path d="M32 8L58 54H6z"/><path d="M32 24v14M32 45v1"/>',
}


def tuile(cle, legende, etat="", cls="on"):
    """Bouton ou voyant dessiné : `cls` vaut on (bouton allumé), off (éteint), rouge ou orange (témoin du tableau de bord),
    ou neutre (simple pictogramme, sans voyant)."""
    b = f"<b>{etat}</b>" if etat else ""
    return (f'<figure class="bouton {cls}"><svg viewBox="0 0 64 64" aria-hidden="true">{PICTOS[cle]}</svg><i class="voyant"></i>'
            f'<figcaption>{legende}{b}</figcaption></figure>')


def mini(cle):
    """Petit pictogramme en tête d'une ligne de tableau (calendrier d'entretien)."""
    return f'<svg class="mini" viewBox="0 0 64 64" aria-hidden="true">{PICTOS[cle]}</svg>'

PAGES = []          # articles déclarés par article(), écrits par write_articles() une fois tous connus (liens croisés)


def date_fr(iso):
    a, m, j = iso.split("-")
    return f"{int(j)}{'er' if j == '01' else ''} {MOIS[int(m) - 1]} {a}"


NBSP, NNBSP = " ", " "


def fr(markup):
    """Typographie française, appliquée au texte seulement (jamais à l'intérieur des balises ni des attributs)."""
    def texte(t):
        t = re.sub(r" ([:;?!»])", lambda m: (NBSP if m.group(1) in ":»" else NNBSP) + m.group(1), t)
        t = t.replace("« ", "«" + NBSP)
        t = re.sub(r"(\d) (\d{3})\b", r"\1" + NNBSP + r"\2", t)
        t = re.sub(r"(\d) (\d{3})\b", r"\1" + NNBSP + r"\2", t)          # deux passes : « 1 000 000 »
        t = re.sub(r"(\d) (km|DH|CV|ans?|mois|h)\b", r"\1" + NBSP + r"\2", t)
        t = t.replace(" %", NNBSP + "%")
        return t
    parts = re.split(r"(<[^>]+>)", markup)
    return "".join(p if p.startswith("<") else texte(p) for p in parts)


def head(fn, title, desc, lang="fr", alt=None, jsonld=None, og_type="article", image="og-image.jpg"):
    url = BASE + ("" if fn == "index.html" else fn)
    alt_links = ""
    if alt:   # alt = {"fr": "support.html", "en": "support-en.html"}
        racine = lambda f: BASE + ("" if f == "index.html" else f)
        alt_links = "".join(f'<link rel="alternate" hreflang="{l}" href="{racine(f)}">' for l, f in alt.items())
        alt_links += f'<link rel="alternate" hreflang="x-default" href="{racine(alt["fr"])}">'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    e = html.escape
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">{alt_links}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{'fr_FR' if lang == 'fr' else 'en_GB'}"><meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id={APP_ID}, affiliate-data=ct=site&amp;pt=129434986"><meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
{FONTS}<link rel="stylesheet" href="style.css"><script src="site.js" defer></script>{ld}</head><body>"""


def header(lang="fr", switch=None):
    """Bandeau pleine largeur. Ouvre <main> : chaque page pose ensuite ses propres bandes (`band`) et colonnes (`wrap`),
    pour occuper tout l'écran d'un ordinateur au lieu d'une colonne de 720 px bordée de noir. Les conseils n'existent qu'en
    français : la version anglaise n'a donc pas ce lien, et son logo ramène à l'accueil anglais."""
    accueil = "index.html" if lang == "fr" else "index-en.html"
    conseils = '<a class="nav-tips" href="index.html#conseils">Conseils</a>' if lang == "fr" else ""
    aide = ("Assistance", "support.html") if lang == "fr" else ("Support", "support-en.html")
    sw = f'<a href="{switch[1]}" hreflang="{switch[0]}" lang="{switch[0]}">{"English" if switch[0] == "en" else "Français"}</a>' if switch else ""
    return (f'<header class="site"><div class="wrap"><a class="brand" href="{accueil}">Rodo<span>.</span></a>'
            f'<nav class="top">{conseils}<a href="{aide[1]}">{aide[0]}</a>{sw}'
            f'<a class="nav-btn" href="{STORE}">App Store</a></nav></div></header><main>')


def footer(lang="fr"):
    if lang == "en":
        liens = (f'<a href="{STORE}">App Store</a><a href="support-en.html">Support</a><a href="privacy.html">Privacy</a>', "Car maintenance log for iPhone and iPad.")
    else:
        liens = (f'<a href="{STORE}">App Store</a><a href="support.html">Assistance</a><a href="confidentialite.html">Confidentialité</a>'
                 f'<a href="mentions-legales.html">Mentions légales</a>', "Le carnet d'entretien de votre voiture, sur iPhone et iPad.")
    return (f'</main><footer class="site"><div class="wrap foot"><div><a class="brand" href="{"index-en.html" if lang == "en" else "index.html"}">Rodo<span>.</span></a>'
            f'<p>{liens[1]}</p></div><nav class="foot-links">{liens[0]}</nav></div></footer></body></html>')


def toc(body):
    """Ajoute un identifiant à chaque <h2> du corps et renvoie (corps, sommaire) : le sommaire remplit la colonne de
    droite sur ordinateur."""
    titres = []
    def ancre(m):
        texte = re.sub(r"<[^>]+>", "", m.group(1))
        ident = re.sub(r"[^a-z0-9]+", "-", texte.lower().translate(str.maketrans("àâäéèêëîïôöùûüç’'", "aaaeeeeiioouuuc--"))).strip("-")[:48]
        titres.append((ident, texte))
        return f'<h2 id="{ident}">{m.group(1)}</h2>'
    body = re.sub(r"<h2>(.*?)</h2>", ancre, body)
    return body, titres


def mise_en_page(h1, lede, body, meta="", lang="fr", aside_app=True):
    """Bande de titre pleine largeur, puis texte (65 caractères par ligne au plus, pour rester lisible) et colonne
    latérale : sommaire et rappel de l'app, collée en haut de l'écran pendant la lecture."""
    body, titres = toc(body)
    som_titre = "Dans cet article" if lang == "fr" else "On this page"
    sommaire = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in titres)
    app = ""
    if aside_app:
        app = (f'<div class="side-app"><img src="img/garage.jpg" alt="" width="300" height="652" loading="lazy">'
               + ('<p><strong>Rodo</strong>, le carnet d\'entretien de votre voiture. Gratuit sur iPhone et iPad.</p>' if lang == "fr"
                  else '<p><strong>Rodo</strong>, the maintenance log for your car. Free on iPhone and iPad.</p>')
               + f'<a class="btn" href="{STORE}">{"Télécharger" if lang == "fr" else "Download"}</a></div>')
    aside = f'<aside class="side"><div class="sticky">' + (f'<p class="label">{som_titre}</p><ol class="toc">{sommaire}</ol>' if titres else "") + app + '</div></aside>'
    return (f'<div class="progress" aria-hidden="true"></div><section class="band-head"><div class="wrap"><h1>{h1}</h1>{meta}<p class="lede">{lede}</p></div></section>'
            f'<div class="wrap article-layout"><article class="prose">{body}</article>{aside}</div>')


CTA = f"""<div class="cta"><h2 class="cta-title">Gardez tout ça sans y penser</h2>
<p>Rodo est le carnet d'entretien de votre voiture : rappels d'entretien, historique des pièces et des prix, dépenses par poste, documents scannés et dossier de vente PDF. Gratuit sur iPhone et iPad.</p>
<a class="btn" href="{STORE}">Télécharger Rodo</a></div>"""

# Image de partage propre à chaque article (WhatsApp, Facebook, X, Google Discover) : le titre et le pictogramme du sujet,
# au lieu de la même image générique pour tout le site. Le lecteur reconnaît le sujet avant même de lire le lien.
# Le nom du fichier porte une empreinte du contenu : un titre modifié donne un nouveau nom, que WhatsApp et Facebook
# rechargent au lieu de garder l'ancienne image en cache. Rendu par Chrome sans fenêtre, seulement si l'image manque.
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PICTO_ARTICLE = {"assurance-auto-maroc.html": "papiers", "courroie-de-distribution.html": "courroie", "controle-technique.html": "phare", "vignette-maroc-2027.html": "recu", "buee-pare-brise.html": "PICTO_PAREBRISE",
                 "essuie-glaces-quand-changer.html": "essuie_glace", "vidange-quand-la-faire.html": "huile",
                 "calendrier-entretien-voiture.html": "cle", "vendre-voiture-prouver-entretien.html": "historique",
                 "freins-plaquettes-usure.html": "frein", "pneus-quand-changer.html": "pneu"}


def image_article(fn, h1):
    ici = os.path.dirname(os.path.abspath(__file__))
    picto = PICTOS[PICTO_ARTICLE.get(fn, "cle")]
    titre = fr(html.escape(h1, quote=False))
    page = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face{{font-family:Fraunces;src:url(fonts/fraunces-600.woff2)}}
*{{margin:0;box-sizing:border-box}}html,body{{width:1200px;height:630px;overflow:hidden;background:#000}}
.b{{position:relative;width:1200px;height:630px;padding:80px 0 0 90px;color:#f5f5f7;font-family:-apple-system,'SF Pro Display',system-ui,sans-serif;
background:radial-gradient(760px 560px at 82% 46%,#2a2417 0%,#000 68%)}}
.brand{{font-family:Fraunces,serif;font-weight:600;font-size:44px}}.brand span{{color:#c6a664}}
.k{{margin-top:58px;font-size:24px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#c6a664}}
h1{{margin-top:18px;width:640px;font-size:58px;line-height:1.08;font-weight:700;letter-spacing:-.02em;text-wrap:balance}}
.t{{position:absolute;right:110px;top:165px;width:300px;height:300px;border-radius:72px;background:linear-gradient(160deg,#2a2a2e,#141416);
border:2px solid #3a3a40;box-shadow:inset 0 2px 0 rgba(255,255,255,.07),0 40px 120px rgba(198,166,100,.22)}}
.t i{{position:absolute;top:28px;left:50%;transform:translateX(-50%);width:62px;height:10px;border-radius:5px;background:#c6a664;box-shadow:0 0 26px #c6a664}}
.t svg{{position:absolute;inset:58px;width:184px;height:184px;fill:none;stroke:#f5f5f7;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}}
.u{{position:absolute;left:90px;bottom:64px;font-size:24px;color:#8d8d93}}
</style></head><body><div class="b"><div class="brand">Rodo<span>.</span></div><div class="k">Conseil auto</div><h1>{titre}</h1>
<div class="t"><i></i><svg viewBox="0 0 64 64">{picto}</svg></div><div class="u">simodi.github.io/rodo</div></div></body></html>"""
    empreinte = hashlib.md5(page.encode()).hexdigest()[:8]
    nom = f"og/{fn[:-5]}-{empreinte}.jpg"
    if not os.path.exists(os.path.join(ici, nom)):
        os.makedirs(os.path.join(ici, "og"), exist_ok=True)
        for ancien in glob.glob(os.path.join(ici, "og", f"{fn[:-5]}-*.jpg")):
            os.remove(ancien)
        tmp = os.path.join(ici, "_og_article.html")
        open(tmp, "w", encoding="utf-8").write(page)
        png = os.path.join(ici, "_og_article.png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--window-size=1200,630", "--virtual-time-budget=5000", f"--screenshot={png}", f"file://{tmp}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        from PIL import Image                    # seulement quand une image est à refaire
        # WhatsApp n'affiche pas l'aperçu d'une image de plus de 300 Ko : JPEG.
        Image.open(png).convert("RGB").save(os.path.join(ici, nom), "JPEG", quality=86, optimize=True, progressive=True)
        os.remove(tmp); os.remove(png)
    return nom


# Articles : fichier → (titre court, résumé) ; sert aux cartes de l'accueil et aux liens « À lire aussi ».
ARTICLES = {}


def article(fn, title, desc, h1, lede, body, short, summary, related, date=None, publie="2026-10-01"):
    ARTICLES[fn] = (short, summary)
    jsonld = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
              "datePublished": publie, "dateModified": date, "inLanguage": "fr",
              "author": {"@type": "Organization", "name": "Rodo"}, "publisher": {"@type": "Organization", "name": "Rodo"},
              "image": BASE + "og-image.jpg", "mainEntityOfPage": BASE + fn}   # image remplacée à l'écriture
    PAGES.append((fn, date, related, h1, lede, body, title, desc, jsonld))


def write_articles():
    for fn, date, related, h1, lede, body, title, desc, jsonld in PAGES_ARTICLES():
        date = date_reelle(fn, title, desc, h1, lede, body, related, defaut=date)
        jsonld["dateModified"] = date
        liens = "".join(f'<a class="card" href="{r}"><strong>{ARTICLES[r][0]}</strong><span>{ARTICLES[r][1]}</span></a>' for r in related)
        contenu = body + CTA + f'<h2 class="also">À lire aussi</h2><div class="cards">{liens}</div>'
        image = image_article(fn, h1)
        jsonld["image"] = BASE + image
        out = (head(fn, title, desc, jsonld=jsonld, image=image) + header() +
               fr(mise_en_page(h1, lede, contenu, meta=f'<p class="meta">Mis à jour le {date_fr(date)}</p>')) + footer())
        open(fn, "w", encoding="utf-8").write(out)
        SITEMAP.append((fn, date))


def PAGES_ARTICLES():
    return [p for p in PAGES if p[0] in ARTICLES]


SITEMAP = []


def simple(fn, title, desc, h1, lede, body, lang="fr", alt=None, switch=None, date=None):
    date = date_reelle(fn, title, desc, h1, lede, body, defaut=date)
    page = mise_en_page(h1, lede, body, lang=lang)
    out = head(fn, title, desc, lang=lang, alt=alt, og_type="website") + header(lang, switch) + (fr(page) if lang == "fr" else page) + footer(lang)
    open(fn, "w", encoding="utf-8").write(out)
    SITEMAP.append((fn, date))


# ---------------------------------------------------------------------------------------------------------------
# Articles
# ---------------------------------------------------------------------------------------------------------------

article("vignette-maroc-2027.html",
 "Vignette 2027 au Maroc : montants et date limite — Rodo",
 "Vignette 2027 au Maroc : à payer du 1er au 31 janvier. Les montants selon la puissance fiscale et le carburant, et comment payer en ligne.",
 "Vignette 2027 au Maroc : montants, date limite et paiement",
 "La vignette (taxe spéciale annuelle sur les véhicules) se paie chaque année en janvier. Voici les repères pour la payer à temps, sans file d'attente.",
 """<div class="note"><strong>À retenir :</strong> paiement du 1er au 31 janvier 2027. Après cette date, une majoration s'applique.</div>
<h2>Combien coûte la vignette ?</h2>
<p>Le montant dépend de deux informations écrites sur votre carte grise : la <strong>puissance fiscale</strong> (en chevaux fiscaux, CV) et le <strong>carburant</strong>. Voici le barème appliqué ces dernières années pour une voiture de particulier :</p>
<div class="tbl"><table class="cartes"><thead><tr><th>Puissance fiscale</th><th>Essence</th><th>Diesel</th></tr></thead><tbody>
<tr><td data-label="Puissance">Moins de 8 CV</td><td data-label="Essence">350 DH</td><td data-label="Diesel">700 DH</td></tr>
<tr><td data-label="Puissance">8 à 10 CV</td><td data-label="Essence">650 DH</td><td data-label="Diesel">1 500 DH</td></tr>
<tr><td data-label="Puissance">11 à 14 CV</td><td data-label="Essence">3 000 DH</td><td data-label="Diesel">6 000 DH</td></tr>
<tr><td data-label="Puissance">15 CV et plus</td><td data-label="Essence">8 000 DH</td><td data-label="Diesel">20 000 DH</td></tr>
</tbody></table></div>
<p>Les voitures 100 % électriques en sont exonérées. Pour les hybrides, les informations publiées se contredisent : vérifiez votre cas sur le site officiel avant de payer.</p>
<div class="note"><strong>Et en 2027 ?</strong> Le projet de loi de finances 2027 ne touche pas à ce barème : il ajoute seulement des exonérations pour des organismes précis (Coupe du monde 2030 notamment). La loi doit encore être votée définitivement et publiée avant le 31 décembre. Le montant exact de votre voiture s'affiche au moment du paiement sur le site officiel : c'est lui qui fait foi.</div>
<h2>Quand la payer ?</h2>
<ul><li><strong>Voiture déjà en circulation :</strong> du 1er au 31 janvier de chaque année.</li>
<li><strong>Voiture neuve mise en circulation dans l'année :</strong> dans un délai qui court à partir de la carte grise. Renseignez-vous au moment de l'achat.</li></ul>
<figure class="mois" aria-label="Janvier 2027 : paiement du 1er au 31"><figcaption><strong>Janvier 2027</strong><span>Paiement sans majoration</span></figcaption><div class="jours"><b>L</b><b>M</b><b>M</b><b>J</b><b>V</b><b>S</b><b>D</b><span class="vide"></span><span class="vide"></span><span class="vide"></span><span class="vide"></span><span class="ok">1</span><span class="ok">2</span><span class="ok">3</span><span class="ok">4</span><span class="ok">5</span><span class="ok">6</span><span class="ok">7</span><span class="ok">8</span><span class="ok">9</span><span class="ok">10</span><span class="ok">11</span><span class="ok">12</span><span class="ok">13</span><span class="ok">14</span><span class="ok">15</span><span class="ok">16</span><span class="ok">17</span><span class="ok">18</span><span class="ok">19</span><span class="ok">20</span><span class="ok">21</span><span class="ok">22</span><span class="ok">23</span><span class="ok">24</span><span class="ok">25</span><span class="ok">26</span><span class="ok">27</span><span class="ok">28</span><span class="ok">29</span><span class="ok">30</span><span class="ok fin">31</span></div><p class="apres">1er février : pénalité et majoration</p></figure>
<p>Attention : en 2027, le <strong>31 janvier tombe un dimanche</strong>. N'attendez pas le dernier week-end, quand les sites de paiement sont les plus chargés.</p>
<p>Payer en retard coûte plus cher : une pénalité et une majoration s'ajoutent au montant, de l'ordre de <strong>10 % dès février</strong> selon les guides consultés, puis un peu plus chaque mois. Le plus simple est de ne pas dépasser le 31 janvier.</p>
<h2>Comment la payer ?</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("carte_grise", "Carte grise", cls="neutre") + """</div><p><strong>Prenez la carte grise.</strong> La puissance fiscale et le carburant qui y figurent fixent le montant.</p></li><li><div class="boutons">""" + tuile("paiement", "En ligne", cls="neutre") + """</div><p><strong>Payez en ligne,</strong> sur le site officiel <a href="https://www.mavignette.ma">mavignette.ma</a> ou depuis l'application de votre banque, dès les premiers jours de janvier.</p></li><li><div class="boutons">""" + tuile("recu", "Reçu", cls="neutre") + """</div><p><strong>Gardez le reçu.</strong> C'est lui qui prouve le paiement en cas de contrôle ou de vente de la voiture.</p></li></ol>
<h2>Ne plus l'oublier</h2>
<p>La vignette tombe toujours en janvier, au moment où l'on pense à tout sauf à la voiture. Notez la date, et gardez le reçu au même endroit que la carte grise et l'assurance.</p>
<p>Dans Rodo, la vignette a sa ligne dans les documents de la voiture : la date limite du 31 janvier est proposée d'office, et vous pouvez photographier le reçu. Si vous activez l'ajout au Calendrier, l'échéance s'y inscrit avec une alerte.</p>
<p class="sources">Sources : barème et dates recoupés sur plusieurs guides marocains (O'Voiture, Wafir, Virage, Infopratique) et le site officiel mavignette.ma, consultés le 3 décembre 2026 ; projet de loi de finances 2027 (n° 60-26), texte déposé au Parlement, lu le 4 décembre 2026 : articles 260 (exonérations) modifié, 262 (tarifs) inchangé. La page de la Direction générale des impôts n'a pas pu être lue directement.</p>""",
 "Vignette 2027 au Maroc", "Montants, date limite du 31 janvier et paiement en ligne.",
 ["calendrier-entretien-voiture.html", "vendre-voiture-prouver-entretien.html"], publie="2026-12-03")


article("courroie-de-distribution.html",
 "Courroie de distribution : quand la changer ? — Rodo",
 "Courroie de distribution : à quel kilométrage et après combien d'années la changer, pourquoi les années comptent, le kit et le prix habituel.",
 "Courroie de distribution : quand la changer, et pourquoi il ne faut jamais attendre",
 "C'est l'entretien qu'on ne voit pas, qui ne prévient presque jamais, et dont l'oubli coûte le plus cher. Voici comment ne pas le rater.",
 """<div class="note"><strong>À retenir :</strong> chaque moteur a deux limites, en kilomètres et en années, écrites dans son carnet d'entretien. Il faut changer la courroie dès que <strong>la première</strong> des deux est atteinte, même si la voiture roule peu.</div>
<h2>À quoi elle sert, et pourquoi sa casse coûte si cher</h2>
<p>La courroie de distribution fait tourner ensemble le vilebrequin et les arbres à cames : c'est elle qui ouvre les soupapes au bon moment, pendant que les pistons montent et descendent. Sur la plupart des moteurs actuels, pistons et soupapes passent très près les uns des autres. Si la courroie casse, ils se percutent : soupapes tordues, parfois pistons ou culasse abîmés. La réparation dépasse alors largement le prix du changement prévu, et vaut parfois plus que la voiture.</p>
<p>Le piège, c'est qu'une courroie usée ne prévient presque jamais : pas de bruit particulier, pas de voyant. On ne peut donc pas « attendre qu'elle montre des signes ».</p>
<h2>Quand la changer ?</h2>
<p>Il n'existe pas de chiffre valable pour toutes les voitures. Les intervalles vont le plus souvent de 60 000 à 160 000 km, et de 5 à 10 ans selon le moteur. Le seul bon chiffre est celui de <strong>votre</strong> carnet d'entretien, ou celui que le garage lit pour votre moteur exact.</p>
<ul class="reglages"><li><div class="boutons">""" + tuile("compteur", "Kilomètres", cls="neutre") + """</div><p><strong>La limite en kilomètres</strong> compte pour une voiture qui roule beaucoup : 30 000 km par an atteignent 120 000 km en 4 ans.</p></li><li><div class="boutons">""" + tuile("historique", "Années", cls="neutre") + """</div><p><strong>La limite en années</strong> compte pour une voiture qui roule peu. Le caoutchouc vieillit et durcit même à l'arrêt : une courroie de 8 ans peut casser avec seulement 50 000 km.</p></li></ul>
<h2>Courroie ou chaîne ?</h2>
<p>Certains moteurs n'ont pas de courroie mais une <strong>chaîne de distribution</strong>, en métal, prévue pour durer beaucoup plus longtemps et souvent sans échéance fixe. Elle n'est pas éternelle pour autant : un bruit métallique au démarrage doit faire consulter. Pour savoir ce qu'a votre moteur, regardez le carnet ou demandez au garage, avec la carte grise.</p>
<h2>Ce que le garage change en même temps</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("courroie", "Courroie", cls="neutre") + """</div><p><strong>La courroie et ses galets</strong> (tendeur et enrouleurs) : on change le kit complet, parce qu'un galet usé peut faire casser une courroie neuve.</p></li><li><div class="boutons">""" + tuile("refroidissement", "Pompe à eau", cls="neutre") + """</div><p><strong>La pompe à eau</strong>, quand elle est entraînée par la courroie : l'accès est déjà ouvert, et la changer plus tard obligerait à tout redémonter.</p></li></ul>
<p>Comptez en général entre 400 et 700 € dans un garage indépendant en France pour le kit avec pompe à eau, posé. Les écarts sont larges selon le moteur (de 250 à plus de 1 000 €) : demandez un devis qui précise « kit complet avec pompe à eau ».</p>
<h2>Le cas des courroies qui baignent dans l'huile</h2>
<p>Quelques moteurs ont une courroie dite « humide », qui tourne dans l'huile moteur. Le plus connu est le 1.2 PureTech essence de Peugeot, Citroën, DS et Opel, dans ses versions antérieures à 2023 : son intervalle a été ramené à <strong>100 000 km ou 6 ans</strong>. Sur ces moteurs, la qualité et la fréquence des vidanges comptent beaucoup, et la courroie peut être contrôlée à l'atelier avec un outil de mesure. Si vous avez ce moteur, demandez au garage où en est la vôtre.</p>
<h2>Si vous achetez d'occasion</h2>
<p>Sans facture qui prouve le changement, partez du principe qu'il n'a <strong>pas</strong> été fait, et comptez-le dans le prix. Pour la même raison, gardez précieusement la facture de votre propre changement : c'est l'une des premières preuves qu'un acheteur demande (voir <a href="vendre-voiture-prouver-entretien.html">comment prouver son entretien</a>).</p>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, la courroie de distribution a sa place dans la frise d'entretien de chaque voiture, avec une échéance en kilomètres et en années : c'est la première des deux qui compte. Si votre carnet donne un autre intervalle, vous le remplacez par le vôtre. Le jour du changement, vous le notez avec la date, le kilométrage, le prix et la photo de la facture, que vous retrouverez au moment de vendre.</p>
<p class="sources">Sources : fourchettes d'intervalles et de prix recoupées sur plusieurs guides de garages et sites spécialisés (IEMS, Auto-JM21, iDgarages via Feal Automotive) ; intervalle du 1.2 PureTech d'après L'argus et une note constructeur de décembre 2022 reprise par Chanoine, consultés le 3 décembre 2026. Le carnet d'entretien de votre voiture prime toujours.</p>""",
 "Courroie de distribution", "Quand la changer, le kit complet, et le cas PureTech.",
 ["vidange-quand-la-faire.html", "calendrier-entretien-voiture.html", "vendre-voiture-prouver-entretien.html"], publie="2026-12-03")

article("controle-technique.html",
 "Contrôle ou visite technique : éviter la contre-visite — Rodo",
 "Visite technique au Maroc, contrôle technique en France : quand y aller, les résultats, et 10 minutes de vérifications pour éviter la contre-visite.",
 "Contrôle technique : quand le faire, et comment éviter la contre-visite",
 "Une bonne partie des contre-visites tient à une ampoule grillée ou à un pneu usé : des défauts qu'on aurait vus soi-même en dix minutes, la veille.",
 """<div class="note"><strong>À retenir :</strong> au Maroc, on parle de visite technique, faite dans un centre agréé, en général chaque année une fois la voiture assez âgée. En France, premier contrôle avant les 4 ans de la voiture, puis tous les 2 ans, et 2 mois pour la contre-visite.</div>
<h2>Au Maroc : la visite technique</h2>
<p>La visite technique se fait dans un <strong>centre agréé</strong>. Les informations publiées ne concordent pas tout à fait : la plupart indiquent une première visite autour de <strong>5 ans</strong> après la première mise en circulation, puis une visite <strong>chaque année</strong>. Le centre vous confirmera la règle qui s'applique à votre voiture. Comptez de l'ordre de <strong>200 à 320 DH</strong> selon le carburant.</p>
<p>Prenez la carte grise et le procès-verbal de la visite précédente. Les défauts qui font refuser une voiture sont les mêmes qu'en France, et la plupart se voient sans outil : la liste ci-dessous vaut des deux côtés.</p>
<h2>En France : quand passer le contrôle ?</h2>
<p><strong>En France</strong>, une voiture particulière passe son premier contrôle technique dans les 6 mois qui précèdent le 4e anniversaire de sa première mise en circulation (la date est sur la carte grise, case B). Ensuite, c'est tous les 2 ans. Pour vendre une voiture de plus de 4 ans, il faut aussi remettre à l'acheteur un contrôle de moins de 6 mois.</p>
<p>Rouler sans contrôle à jour expose à une amende, et l'assureur peut s'en servir en cas de sinistre lié à l'état de la voiture. La date du prochain contrôle est indiquée sur le procès-verbal remis à la fin de la visite.</p>
<div class="note">Le prix n'est pas fixé par l'État en France : chaque centre affiche le sien, et les écarts sont importants d'une ville à l'autre. Comparer deux ou trois centres proches vaut la peine.</div>
<h2>Les trois résultats possibles (France)</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("papiers", "Favorable", "A", cls="neutre") + """</div><p><strong>Favorable.</strong> Aucune défaillance majeure ni critique. D'éventuelles défaillances mineures sont notées, sans contre-visite : c'est le moment de les faire réparer tranquillement.</p></li><li><div class="boutons">""" + tuile("delai", "Défavorable", "S", cls="orange") + """</div><p><strong>Défaillance majeure : contre-visite.</strong> Vous pouvez encore rouler, mais vous avez 2 mois pour réparer et faire la contre-visite. Passé ce délai, il faut repasser un contrôle complet, et le payer à nouveau.</p></li><li><div class="boutons">""" + tuile("danger", "Critique", "R", cls="rouge") + """</div><p><strong>Défaillance critique.</strong> Le contrôle ne vaut que pour le jour même : dès le lendemain, la voiture ne doit plus rouler tant qu'elle n'est pas réparée et repassée en contre-visite. Prévoyez donc de quoi rentrer.</p></li></ul>
<h2>Les défauts qui reviennent le plus souvent</h2>
<p>Les bilans publiés chaque année placent toujours les mêmes postes en tête des contre-visites : l'<strong>éclairage</strong> et les <strong>pneus</strong>, devant les freins. Environ une voiture sur cinq repart avec une contre-visite, et beaucoup de ces défauts se voient sans outil.</p>
<ul class="reglages"><li><div class="boutons">""" + tuile("phare", "Feux", cls="neutre") + """</div><p><strong>Une ampoule grillée</strong> ou un phare mal réglé. Feux de croisement, de route, stop, clignotants, recul et éclairage de plaque : tout est testé.</p></li><li><div class="boutons">""" + tuile("pneu", "Pneus", cls="neutre") + tuile("usure", "Usure", cls="neutre") + """</div><p><strong>Des pneus trop usés</strong> (la limite légale est de 1,6 mm, repérée par les petits témoins dans les rainures), entaillés, ou différents sur un même essieu.</p></li><li><div class="boutons">""" + tuile("frein", "Freins", cls="neutre") + """</div><p><strong>Un freinage déséquilibré</strong> entre la gauche et la droite, ou un frein à main trop faible. C'est mesuré sur un banc : difficile à vérifier soi-même, mais un bruit ou une voiture qui tire au freinage doit alerter.</p></li><li><div class="boutons">""" + tuile("impact", "Pare-brise", cls="neutre") + tuile("essuie_glace", "Essuie-glaces", cls="neutre") + """</div><p><strong>Un impact dans le champ de vision</strong> du conducteur, des essuie-glaces qui laissent des traces, ou un lave-glace vide.</p></li><li><div class="boutons">""" + tuile("moteur", "Voyant moteur", cls="orange") + """</div><p><strong>Un voyant allumé</strong> au tableau de bord, notamment le voyant moteur : il annonce souvent un défaut de dépollution, contrôlée elle aussi.</p></li><li><div class="boutons">""" + tuile("ceinture", "Ceintures", cls="neutre") + """</div><p><strong>Une ceinture qui se bloque mal</strong> ou s'enroule mal, une plaque d'immatriculation illisible ou mal fixée.</p></li></ul>
<h2>Dix minutes la veille</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("phare", "Feux", cls="neutre") + """</div><p><strong>Faites le tour des feux.</strong> Le soir, garé face à un mur ou une vitrine, allumez chaque feu et regardez le reflet. Pour les stops, demandez à quelqu'un d'appuyer sur la pédale.</p></li><li><div class="boutons">""" + tuile("pneu", "Pneus", cls="neutre") + """</div><p><strong>Regardez les pneus.</strong> Si la bande de roulement arrive au niveau des petits témoins d'usure, ils sont à changer avant le contrôle, pas après.</p></li><li><div class="boutons">""" + tuile("niveaux", "Niveaux", cls="neutre") + """</div><p><strong>Remplissez le lave-glace</strong> et vérifiez que les balais essuient sans laisser de traces.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Carte grise", cls="neutre") + """</div><p><strong>Prenez la carte grise</strong> et le procès-verbal du contrôle précédent : le centre en a besoin, et l'ancien PV aide à repérer les défauts déjà signalés.</p></li></ol>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, le contrôle technique a sa ligne dans les documents de chaque voiture : vous y notez sa date de fin de validité et vous photographiez le procès-verbal, qui reste à portée de main pour la contre-visite ou la vente. Si vous activez l'ajout au Calendrier, l'échéance s'y inscrit avec une alerte.</p>
<p>Le Check Day, la petite liste de vérifications de la semaine, passe justement par les postes qui font échouer le plus de contrôles : feux, pneus, essuie-glaces et niveaux. Fait régulièrement, il évite de les découvrir le jour de la visite.</p>
<p class="sources">Sources : service-public.fr (contrôle technique d'une voiture), ministère de la Transition écologique et ministère de l'Économie pour la France ; DEKRA Maroc, Salama et plusieurs guides marocains pour la visite technique, consultés le 3 décembre 2026. Aucune page officielle marocaine n'a pu être lue directement : vérifiez auprès d'un centre agréé.</p>""",
 "Contrôle technique", "Quand le faire, les résultats, et comment éviter la contre-visite.",
 ["calendrier-entretien-voiture.html", "vendre-voiture-prouver-entretien.html", "essuie-glaces-quand-changer.html"], publie="2026-12-03")

article("buee-pare-brise.html",
 "Buée sur le pare-brise : coupez la recirculation — Rodo",
 "Buée à l'intérieur du pare-brise : couper la recirculation, mettre la clim et diriger l'air sur la vitre la chasse plus vite. Le rôle du filtre d'habitacle.",
 "Buée sur le pare-brise : coupez la recirculation",
 "En hiver, la buée ne vient pas de dehors : elle se forme à l'intérieur de la vitre. Comprendre pourquoi permet de la faire partir beaucoup plus vite.",
 """<h2>D'où vient la buée ?</h2>
<p>L'air de l'habitacle est chaud et chargé d'humidité : votre respiration, des vêtements mouillés, un tapis humide. Quand il touche un pare-brise refroidi par l'air extérieur, cette humidité se dépose sur la vitre en fines gouttes.</p>
<h2>Le bon réglage</h2>
<ol class="reglages">
<li><div class="boutons"><figure class="bouton"><svg viewBox="0 0 64 64" aria-hidden="true">""" + PICTOS["PICTO_RECIRC"] + """</svg><i class="voyant"></i><figcaption>Recirculation<b>éteinte</b></figcaption></figure>
<span class="fleche" aria-hidden="true">→</span>
<figure class="bouton on"><svg viewBox="0 0 64 64" aria-hidden="true">""" + PICTOS["PICTO_AIR"] + """</svg><i class="voyant"></i><figcaption>Air extérieur<b>allumé</b></figcaption></figure></div>
<p><strong>Coupez la recirculation.</strong> En recirculation, la voiture fait tourner le même air humide en boucle. L'air extérieur, plus sec, désembue plus vite.</p></li>
<li><div class="boutons"><figure class="bouton on"><svg viewBox="0 0 64 64" aria-hidden="true">""" + PICTOS["PICTO_CLIM"] + """</svg><i class="voyant"></i><figcaption>Climatisation<b>allumée</b></figcaption></figure></div>
<p><strong>Mettez la clim.</strong> Même en hiver : la climatisation assèche l'air. Sur beaucoup de voitures, le mode désembuage l'enclenche tout seul.</p></li>
<li><div class="boutons"><figure class="bouton on"><svg viewBox="0 0 64 64" aria-hidden="true">""" + PICTOS["PICTO_PAREBRISE"] + """</svg><i class="voyant"></i><figcaption>Désembuage<b>allumé</b></figcaption></figure></div>
<p><strong>Dirigez l'air sur la vitre</strong>, chauffage et ventilation au maximum au début.</p></li></ol>
<p class="legende">Les pictogrammes peuvent varier un peu d'une voiture à l'autre ; le manuel de la vôtre les détaille.</p>
<h2>Si la buée revient sans cesse</h2>
<p>Un <strong>filtre d'habitacle encrassé</strong> freine le débit d'air et entretient la buée. Il se change en général environ une fois par an ; l'intervalle exact figure dans le carnet de votre voiture. Une buée persistante peut aussi venir d'un tapis mouillé ou d'une évacuation d'eau bouchée au pied du pare-brise : demandez à votre garagiste.</p>
<p>Dans Rodo, le filtre d'habitacle a sa place dans la frise d'entretien de votre voiture : vous voyez quand il a été changé et quand il est dû.</p>
<p class="sources">Sources : AAA (club automobile américain, page « The Best Ways To Defog Your Vehicle's Windows ») ; Protégez-vous (Québec) et Roole pour les réglages ; Sudradio, citant Bosch et Valeo, pour le filtre d'habitacle. Consultées le 3 décembre 2026.</p>""",
 "Buée sur le pare-brise", "Pourquoi couper la recirculation, et le bon réglage.",
 ["essuie-glaces-quand-changer.html", "calendrier-entretien-voiture.html"], publie="2026-12-03")

article("essuie-glaces-quand-changer.html",
 "Essuie-glaces : quand les changer ? — Rodo",
 "Le soleil et la chaleur durcissent le caoutchouc des essuie-glaces, même sans pluie. En général, on les change tous les 6 à 12 mois, selon le climat.",
 "Essuie-glaces : le soleil les use avant la pluie",
 "Des balais qui ont passé l'été dehors sont souvent déjà abîmés à la première pluie, même s'ils n'ont presque pas servi.",
 """<h2>Pourquoi ils s'usent sans servir</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("soleil", "UV", cls="orange") + tuile("chaleur", "Chaleur", cls="orange") + """</div><p>Le caoutchouc des balais vieillit à la chaleur et aux UV. Une voiture garée au soleil tout l'été retrouve en automne des balais durs et cassants, qui laissent des traces dès la première averse.</p></li></ul>
<h2>Tous les combien les changer ?</h2>
<p>En général, <strong>tous les 6 à 12 mois</strong>, selon le climat : plutôt une fois par an pour les fabricants et les clubs automobiles, plus souvent dans les régions chaudes et ensoleillées. Changez-les aussi sans attendre s'ils laissent des traces, font du bruit ou essuient mal.</p>
<ul class="reglages signes">
<li><div class="boutons">""" + tuile("traces", "Traces", cls="neutre") + """</div><p><strong>Des traces ou un voile</strong> restent sur la vitre après le passage du balai.</p></li>
<li><div class="boutons">""" + tuile("bruit", "Bruit", cls="neutre") + """</div><p><strong>Le balai couine ou saute</strong> au lieu de glisser.</p></li>
<li><div class="boutons">""" + tuile("gouttes", "Zones mouillées", cls="neutre") + """</div><p><strong>De l'eau reste par endroits :</strong> le caoutchouc ne touche plus toute la vitre.</p></li></ul>
<h2>Le bon réflexe</h2>
<p>Notez la date du changement : c'est le seul moyen de savoir, l'automne venu, s'ils ont fait leur temps. Dans Rodo, l'historique de la voiture garde la date, le kilométrage, le prix et la marque des balais, et « État des essuie-glaces » fait partie du check-day.</p>
<p class="sources">Sources : Valeo (FAQ des balais Silencio), AAA (communiqué d'octobre 2021), Car Care Council. Consultées le 1er décembre 2026.</p>""",
 "Essuie-glaces : quand les changer ?", "Le soleil les use avant la pluie : les repères.",
 ["buee-pare-brise.html", "calendrier-entretien-voiture.html"], publie="2026-12-01")

article("vidange-quand-la-faire.html",
 "Vidange : tous les combien de km et de mois ? — Rodo",
 "Quand faire la vidange : kilométrage, durée, conditions sévères (chaleur, poussière, ville) au Maroc, et ce que coûte une vidange en dirhams.",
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
<h2>Au Maroc : souvent des « conditions sévères »</h2>
<p>Les carnets d'entretien ont presque tous deux colonnes : usage normal et <strong>conditions sévères</strong>. Ce qui fait basculer dans la seconde, c'est justement le quotidien de beaucoup de conducteurs au Maroc : la <strong>chaleur</strong> de l'été, la <strong>poussière</strong> des pistes et des chantiers, les petits trajets et les bouchons en ville. Chercher la colonne « conditions sévères » de votre carnet est souvent plus juste que de prendre l'intervalle normal.</p>
<p>La poussière touche aussi le <strong>filtre à air</strong> : si vous roulez souvent sur piste, faites-le contrôler à chaque vidange.</p>
<h2>Combien coûte une vidange au Maroc ?</h2>
<p>Les sites marocains consultés situent une vidange simple, huile et filtre à huile compris, autour de <strong>350 à 700 DH</strong> pour une citadine. Le prix monte avec la quantité d'huile (gros moteur), une huile haut de gamme exigée par le constructeur ou un passage chez le concessionnaire.</p>
<div class="note">Avant d'accepter le devis, vérifiez trois choses : la <strong>norme d'huile</strong> (elle est dans le carnet, par exemple ACEA C3 ou une norme du constructeur), la quantité, et le changement du filtre. Une huile moins chère mais à la mauvaise norme n'est pas une économie.</div>
<h2>Deux voyants à connaître</h2>
<ul class="reglages">
<li><div class="boutons">""" + tuile("huile", "Pression d'huile", cls="rouge") + """</div><p><strong>Burette rouge : arrêtez-vous.</strong> Elle signale une pression d'huile insuffisante. Arrêtez-vous dès que possible en sécurité et coupez le moteur : rouler ainsi peut l'abîmer gravement. Vérifiez le niveau, puis faites contrôler la voiture.</p></li>
<li><div class="boutons">""" + tuile("cle", "Entretien", cls="orange") + """</div><p><strong>Clé : entretien à prévoir.</strong> Sur beaucoup de voitures, ce témoin ou un message rappelle la révision ou la vidange. Pas d'urgence, mais prenez rendez-vous.</p></li></ul>
<p class="legende">Les pictogrammes et leurs couleurs varient un peu d'une voiture à l'autre ; le manuel de la vôtre les détaille.</p>
<h2>Ne plus se tromper : tout noter, une fois</h2>
<p>L'erreur la plus fréquente n'est pas de choisir le mauvais intervalle, c'est de ne pas savoir quand la dernière vidange a été faite. Notez à chaque passage au garage la date et le kilométrage, et gardez la photo de la facture. Vous saurez toujours où vous en êtes, et vous éviterez de payer deux fois pour rien.</p>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, la vidange a sa ligne dans la frise d'entretien : en kilomètres ou en mois, la première limite atteinte. Si votre carnet vous met en conditions sévères, réglez l'intervalle en kilomètres sur la valeur la plus courte. Pour les marques les plus courantes, Rodo affiche aussi la norme d'huile préconisée, à montrer au garagiste. Le jour de la vidange, notez la date, le kilométrage et le prix en dirhams, et photographiez la facture : Rodo en lit le montant et la date.</p>
<p class="sources">Sources : carnets d'entretien constructeurs (colonnes usage normal et conditions sévères) ; prix relevés sur autoactu.ma et maroctl.com, consultés le 4 décembre 2026. Les prix varient selon la ville, le garage et le moteur : demandez un devis.</p>""",
 "Vidange : à quel kilométrage ?", "Les repères, et quand raccourcir l'intervalle.",
 ["calendrier-entretien-voiture.html", "vendre-voiture-prouver-entretien.html"], date="2026-10-14")

CAL = [("Pression des pneus", "Une fois par mois, et avant un long trajet", "Mesurez à froid, jamais juste après avoir roulé."),
       ("Niveaux", "Une fois par mois", "Huile, liquide de refroidissement, lave-glace."),
       ("Huile moteur et filtre à huile", "10 000 à 15 000 km, ou 1 an", "Plus souvent en ville, par forte chaleur ou sur routes poussiéreuses."),
       ("Filtre à air", "15 000 à 30 000 km", "Plus tôt si vous roulez dans la poussière."),
       ("Filtre d'habitacle", "1 an environ", "Il influence l'air, la climatisation et le désembuage."),
       ("Plaquettes de frein", "Contrôle à chaque révision", "Le remplacement dépend de l'usure et de votre conduite. <a href=\"freins-plaquettes-usure.html\">Les signes d'usure</a>"),
       ("Liquide de frein", "Tous les 2 ans environ", "Il absorbe l'humidité avec le temps."),
       ("Liquide de refroidissement", "Selon constructeur, souvent 4 à 5 ans", "Vérifiez le niveau régulièrement l'été."),
       ("Courroie de distribution", "Selon constructeur, souvent entre 100 000 et 150 000 km ou 5 à 10 ans", "Ne la repoussez jamais : sa casse peut détruire le moteur. <a href=\"courroie-de-distribution.html\">Quand la changer</a>"),
       ("Batterie", "4 à 5 ans en moyenne", "La forte chaleur l'use plus vite."),
       ("Balais d'essuie-glace", "6 à 12 mois selon le climat", "Le soleil les durcit même sans pluie."),
       ("Pneus", "Contrôle de l'usure et de l'âge", "Surveillez les témoins d'usure, l'âge et les fissures. <a href=\"pneus-quand-changer.html\">Quand les changer</a>")]
ICONES_CAL = {'Pression des pneus': 'pneu', 'Niveaux': 'niveaux', 'Huile moteur et filtre à huile': 'huile', 'Filtre à air': 'filtre_air', "Filtre d'habitacle": 'ventilateur', 'Plaquettes de frein': 'frein', 'Liquide de frein': 'liquide', 'Liquide de refroidissement': 'refroidissement', 'Courroie de distribution': 'courroie', 'Batterie': 'batterie', "Balais d'essuie-glace": 'essuie_glace', 'Pneus': 'usure'}
lignes = "".join(f'<tr><td data-label="Élément"><span class="elt">{mini(ICONES_CAL[a])}{a}</span></td><td data-label="Repère habituel">{b}</td><td data-label="À savoir">{c}</td></tr>' for a, b, c in CAL)
article("calendrier-entretien-voiture.html",
 "Calendrier d'entretien voiture : quoi faire et quand — Rodo",
 "Un calendrier d'entretien simple : pneus, huile, filtres, freins, liquides, courroie, batterie, essuie-glaces. Les repères habituels pour ne rien oublier.",
 "Calendrier d'entretien d'une voiture : quoi faire, et quand",
 "Un tableau de repères pour ne rien oublier. Les chiffres sont indicatifs : le carnet de votre voiture prime toujours.",
 f"""<div class="tbl"><table class="cartes"><thead><tr><th>Élément</th><th>Repère habituel</th><th>À savoir</th></tr></thead><tbody>{lignes}</tbody></table></div>
<div class="note">Ces repères sont généraux. Chaque modèle a ses propres intervalles, indiqués dans son carnet d'entretien.</div>
<h2>Les échéances qui ne sont pas mécaniques</h2>
<p>Pensez aussi aux dates : assurance, <a href="controle-technique.html">contrôle technique</a>, carte grise et, au Maroc, la <a href="vignette-maroc-2027.html">vignette à payer en janvier</a>. Elles se rappellent par le calendrier plutôt que par le kilométrage, et ce sont celles qu'on oublie le plus souvent.</p>""",
 "Calendrier d'entretien", "Quoi faire et quand, élément par élément.",
 ["vidange-quand-la-faire.html", "controle-technique.html", "vignette-maroc-2027.html"])

article("vendre-voiture-prouver-entretien.html",
 "Vendre sa voiture : prouver son entretien — Rodo",
 "Ce que demande un acheteur d'occasion et comment prouver que votre voiture a été bien entretenue : historique daté, factures, papiers, kilométrage cohérent.",
 "Vendre sa voiture d'occasion : comment prouver son entretien",
 "« Elle a toujours été bien entretenue » ne convainc personne. Ce qui convainc, c'est de pouvoir le montrer.",
 """<h2>Ce que cherche vraiment l'acheteur</h2>
<p>Un acheteur d'occasion a peur de deux choses : la panne cachée et le kilométrage qui ne correspond pas à l'état de la voiture. Tout ce que vous pouvez montrer pour lever ces doutes améliore votre position quand vient le moment de négocier.</p>
<h2>Les quatre preuves qui comptent</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("historique", "Historique", cls="neutre") + """</div><p><strong>Un historique daté :</strong> chaque entretien avec sa date, son kilométrage et les pièces changées.</p></li><li><div class="boutons">""" + tuile("recu", "Factures", cls="neutre") + """</div><p><strong>Les factures :</strong> une copie lisible vaut mieux qu'un souvenir. Photographiez-les au fur et à mesure.</p></li><li><div class="boutons">""" + tuile("papiers", "Papiers", cls="neutre") + """</div><p><strong>Des papiers à jour :</strong> carte grise, attestation d'assurance, <a href="controle-technique.html">contrôle technique</a> de moins de 6 mois en France et, au Maroc, reçu de la vignette.</p></li><li><div class="boutons">""" + tuile("compteur", "Kilométrage", cls="neutre") + """</div><p><strong>Un kilométrage cohérent :</strong> des relevés réguliers dans le temps montrent une progression crédible.</p></li></ol>
<h2>Le problème du carnet papier</h2>
<p>Il se perd, se froisse, se tache, et personne ne peut vérifier qu'il est complet. Un dossier propre, daté et facile à lire rassure bien davantage.</p>
<h2>Comment présenter le dossier</h2>
<p>Mettez-le dans l'annonce plutôt que d'attendre qu'on vous le demande. Une annonce qui annonce « historique complet disponible » attire des acheteurs plus sérieux et fait gagner du temps aux deux côtés.</p>
<div class="note">Pour les formalités administratives de la vente elle-même, renseignez-vous auprès des services compétents : elles peuvent évoluer.</div>
<h2>Comment Rodo vous aide</h2>
<p>Rodo garde l'historique au fil de l'eau et génère en un geste un dossier PDF : entretiens, attestation de kilométrage, scans des documents. Le jour de la vente, il est déjà prêt.</p>""",
 "Vendre sa voiture d'occasion", "Comment prouver son entretien à l'acheteur.",
 ["vidange-quand-la-faire.html", "controle-technique.html", "calendrier-entretien-voiture.html"], date="2026-12-03")

article("freins-plaquettes-usure.html",
 "Plaquettes de frein usées : les signes à connaître — Rodo",
 "Grincement, voiture qui tire, pédale qui vibre : les signes d'usure des plaquettes et des disques de frein, et quand les faire changer.",
 "Plaquettes et disques de frein : les signes qui doivent alerter",
 "Les freins préviennent presque toujours avant de lâcher. Encore faut-il savoir reconnaître ce qu'ils disent.",
 """<div class="note"><strong>À retenir :</strong> une plaquette neuve fait environ 12 à 18 mm de garniture ; on la change vers 3 mm. Un grincement qui revient à chaque freinage est souvent le témoin d'usure : faites vérifier sans attendre.</div>
<h2>Les signes, du plus courant au plus urgent</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("frein", "Grincement", cls="orange") + """</div><p><strong>Un grincement aigu au freinage.</strong> Beaucoup de plaquettes ont une petite lamelle métallique, le témoin d'usure, qui frotte le disque quand la garniture devient trop fine. S'il revient à chaque freinage, c'est le moment de les faire changer. Un grincement passager par temps humide, lui, vient souvent d'une fine rouille sur le disque et disparaît après quelques freinages.</p></li><li><div class="boutons">""" + tuile("frein", "Voyant", cls="orange") + """</div><p><strong>Un voyant d'usure au tableau de bord.</strong> Certaines voitures ont un capteur électrique dans la plaquette : le voyant s'allume quand elle atteint sa limite.</p></li><li><div class="boutons">""" + tuile("danger", "Vibrations", cls="orange") + """</div><p><strong>La pédale ou le volant qui vibre au freinage.</strong> C'est souvent un disque voilé ou usé de façon irrégulière : faites-le mesurer.</p></li><li><div class="boutons">""" + tuile("danger", "Ça tire", cls="rouge") + """</div><p><strong>La voiture tire d'un côté, la pédale devient molle ou s'enfonce plus loin.</strong> C'est un défaut de freinage à faire contrôler tout de suite : étrier grippé, fuite ou liquide de frein en cause. Un frottement métallique grave, comme du métal contre du métal, signifie que la plaquette est usée jusqu'à son support : le disque s'abîme à chaque freinage.</p></li></ul>
<h2>Et les disques ?</h2>
<p>Les disques s'usent aussi, plus lentement. Chaque disque a une <strong>épaisseur minimale</strong>, fixée par le constructeur et souvent gravée sur sa tranche ; le garagiste la mesure à plusieurs endroits. Il n'y a pas d'intervalle unique en kilomètres : on les change souvent un jeu de plaquettes sur deux, mais c'est la mesure qui décide. Les rayures profondes, les fissures ou un disque voilé imposent aussi le remplacement.</p>
<h2>Le liquide de frein, l'oublié</h2>
<p>Le liquide de frein absorbe l'humidité de l'air avec le temps, ce qui le rend moins efficace quand les freins chauffent. Les constructeurs demandent en général de le changer <strong>tous les 2 ans</strong> environ, quel que soit le kilométrage. Votre carnet en indique aussi la norme (DOT 4, par exemple).</p>
<h2>Longues descentes : laissez travailler le moteur</h2>
<p>Dans une longue descente de montagne, freiner en continu fait chauffer plaquettes, disques et liquide, et le freinage peut faiblir. Rétrogradez pour que le moteur retienne la voiture, et freinez franchement par moments plutôt que de garder le pied posé sur la pédale.</p>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, les plaquettes de frein avant, les disques avant et le liquide de frein ont chacun leur ligne dans la frise d'entretien. Quand vous les faites changer, notez-le dans l'historique avec la date, le kilométrage, le prix et la photo de la facture : vous saurez au prochain grincement combien de kilomètres ont tenu les précédentes.</p>
<p class="sources">Sources : guides freinage d'AD, TotalEnergies, Brembo et Matmut (épaisseurs, signes d'usure, disques), consultés le 4 décembre 2026. Les valeurs exactes de votre voiture sont dans son carnet d'entretien.</p>""",
 "Freins : les signes d'usure", "Grincement, vibrations, pédale molle : quand faire changer.",
 ["controle-technique.html", "calendrier-entretien-voiture.html", "pneus-quand-changer.html"], date="2026-12-04", publie="2026-12-04")

article("pneus-quand-changer.html",
 "Pneus : quand les changer ? Usure et âge — Rodo",
 "Témoin d'usure à 1,6 mm, date de fabrication sur le flanc, fissures : comment savoir quand changer vos pneus, même s'ils ont encore de la gomme.",
 "Pneus : quand les changer, selon l'usure et selon l'âge",
 "Un pneu peut être bon à changer avec encore de la gomme. Deux chiffres le disent : la profondeur des rainures, et la date de fabrication.",
 """<div class="note"><strong>À retenir :</strong> la limite légale d'usure est de 1,6 mm en France, signalée par les témoins dans les rainures. Mieux vaut changer vers 3 mm. Et un pneu de plus de 10 ans se change, même peu usé.</div>
<h2>1. L'usure : les témoins dans les rainures</h2>
<p>Au fond des rainures principales, de petits blocs de gomme marquent la limite d'usure. Ils sont repérés sur le flanc par un petit triangle ou le logo du fabricant. Quand la bande de roulement arrive à leur niveau, il reste <strong>1,6 mm</strong> : c'est la limite légale en France, et la visite technique au Maroc contrôle aussi l'usure des pneus.</p>
<p>Les fabricants conseillent de ne pas attendre ce stade : sur route mouillée, un pneu à 3 mm freine déjà nettement moins bien qu'un pneu neuf. Changez les deux pneus d'un même essieu en même temps.</p>
<h2>2. L'âge : lisez la date sur le flanc</h2>
<p>Sur le flanc, cherchez les lettres <strong>DOT</strong> suivies d'un code. Les <strong>4 derniers chiffres</strong> donnent la semaine puis l'année de fabrication : « 2422 » veut dire la 24<sup>e</sup> semaine de 2022.</p>
<p>La gomme durcit en vieillissant, même sur une voiture qui roule peu, et le soleil accélère ce vieillissement. Les fabricants conseillent de faire contrôler un pneu à partir de <strong>5 ans</strong>, et de le remplacer au plus tard vers <strong>10 ans</strong>, même s'il semble en bon état. Pensez aussi à la roue de secours.</p>
<h2>3. Ce qui se voit à l'œil</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("usure", "Usure", cls="neutre") + """</div><p><strong>Une usure inégale</strong> : plus marquée sur un bord, elle signale souvent un défaut de parallélisme ou une pression mal réglée.</p></li><li><div class="boutons">""" + tuile("danger", "Hernie", cls="rouge") + """</div><p><strong>Une bosse sur le flanc</strong> (hernie), une entaille profonde ou des fissures : le pneu est à changer, quelle que soit son usure.</p></li><li><div class="boutons">""" + tuile("pneu", "Pression", cls="neutre") + """</div><p><strong>Une pression trop basse</strong> use les bords et fait chauffer le pneu. Vérifiez-la une fois par mois, avec la valeur indiquée sur la portière ou dans le carnet.</p></li></ul>
<h2>Comment Rodo vous aide</h2>
<p>Le Check Day de Rodo, la petite liste de vérifications de la semaine, comprend la pression et l'état des pneus. Un pneu signalé à surveiller reste affiché sur l'écran de la voiture tant qu'il n'est pas réglé. Quand vous les changez, notez « Pneus avant » ou « Pneus arrière » dans l'historique, avec la date, le kilométrage, le prix et la facture : vous saurez toujours l'âge de vos pneus sans devoir lire le flanc.</p>
<p class="sources">Sources : Michelin, Continental et Allopneus (témoins d'usure, lecture du code DOT, âge des pneus), Allianz et préfecture des Alpes-de-Haute-Provence pour la limite légale française, consultés le 4 décembre 2026.</p>""",
 "Pneus : quand les changer", "Témoins d'usure, date de fabrication et défauts visibles.",
 ["freins-plaquettes-usure.html", "controle-technique.html", "calendrier-entretien-voiture.html"], date="2026-12-04", publie="2026-12-04")

article("assurance-auto-maroc.html",
 "Assurance auto au Maroc : ne pas la laisser expirer — Rodo",
 "Assurance auto au Maroc : ce que risque un conducteur non assuré (jusqu'à 6 000 DH d'amende), l'attestation à garder sur soi, et l'échéance à ne pas rater.",
 "Assurance auto au Maroc : ce que l'on risque à la laisser expirer",
 "L'assurance se renouvelle souvent sans y penser, jusqu'au jour où l'échéance passe inaperçue. Au Maroc, rouler sans elle coûte cher, et pas seulement en amende.",
 """<div class="note"><strong>À retenir :</strong> l'assurance de responsabilité civile est obligatoire pour toute voiture qui circule. L'attestation n'est valable que pour la période qui y est écrite : notez sa date de fin.</div>
<h2>Ce que dit la loi</h2>
<p>Le Code des assurances (loi 17-99) oblige tout propriétaire d'une voiture qui circule sur la voie publique à l'assurer au moins en <strong>responsabilité civile</strong> : les dommages causés aux autres. Les garanties en plus (vol, incendie, bris de glace, tous risques) restent au choix.</p>
<h2>Ce que l'on risque</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("papiers", "Attestation", cls="orange") + """</div><p><strong>Attestation oubliée :</strong> le conducteur qui ne peut pas présenter le document prouvant l'assurance encourt une amende de <strong>200 à 400 DH</strong> (article 130).</p></li><li><div class="boutons">""" + tuile("danger", "Sans assurance", cls="rouge") + """</div><p><strong>Rouler sciemment sans assurance :</strong> de <strong>1 200 à 6 000 DH</strong> d'amende et jusqu'à <strong>6 mois</strong> d'emprisonnement, ou l'une des deux peines ; l'amende maximale peut doubler en cas de récidive (article 131).</p></li><li><div class="boutons">""" + tuile("recu", "Accident", cls="rouge") + """</div><p><strong>En cas d'accident, le vrai risque :</strong> sans assurance, personne ne paie à votre place les dommages causés aux autres. Les victimes sont indemnisées par le Fonds de garantie des accidents de la circulation, mais le propriétaire et le conducteur de la voiture non assurée en sont exclus (article 134), et le responsable peut devoir rembourser.</p></li></ul>
<h2>Trois gestes pour ne pas se faire surprendre</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("delai", "Échéance", cls="neutre") + """</div><p><strong>Repérez la date de fin</strong> sur votre attestation : c'est elle qui compte, pas la date à laquelle vous avez payé.</p></li><li><div class="boutons">""" + tuile("paiement", "Renouveler", cls="neutre") + """</div><p><strong>Renouvelez avant l'échéance</strong>, pas le jour même : comparez deux ou trois offres un mois avant, c'est le moment où vous avez le choix.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Dans la voiture", cls="neutre") + """</div><p><strong>Gardez l'attestation dans la voiture</strong> avec la carte grise et votre permis, et remplacez-la dès que la nouvelle arrive.</p></li></ol>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, l'assurance a sa ligne dans les papiers de chaque voiture : photographiez l'attestation, Rodo lit la date d'échéance et vous la propose. Il vous rappelle ensuite l'échéance <strong>un mois puis une semaine avant</strong>, et toucher le rappel ouvre directement les papiers de la voiture. Les scans sont protégés par Face ID.</p>
<p class="sources">Sources : Code des assurances (loi 17-99), version consolidée publiée par l'ACAPS, articles 120, 130, 131 et 134, consulté le 4 décembre 2026. Les montants peuvent changer avec la loi : en cas de doute, renseignez-vous auprès de votre assureur.</p>""",
 "Assurance auto au Maroc", "Ce que l'on risque à la laisser expirer, et comment l'éviter.",
 ["vignette-maroc-2027.html", "controle-technique.html", "calendrier-entretien-voiture.html"], date="2026-12-10", publie="2026-12-10")

write_articles()

# ---------------------------------------------------------------------------------------------------------------
# Accueil : l'app d'abord (captures de la 1.6), puis les conseils
# ---------------------------------------------------------------------------------------------------------------
ordre = ["assurance-auto-maroc.html", "pneus-quand-changer.html", "freins-plaquettes-usure.html", "courroie-de-distribution.html", "controle-technique.html", "vignette-maroc-2027.html", "buee-pare-brise.html", "essuie-glaces-quand-changer.html",
         "vidange-quand-la-faire.html", "calendrier-entretien-voiture.html", "vendre-voiture-prouver-entretien.html"]
cartes = "".join(f'<a class="card" href="{f}"><strong>{ARTICLES[f][0]}</strong><span>{ARTICLES[f][1]}</span></a>' for f in ordre)
app_ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": "Rodo", "operatingSystem": "iOS",
          "applicationCategory": "UtilitiesApplication", "url": BASE, "installUrl": f"https://apps.apple.com/app/id{APP_ID}",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "inLanguage": ["fr", "en"],
          "description": "Carnet d'entretien de voiture : rappels d'entretien, historique, dépenses, documents et dossier de vente PDF."}
# Récit de l'accueil, façon page produit Apple : chaque étape a sa capture, affichée dans le téléphone qui reste à l'écran
# pendant le défilement (site.js change l'écran) ; sur téléphone, la capture suit simplement son texte.
# Deux langues, une seule mise en page : les textes vivent dans ACCUEIL, la structure dans accueil(). La version anglaise
# montre l'app en anglais (captures img/en-*.jpg, voir assets.py) et reprend ses mots (Sale file, Road tax…).
ACCUEIL = {
 "fr": {
  "fichier": "index.html", "img": "",
  "titre": "Rodo : le carnet d'entretien de votre voiture, sur iPhone",
  "desc": "Rodo garde l'entretien de votre voiture : rappels, historique et prix des pièces, dépenses par poste, documents scannés, vignette. Gratuit sur iPhone et iPad.",
  "ld": "Carnet d'entretien de voiture : rappels d'entretien, historique, dépenses, documents et dossier de vente PDF.",
  "pill": ("Nouveau", "Dépenses par poste, factures lues"),
  "h1": ("Le carnet d'entretien", "de votre voiture."),
  "lede": "Chaque entretien au bon kilomètre, vos dépenses poste par poste, vos papiers à portée de main. Sur iPhone et iPad.",
  "btn": "Télécharger gratuitement", "plus": "Découvrir l'app",
  "alt_hist": "Historique des entretiens et des dépenses",
  "alt_garage": "Écran principal de Rodo : la voiture, son kilométrage et la frise des entretiens à venir",
  "alt_docs": "Documents de la voiture avec leurs dates d'échéance",
  "mots": ["Vidange", "Filtre à air", "Liquide de frein", "Plaquettes", "Courroie de distribution", "Pneus", "Carte grise",
           "Assurance", "Visite technique", "Vignette", "Bougies", "Climatisation", "Filtre habitacle", "Batterie"],
  "app": "L'app", "story_h2": ("Tout l'entretien.", "Au même endroit."),
  "histoire": [
    ("garage", "Votre voiture", "Le bon entretien, au bon kilomètre.",
     "Vidange, filtres, freins, courroie : Rodo calcule chaque échéance à partir de votre kilométrage et vous prévient avant.",
     "Écran principal de Rodo : la voiture, son kilométrage et la frise des entretiens à venir"),
    ("historique", "Historique et dépenses", "Chaque dépense, poste par poste.",
     "La pièce, la date, le prix et la marque. Le total de l'année, les douze derniers mois, le coût au kilomètre. Photographiez la facture : le montant et la date sont lus pour vous.",
     "Historique des entretiens avec les dépenses de l'année et des douze derniers mois"),
    ("checkday", "Check-day", "Deux minutes par semaine.",
     "Niveaux, pression et état des pneus, éclairage : une liste à cocher, et ce qui cloche reste signalé sur l'écran de la voiture.",
     "Check-day : liste des vérifications de la semaine"),
    ("documents", "Papiers", "La boîte à gants, en mieux.",
     "Carte grise, assurance, visite technique, vignette : scannés en un geste, avec leur date d'échéance, et protégés par Face ID.",
     "Documents de la voiture : assurance, carte grise et visite technique, avec leurs dates"),
    ("dossier", "Dossier de vente", "Le jour de la vente, tout est prêt.",
     "Carnet d'entretien, kilométrage attesté et documents réunis en un seul PDF, à montrer ou à envoyer à l'acheteur.",
     "Dossier de vente : carnet, kilométrage attesté et documents réunis en PDF"),
  ],
  "details": "Dans les détails", "details_h2": ("Pensé pour la vraie vie", "d'une voiture."),
  "km": ("Kilométrage", "38 400", "Photographiez le compteur : le kilométrage est lu pour vous. Ou dites-le à Siri."),
  "face": "Vos papiers ne s'ouvrent que pour vous.",
  "cal": ("Janv.", "Vignette", "Au Maroc, la date limite est proposée d'office."),
  "siri": "« Quel est le prochain entretien dans Rodo ? »",
  "money": ("5 929", "1 890", "Dirham ou euro", "Vos dépenses dans votre devise."),
  "widget": ("BMW Série 3 · 38 400 km", "Plaquettes de frein avant", "Dans environ 7 semaines", "Widget et Apple Watch", "Le prochain entretien, d'un coup d'œil, sans ouvrir l'app."),
  "invoice": ("1 922 MAD", "05/04/2026", "Factures lues", "Montant et date relevés sur la photo. Vous confirmez, Rodo enregistre."),
  "cloud": ("iCloud, si vous le voulez", "Le même garage sur votre iPhone et votre iPad, avec Se connecter avec Apple."),
  "phrase": "Gratuit. Sans publicité. Sans inscription. Par défaut, vos données restent sur votre téléphone.",
  "conseils": ("Conseils", "Des repères clairs,", "sans jargon."),
  "final": ("Votre voiture vous dira merci.", "Rodo est gratuit, sur iPhone et iPad.", "Télécharger sur l'App Store"),
 },
 "en": {
  "fichier": "index-en.html", "img": "en-",
  "titre": "Rodo: the service book for your car, on iPhone",
  "desc": "Rodo keeps your car's maintenance in one place: service reminders, parts and prices history, spending by category, scanned documents. Free on iPhone and iPad.",
  "ld": "Car service book: maintenance reminders, history, spending, documents and a PDF sale file.",
  "pill": ("New", "Spending by category, invoices read for you"),
  "h1": ("The service book", "for your car."),
  "lede": "Every service at the right mileage, your spending by category, your papers at hand. On iPhone and iPad.",
  "btn": "Download for free", "plus": "Discover the app",
  "alt_hist": "Service history and spending",
  "alt_garage": "Rodo's main screen: the car, its mileage and the upcoming services timeline",
  "alt_docs": "The car's documents with their due dates",
  "mots": ["Oil change", "Air filter", "Brake fluid", "Brake pads", "Timing belt", "Tyres", "Registration", "Insurance",
           "Roadworthiness test", "Road tax", "Spark plugs", "Air conditioning", "Cabin filter", "Battery"],
  "app": "The app", "story_h2": ("All your maintenance.", "In one place."),
  "histoire": [
    ("garage", "Your car", "The right service, at the right mileage.",
     "Oil, filters, brakes, timing belt: Rodo works out every due date from your mileage and reminds you ahead of time.",
     "Rodo's main screen: the car, its mileage and the upcoming services timeline"),
    ("historique", "History and spending", "Every cost, category by category.",
     "The part, the date, the price and the brand. This year's total, the last twelve months, the cost per km. Take a photo of the invoice: the amount and the date are read for you.",
     "Service history with this year's spending and the last twelve months"),
    ("checkday", "Check-day", "Two minutes a week.",
     "Fluid levels, tyre pressure and condition, lights: a simple checklist, and anything wrong stays flagged on the car's screen.",
     "Check-day: this week's checklist"),
    ("documents", "Documents", "Your glovebox, only better.",
     "Insurance, registration, roadworthiness test, road tax: scanned in one go, with their due dates, and protected by Face ID.",
     "The car's documents: insurance, registration and roadworthiness test, with their dates"),
    ("dossier", "Sale file", "Selling day? Everything's ready.",
     "Service book, recorded mileage and documents in a single PDF, to show or send to the buyer.",
     "Sale file: service book, recorded mileage and documents in one PDF"),
  ],
  "details": "The details", "details_h2": ("Built for a car's", "real life."),
  "km": ("Mileage", "38,400", "Take a photo of the odometer: the mileage is read for you. Or just tell Siri."),
  "face": "Your documents only open for you.",
  "cal": ("Jan", "Road tax", "In Morocco, the 31 January deadline is filled in for you."),
  "siri": "“What's the next service in Rodo?”",
  "money": ("5,929", "1,890", "Dirham or euro", "Your spending in your own currency."),
  "widget": ("BMW 3 Series · 38,400 km", "Front brake pads", "In about 7 weeks", "Widget and Apple Watch", "Your next service at a glance, without opening the app."),
  "invoice": ("1,922 MAD", "05/04/2026", "Invoices read for you", "Amount and date picked up from the photo. You confirm, Rodo saves."),
  "cloud": ("iCloud, if you want it", "The same garage on your iPhone and iPad, with Sign in with Apple."),
  "phrase": "Free. No ads. No sign-up. By default, your data stays on your phone.",
  "conseils": None,
  "final": ("Your car will thank you.", "Rodo is free on iPhone and iPad.", "Download on the App Store"),
 },
}
APPLE_SVG = '<svg viewBox="0 0 384 512" width="17" height="20" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'


def accueil(lang):
    T = ACCUEIL[lang]
    im = T["img"]
    etapes = "".join(
        f'<article class="step" data-shot="{i}"><p class="kicker">{k}</p><h3>{t}</h3><p>{d}</p>'
        f'<img class="step-shot" src="img/{im}{n}.jpg" alt="{a}" width="300" height="652" loading="lazy"></article>'
        for i, (n, k, t, d, a) in enumerate(T["histoire"]))
    ecrans = "".join(f'<img class="screen{" on" if i == 0 else ""}" src="img/{im}{n}.jpg" alt="" width="300" height="652" loading="{"eager" if i == 0 else "lazy"}">'
                     for i, (n, *_) in enumerate(T["histoire"]))
    # Bandeau défilant : les mots que l'on écrit vraiment dans un carnet d'entretien.
    bande = "".join(f"<span>{m}</span>" for m in T["mots"])
    # Phrase qui s'éclaire mot à mot au défilement (style.css, animation liée au défilement).
    phrase = " ".join(f'<span class="w">{m}</span>' for m in T["phrase"].split())
    conseils = ""
    if T["conseils"]:
        c = T["conseils"]
        conseils = (f'<section class="band band-alt" id="conseils"><div class="wrap"><p class="eyebrow">{c[0]}</p>'
                    f'<h2 class="big">{c[1]}<br><span class="dim">{c[2]}</span></h2><div class="cards grid3">{cartes}</div></div></section>')
    ld = dict(app_ld, description=T["ld"], url=BASE + ("" if lang == "fr" else T["fichier"]))
    alt = {"fr": "index.html", "en": "index-en.html"}
    switch = ("en", "index-en.html") if lang == "fr" else ("fr", "index.html")
    corps = f"""
<section class="hero">
<div class="aura" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="wrap hero-inner">
<a class="pill rise" href="#histoire"><b>{T["pill"][0]}</b> {T["pill"][1]} <span aria-hidden="true">›</span></a>
<h1 class="rise d1">{T["h1"][0]}<br><span class="grad">{T["h1"][1]}</span></h1>
<p class="lede rise d2">{T["lede"]}</p>
<div class="actions rise d3"><a class="btn btn-lg" href="{STORE}">{APPLE_SVG}{T["btn"]}</a>
<a class="link-more" href="#histoire">{T["plus"]} <span aria-hidden="true">↓</span></a></div>
</div>
<div class="stage">
<figure class="phone side left"><img src="img/{im}historique.jpg" alt="{T["alt_hist"]}" width="300" height="652"></figure>
<figure class="phone main"><img src="img/{im}garage.jpg" alt="{T["alt_garage"]}" width="300" height="652" fetchpriority="high"></figure>
<figure class="phone side right"><img src="img/{im}documents.jpg" alt="{T["alt_docs"]}" width="300" height="652"></figure>
</div>
</section>
<div class="marquee" aria-hidden="true"><div class="track">{bande}{bande}</div></div>

<section class="story" id="histoire"><div class="wrap story-grid">
<div class="story-text"><p class="eyebrow">{T["app"]}</p><h2 class="big">{T["story_h2"][0]}<br><span class="dim">{T["story_h2"][1]}</span></h2>{etapes}</div>
<div class="story-phone" aria-hidden="true"><div class="phone sticky-phone">{ecrans}</div></div>
</div></section>

<section class="details"><div class="wrap">
<p class="eyebrow center">{T["details"]}</p><h2 class="big center">{T["details_h2"][0]}<br><span class="dim">{T["details_h2"][1]}</span></h2>
<div class="bento">
<div class="tile t-km"><p class="kicker">{T["km"][0]}</p><div class="km"><span class="count" data-to="38400">{T["km"][1]}</span><small>km</small></div>
<p>{T["km"][2]}</p></div>
<div class="tile t-face"><svg class="faceid" viewBox="0 0 64 64" aria-hidden="true"><path d="M4 20V12a8 8 0 0 1 8-8h8M44 4h8a8 8 0 0 1 8 8v8M60 44v8a8 8 0 0 1-8 8h-8M20 60h-8a8 8 0 0 1-8-8v-8"/><path d="M22 24v5M42 24v5M32 24v12h-3M24 44q8 6 16 0"/></svg><i class="scan" aria-hidden="true"></i>
<h3>Face ID</h3><p>{T["face"]}</p></div>
<div class="tile t-cal"><div class="cal" aria-hidden="true"><b>{T["cal"][0]}</b><span>31</span></div><h3>{T["cal"][1]}</h3><p>{T["cal"][2]}</p></div>
<div class="tile t-siri"><div class="wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
<h3>Siri</h3><p>{T["siri"]}</p></div>
<div class="tile t-money"><div class="money" aria-hidden="true"><span>{T["money"][0]} <b>MAD</b></span><span>{T["money"][1]} <b>€</b></span></div><h3>{T["money"][2]}</h3><p>{T["money"][3]}</p></div>
<div class="tile t-widget"><div class="widget" aria-hidden="true"><p class="w-car">{T["widget"][0]}</p><p class="w-task">{T["widget"][1]}</p><p class="w-when">{T["widget"][2]}</p><div class="w-bar"><i></i></div></div>
<div><h3>{T["widget"][3]}</h3><p>{T["widget"][4]}</p></div></div>
<div class="tile t-invoice"><div class="invoice" aria-hidden="true"><i></i><i></i><i></i><b>{T["invoice"][0]}</b><em>{T["invoice"][1]}</em></div><div><h3>{T["invoice"][2]}</h3><p>{T["invoice"][3]}</p></div></div>
<div class="tile t-cloud"><svg viewBox="0 0 64 44" class="cloud" aria-hidden="true"><path d="M18 40h30a12 12 0 0 0 1-24 16 16 0 0 0-30-3A13 13 0 0 0 18 40z"/></svg><div><h3>{T["cloud"][0]}</h3><p>{T["cloud"][1]}</p></div></div>
</div></div></section>

<section class="statement"><div class="wrap"><p class="words">{phrase}</p></div></section>
{conseils}
<section class="final"><div class="aura small" aria-hidden="true"><i></i><i></i></div><div class="wrap">
<img class="app-icon" src="apple-touch-icon.png" alt="" width="120" height="120">
<h2 class="big center">{T["final"][0]}</h2>
<p class="lede center">{T["final"][1]}</p>
<a class="btn btn-lg" href="{STORE}">{T["final"][2]}</a></div></section>"""
    page = (head(T["fichier"], T["titre"], T["desc"], lang=lang, alt=alt, jsonld=ld, og_type="website")
            + header(lang, switch=switch) + (fr(corps) if lang == "fr" else corps) + footer(lang))
    open(T["fichier"], "w", encoding="utf-8").write(page)
    SITEMAP.append((T["fichier"], date_reelle(T["fichier"], T, corps)))


accueil("fr")
accueil("en")


# ---------------------------------------------------------------------------------------------------------------
# Assistance, confidentialité (FR + EN), mentions légales, 404
# ---------------------------------------------------------------------------------------------------------------
simple("support.html", "Assistance — Rodo",
 "Besoin d'aide avec Rodo ? Contact, sauvegarde du garage, synchronisation iCloud et questions fréquentes.",
 "De l'aide pour votre garage.",
 "Rodo est un carnet d'entretien qui vit sur votre téléphone. Si quelque chose coince, deux minutes suffisent en général pour le résoudre.",
 f"""<h2>Nous contacter</h2>
<div class="note"><strong>{MAIL_HTML}</strong><br>Décrivez le souci, avec le modèle de votre iPhone et la version de Rodo (visible dans Réglages → À propos).<br><br><a class="btn" href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{MAIL_HTML}?subject=Assistance%20Rodo">Écrire un email</a></div>
<ul><li>Une réponse arrive en général sous 48 h.</li><li>Une capture d'écran aide presque toujours à comprendre plus vite.</li></ul>
<h2>Questions fréquentes</h2>
<h3>Comment sauvegarder mon garage ?</h3>
<p>Depuis l'écran principal, ouvrez <code>Réglages → Compte &amp; sauvegarde</code> et touchez « Exporter le garage ». Un fichier reprenant tout votre garage (voitures, historique, documents) est généré, à conserver où vous voulez.</p>
<h3>Comment retrouver mon garage sur un autre appareil ?</h3>
<p>Depuis <code>Réglages → Compte &amp; sauvegarde</code>, connectez-vous avec Apple. C'est entièrement facultatif : vos données se synchronisent alors via votre propre espace iCloud, jamais via un serveur de l'app.</p>
<h3>Rodo fonctionne-t-il sans connexion internet ?</h3>
<p>Oui, entièrement. La connexion n'est utile que si vous activez la synchronisation iCloud entre appareils.</p>
<h3>Comment changer le jour du check-day hebdomadaire ?</h3>
<p>Ouvrez l'écran Check-day, puis le menu <code>···</code> en haut à droite → « Personnaliser » : vous y choisissez le jour et les éléments à vérifier.</p>
<h3>J'ai supprimé une voiture par erreur, puis-je la récupérer ?</h3>
<p>Seule une sauvegarde exportée au préalable permet de la restaurer — voir la première question. Sans export, la suppression est définitive.</p>""",
 alt={"fr": "support.html", "en": "support-en.html"}, switch=("en", "support-en.html"))

simple("support-en.html", "Support — Rodo",
 "Need help with Rodo? Contact, backing up your garage, iCloud sync and frequently asked questions.",
 "Help for your garage.",
 "Rodo is a car maintenance log that lives on your phone. If something isn't working, it usually takes two minutes to fix.",
 f"""<h2>Contact us</h2>
<div class="note"><strong>{MAIL_HTML}</strong><br>Describe the problem, with your iPhone model and your Rodo version (shown in Settings → About).<br><br><a class="btn" href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{MAIL_HTML}?subject=Rodo%20support">Send an email</a></div>
<ul><li>We usually reply within 48 hours.</li><li>A screenshot almost always helps us understand faster.</li></ul>
<h2>Frequently asked questions</h2>
<h3>How do I back up my garage?</h3>
<p>From the main screen, open <code>Settings → Account &amp; backup</code> and tap “Export the garage”. A file containing your whole garage (cars, history, documents) is created, to keep wherever you like.</p>
<h3>How do I get my garage on another device?</h3>
<p>In <code>Settings → Account &amp; backup</code>, sign in with Apple. It is entirely optional: your data then syncs through your own iCloud storage, never through a server run by the app.</p>
<h3>Does Rodo work offline?</h3>
<p>Yes, completely. A connection is only needed if you turn on iCloud sync between devices.</p>
<h3>How do I change the day of the weekly check-day?</h3>
<p>Open the Check-day screen, then the <code>···</code> menu at the top right → “Customize”: choose the day and the items to check.</p>
<h3>I deleted a car by mistake. Can I get it back?</h3>
<p>Only a backup exported beforehand can restore it (see the first question). Without an export, deletion is permanent.</p>""",
 lang="en", alt={"fr": "support.html", "en": "support-en.html"}, switch=("fr", "support.html"))

simple("confidentialite.html", "Politique de confidentialité — Rodo",
 "Politique de confidentialité de Rodo : données locales par défaut, synchronisation iCloud facultative, autorisations demandées, Face ID.",
 "Politique de confidentialité",
 f"Dernière mise à jour · {date_fr(CONFIDENTIALITE_MAJ)}",
 f"""<div class="note"><strong>Par défaut, rien ne quitte votre téléphone.</strong> Voitures, historique d'entretien, documents et photos restent uniquement dans l'app, sur cet appareil.</div>
<h2>Données locales</h2>
<p>Sans connexion à un compte, Rodo fonctionne entièrement en local : aucune donnée n'est envoyée où que ce soit, ni vers un serveur de l'éditeur, ni vers un tiers. Désinstaller l'app sans avoir exporté de sauvegarde efface ces données définitivement — c'est pour cette raison que Rodo propose un export manuel (<code>Réglages → Compte &amp; sauvegarde</code>).</p>
<h2>Synchronisation iCloud (facultative)</h2>
<p>En vous connectant avec Apple depuis les réglages de l'app, vous pouvez synchroniser votre garage entre vos appareils. Cette synchronisation passe exclusivement par <strong>votre propre espace iCloud personnel</strong> — jamais par un serveur appartenant à l'éditeur de Rodo ni à un tiers. L'éditeur n'a, à aucun moment, accès au contenu de cet espace.</p>
<p>Vous pouvez vous déconnecter à tout moment. Vos données restent alors sur l'appareil ; seule la synchronisation future s'arrête.</p>
<h2>Autorisations demandées</h2>
<p>Chacune de ces autorisations sert uniquement à la fonctionnalité correspondante, et peut être refusée sans empêcher le reste de l'app de fonctionner :</p>
<ul><li><strong>Appareil photo :</strong> scanner un compteur kilométrique, un numéro VIN, une carte grise, une facture ou un document administratif.</li>
<li><strong>Face ID ou code :</strong> protéger l'ouverture des scans de vos documents. La reconnaissance est faite par iOS : Rodo ne reçoit ni n'enregistre aucune donnée de votre visage.</li>
<li><strong>Notifications :</strong> vous prévenir d'une échéance d'entretien et vous rappeler le check-day.</li>
<li><strong>Calendrier :</strong> ajouter, si vous l'activez, vos échéances administratives à votre calendrier personnel.</li></ul>
<p>Pour joindre une photo déjà prise (une facture, par exemple), Rodo utilise le sélecteur de photos d'iOS : seule l'image que vous choisissez est transmise à l'app, sans accès à votre photothèque.</p>
<h2>Widget, Apple Watch et Siri</h2>
<p>Le widget, l'app Apple Watch et les raccourcis Siri lisent les données de Rodo sur vos propres appareils. Ils n'affichent que le nom de la voiture, les entretiens et leurs dates : jamais un scan ni un numéro de document.</p>
<h2>Ce que Rodo ne fait pas</h2>
<p>Aucun outil d'analyse d'usage, de suivi publicitaire ou de revente de données n'est intégré à l'app. Rodo ne contient aucune publicité.</p>
<h2>Contact</h2>
<p>Pour toute question sur cette politique ou vos données, écrivez à <strong>{MAIL_HTML}</strong>.</p>""",
 alt={"fr": "confidentialite.html", "en": "privacy.html"}, switch=("en", "privacy.html"))

simple("privacy.html", "Privacy policy — Rodo",
 "Rodo privacy policy: data stays on your device by default, optional iCloud sync, permissions requested, Face ID.",
 "Privacy policy",
 f"Last updated · 3 December 2026",
 f"""<div class="note"><strong>By default, nothing leaves your phone.</strong> Cars, maintenance history, documents and photos stay in the app, on this device only.</div>
<h2>Data on your device</h2>
<p>Without signing in, Rodo works entirely offline: no data is sent anywhere, neither to a server run by the developer nor to any third party. Deleting the app without exporting a backup permanently erases this data, which is why Rodo offers a manual export (<code>Settings → Account &amp; backup</code>).</p>
<h2>iCloud sync (optional)</h2>
<p>By signing in with Apple in the app's settings, you can sync your garage across your devices. Sync goes exclusively through <strong>your own personal iCloud storage</strong>, never through a server owned by Rodo's developer or by a third party. The developer never has access to this content.</p>
<p>You can sign out at any time. Your data then stays on the device; only future syncing stops.</p>
<h2>Permissions requested</h2>
<p>Each permission is used only for the matching feature, and can be refused without stopping the rest of the app from working:</p>
<ul><li><strong>Camera:</strong> scan an odometer, a VIN, a registration certificate, an invoice or an administrative document.</li>
<li><strong>Face ID or passcode:</strong> protect access to your scanned documents. Recognition is handled by iOS: Rodo never receives or stores any data about your face.</li>
<li><strong>Notifications:</strong> remind you of upcoming maintenance and of your check-day.</li>
<li><strong>Calendar:</strong> if you turn it on, add your document deadlines to your personal calendar.</li></ul>
<p>To attach a photo you already took (an invoice, for example), Rodo uses the iOS photo picker: only the image you choose is shared with the app, with no access to your photo library.</p>
<h2>Widget, Apple Watch and Siri</h2>
<p>The widget, the Apple Watch app and Siri shortcuts read Rodo's data on your own devices. They only show the car's name, maintenance items and their dates, never a scan or a document number.</p>
<h2>What Rodo does not do</h2>
<p>The app contains no usage analytics, no advertising tracking and no data resale. Rodo has no ads.</p>
<h2>Contact</h2>
<p>For any question about this policy or your data, write to <strong>{MAIL_HTML}</strong>.</p>""",
 lang="en", alt={"fr": "confidentialite.html", "en": "privacy.html"}, switch=("fr", "confidentialite.html"))

simple("mentions-legales.html", "Mentions légales — Rodo",
 "Mentions légales du site Rodo : éditeur, contact et hébergement.",
 "Mentions légales", "Informations sur l'éditeur et l'hébergeur de ce site.",
 f"""<h2>Éditeur</h2>
<p>Ce site et l'application Rodo sont édités par Mohamed Berrada, à titre personnel. Contact : <strong>{MAIL_HTML}</strong>.</p>
<h2>Hébergement</h2>
<p>GitHub Pages, service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Contenu</h2>
<p>Les conseils publiés sont des repères généraux. Ils ne remplacent ni le carnet d'entretien de votre voiture, ni l'avis d'un professionnel, ni les textes officiels.</p>
<h2>Données personnelles</h2>
<p>Ce site ne dépose aucun cookie et ne contient aucun outil de mesure d'audience ni de publicité. Pour l'application, voir la <a href="confidentialite.html">politique de confidentialité</a>.</p>""")

# 404 : GitHub Pages sert 404.html à la racine du site pour toute adresse inconnue ; liens absolus car l'adresse
# demandée peut être dans un sous-dossier qui n'existe pas.
page404 = head("404.html", "Page introuvable — Rodo", "Cette page n'existe pas ou a été déplacée.", og_type="website").replace(
    '<link rel="canonical" href="https://simodi.github.io/rodo/404.html">', '<meta name="robots" content="noindex">')
page404 += (header() + fr(f'<section class="band-head"><div class="wrap"><h1>Cette page n\'existe pas.</h1><p class="lede">Elle a peut-être été déplacée. '
            f'Les conseils sont tous sur l\'accueil.</p><a class="btn" href="index.html">Retour aux conseils</a></div></section>') + footer())
page404 = re.sub(r'(href|src)="(?!https?:|#|mailto|&#)([^"]+)"', lambda m: f'{m.group(1)}="{BASE}{"" if m.group(2) == "index.html" else m.group(2)}"', page404)
open("404.html", "w", encoding="utf-8").write(page404)

# Plan du site, à déclarer dans Google Search Console (robots.txt devrait être à la racine de simodi.github.io : hors de ce dépôt).
urls = "".join(f"<url><loc>{BASE + ('' if f == 'index.html' else f)}</loc><lastmod>{d}</lastmod></url>" for f, d in SITEMAP)
open("sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
json.dump(DATES, open(DATES_FICHIER, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print(len(SITEMAP), "pages + 404 + sitemap.xml")
