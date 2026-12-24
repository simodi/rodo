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
    "permis": '<path d="M6 14h52a3 3 0 0 1 3 3v30a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V17a3 3 0 0 1 3-3z"/><circle cx="19" cy="27" r="5"/><path d="M10 42c1-6 5-8 9-8s8 2 9 8M36 24h16M36 32h16M36 40h9"/>',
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

# Drapeaux ronds, dessinés (et non en émojis : Windows affiche « FR » et « MA » à la place). Le pays est dit une seule fois
# par écran, dans le sélecteur ou au-dessus du titre, et jamais sur chaque carte (demande de l'utilisateur, 23 décembre 2026 :
# sobriété des pages Apple).
_FR = '<svg class="drapeau" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M0 0h24v24H0z"/><path fill="#0055a4" d="M0 0h8v24H0z"/><path fill="#ef4135" d="M16 0h8v24h-8z"/></svg>'
_MA = '<svg class="drapeau" viewBox="0 0 24 24" aria-hidden="true"><path fill="#c1272d" d="M0 0h24v24H0z"/><path fill="none" stroke="#006233" stroke-width="1.5" stroke-linejoin="round" d="M12 5.2l4 12.2-10.4-7.5h12.8L8 17.4z"/></svg>'
DRAPEAUX = {"fr": _FR, "ma": _MA, "deux": f'<span class="duo">{_FR}{_MA}</span>'}
NOMS = {"fr": "France", "ma": "Maroc", "deux": "France et Maroc"}
LIBELLES = {"fr": "Selon la loi française", "ma": "Selon la loi marocaine", "deux": "Valable en France et au Maroc"}
# Pays de chaque article. Un conseil d'entretien vaut partout ; un papier dépend de la loi d'un pays.
PAYS = {"papiers-voiture-france.html": "fr", "controle-technique.html": "fr", "assurance-auto-france.html": "fr",
        "carte-grise-france.html": "fr", "permis-conduire-france.html": "fr", "crit-air-zfe-france.html": "fr",
        "papiers-voiture-maroc.html": "ma", "vignette-maroc-2027.html": "ma", "assurance-auto-maroc.html": "ma",
        "visite-technique-maroc.html": "ma", "carte-grise-mutation-maroc.html": "ma", "permis-conduire-renouvellement-maroc.html": "ma"}
# La même démarche dans l'autre pays, proposée en haut de l'article : un lecteur arrivé de Google au mauvais endroit la trouve tout de suite.
JUMELLES = [("papiers-voiture-france.html", "papiers-voiture-maroc.html"), ("controle-technique.html", "visite-technique-maroc.html"),
            ("assurance-auto-france.html", "assurance-auto-maroc.html"), ("carte-grise-france.html", "carte-grise-mutation-maroc.html"),
            ("permis-conduire-france.html", "permis-conduire-renouvellement-maroc.html")]
AUTRE_PAYS = {a: b for a, b in JUMELLES} | {b: a for a, b in JUMELLES}


def pays_de(fn):
    return PAYS.get(fn, "deux")


def passage(pays):
    """Au-dessus du titre d'un passage qui ne vaut que pour un pays, dans un article commun."""
    return f'<p class="portee">{DRAPEAUX[pays]}{"En France" if pays == "fr" else "Au Maroc"}</p>'


def sujet(fn, titre="h3"):
    """Tuile d'un article : pictogramme, titre, résumé. En liste compacte sur téléphone (style.css)."""
    t, r = ARTICLES[fn]
    return (f'<a class="sujet" href="{fn}"><svg class="glyphe" viewBox="0 0 64 64" aria-hidden="true">{PICTOS[PICTO_ARTICLE.get(fn, "cle")]}</svg>'
            f'<span class="sujet-texte"><{titre}>{t}</{titre}><span>{r}</span></span></a>')


def lies(fn, related):
    """« À lire aussi ». Le pays n'est écrit que s'il diffère de celui de l'article ouvert."""
    out = ""
    for r in related:
        t, d = ARTICLES[r]
        pays = f'<small>{NOMS[pays_de(r)]}</small>' if pays_de(r) not in (pays_de(fn), "deux") else ""
        out += f'<a class="lien" href="{r}"><span><strong>{t}</strong>{pays}<span>{d}</span></span></a>'
    return f'<div class="liens">{out}</div>'


def bandeau_pays(fn):
    """En haut de l'article : sélecteur France / Maroc quand la démarche existe dans les deux pays, sinon le pays seul."""
    if fn in AUTRE_PAYS:
        fr_, ma_ = (fn, AUTRE_PAYS[fn]) if pays_de(fn) == "fr" else (AUTRE_PAYS[fn], fn)
        choix = "".join(f'<a href="{f}"{" aria-current=" + chr(34) + "page" + chr(34) if f == fn else ""}>{DRAPEAUX[p]}{NOMS[p]}</a>' for p, f in (("fr", fr_), ("ma", ma_)))
        return f'<nav class="segments" aria-label="Pays">{choix}</nav>'
    return f'<p class="portee">{DRAPEAUX[pays_de(fn)]}{NOMS[pays_de(fn)]}</p>'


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
    # Au clavier ou avec un lecteur d'écran, évite de retraverser le menu sur chaque page ; invisible autrement.
    passer = "Aller au contenu" if lang == "fr" else "Skip to content"
    return (f'<a class="passer" href="#contenu">{passer}</a><header class="site"><div class="wrap"><a class="brand" href="{accueil}">Rodo<span>.</span></a>'
            f'<nav class="top">{conseils}<a href="{aide[1]}">{aide[0]}</a>{sw}'
            f'<a class="nav-btn" href="{STORE}">App Store</a></nav></div></header><main id="contenu" tabindex="-1">')


def footer(lang="fr"):
    if lang == "en":
        liens = (f'<a href="{STORE}">App Store</a><a href="support-en.html">Support</a><a href="privacy.html">Privacy</a>', "Car maintenance log for iPhone and iPad.")
    else:
        liens = (f'<a href="{STORE}">App Store</a><a href="support.html">Assistance</a><a href="confidentialite.html">Confidentialité</a>'
                 f'<a href="index.html#conseils">Conseils</a><a href="papiers-voiture-france.html">Papiers en France</a><a href="papiers-voiture-maroc.html">Papiers au Maroc</a><a href="mentions-legales.html">Mentions légales</a>', "Le carnet d'entretien de votre voiture, sur iPhone et iPad.")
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


def mise_en_page(h1, lede, body, meta="", lang="fr", aside_app=True, bandeau=""):
    """Bande de titre pleine largeur, puis texte (65 caractères par ligne au plus, pour rester lisible) et colonne
    latérale : sommaire et rappel de l'app, collée en haut de l'écran pendant la lecture."""
    body, titres = toc(body)
    som_titre = "Dans cet article" if lang == "fr" else "On this page"
    sommaire = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in titres)
    app = ""
    if aside_app:
        app = (f'<div class="side-app"><div class="phone"><img src="img/garage.jpg" alt="" width="300" height="652" loading="lazy"></div>'
               + ('<p><strong>Rodo</strong>, le carnet d\'entretien de votre voiture. Gratuit sur iPhone et iPad.</p>' if lang == "fr"
                  else '<p><strong>Rodo</strong>, the maintenance log for your car. Free on iPhone and iPad.</p>')
               + f'<a class="btn" href="{STORE}">{"Télécharger" if lang == "fr" else "Download"}</a></div>')
    aside = f'<aside class="side"><div class="sticky">' + (f'<p class="label">{som_titre}</p><ol class="toc">{sommaire}</ol>' if titres else "") + app + '</div></aside>'
    return (f'<div class="progress" aria-hidden="true"></div><section class="band-head"><div class="wrap">{bandeau}<h1>{h1}</h1>{meta}<p class="lede">{lede}</p></div></section>'
            f'<div class="wrap article-layout"><article class="prose">{body}</article>{aside}</div>')


CTA = f"""<div class="cta"><h2 class="cta-title">Gardez tout ça sans y penser</h2>
<p>Rodo est le carnet d'entretien de votre voiture : rappels d'entretien, historique des pièces et des prix, dépenses par poste, documents scannés et dossier de vente PDF. Gratuit sur iPhone et iPad.</p>
<a class="btn" href="{STORE}">Télécharger Rodo</a></div>"""

# Image de partage propre à chaque article (WhatsApp, Facebook, X, Google Discover) : le titre et le pictogramme du sujet,
# au lieu de la même image générique pour tout le site. Le lecteur reconnaît le sujet avant même de lire le lien.
# Le nom du fichier porte une empreinte du contenu : un titre modifié donne un nouveau nom, que WhatsApp et Facebook
# rechargent au lieu de garder l'ancienne image en cache. Rendu par Chrome sans fenêtre, seulement si l'image manque.
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PICTO_ARTICLE = {"papiers-voiture-france.html": "historique", "visite-technique-maroc.html": "phare", "assurance-auto-france.html": "papiers", "carte-grise-france.html": "carte_grise", "permis-conduire-france.html": "permis", "crit-air-zfe-france.html": "PICTO_AIR", "papiers-voiture-maroc.html": "historique", "carte-grise-mutation-maroc.html": "carte_grise", "permis-conduire-renouvellement-maroc.html": "permis", "assurance-auto-maroc.html": "papiers", "courroie-de-distribution.html": "courroie", "controle-technique.html": "phare", "vignette-maroc-2027.html": "recu", "buee-pare-brise.html": "PICTO_PAREBRISE",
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
        liens = lies(fn, related)
        contenu = body + CTA + f'<h2 class="also">À lire aussi</h2>{liens}'
        image = image_article(fn, h1)
        jsonld["image"] = BASE + image
        out = (head(fn, title, desc, jsonld=jsonld, image=image) + header() +
               fr(mise_en_page(h1, lede, contenu, meta=f'<p class="meta">{LIBELLES[pays_de(fn)]} · Mis à jour le {date_fr(date)}</p>', bandeau=bandeau_pays(fn))) + footer())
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
 "Vignette 2027 au Maroc : à payer du 1er au 31 janvier. Calculez le montant de votre voiture, payez en ligne, et régularisez les anciens impayés.",
 "Vignette 2027 au Maroc : montants, date limite et paiement",
 "La vignette (taxe spéciale annuelle sur les véhicules) se paie chaque année en janvier. Voici les repères pour la payer à temps, sans file d'attente.",
 """<div class="note"><strong>À retenir :</strong> paiement du 1er au 31 janvier 2027. Après cette date, une majoration s'applique.</div>
<h2>Combien coûte la vignette ?</h2>
<p>Le montant dépend de deux informations écrites sur votre carte grise : la <strong>puissance fiscale</strong> (en chevaux fiscaux, CV) et le <strong>carburant</strong>. Choisissez les vôtres :</p>
<div class="calcul" id="calcul-vignette" hidden><p class="label">Votre vignette</p><div class="champs"><label>Puissance fiscale<select id="v-cv"><option value="0">Moins de 8 CV</option><option value="1">8 à 10 CV</option><option value="2">11 à 14 CV</option><option value="3">15 CV et plus</option></select></label><label>Carburant<select id="v-carb"><option value="0">Essence</option><option value="1">Diesel</option><option value="2">100 % électrique</option></select></label></div><p class="resultat"><output id="v-montant" for="v-cv v-carb">350 DH</output><span>à payer avant le 31 janvier 2027</span></p></div>
<p>Le barème complet, appliqué ces dernières années pour une voiture de particulier :</p>
<div class="tbl"><table class="cartes"><thead><tr><th>Puissance fiscale</th><th>Essence</th><th>Diesel</th></tr></thead><tbody>
<tr><td data-label="Puissance">Moins de 8 CV</td><td data-label="Essence">350 DH</td><td data-label="Diesel">700 DH</td></tr>
<tr><td data-label="Puissance">8 à 10 CV</td><td data-label="Essence">650 DH</td><td data-label="Diesel">1 500 DH</td></tr>
<tr><td data-label="Puissance">11 à 14 CV</td><td data-label="Essence">3 000 DH</td><td data-label="Diesel">6 000 DH</td></tr>
<tr><td data-label="Puissance">15 CV et plus</td><td data-label="Essence">8 000 DH</td><td data-label="Diesel">20 000 DH</td></tr>
</tbody></table></div>
<p>Les voitures 100 % électriques en sont exonérées. Pour les hybrides, les informations publiées se contredisent : vérifiez votre cas sur le site officiel avant de payer.</p>
<div class="note"><strong>Et en 2027 ?</strong> Le projet de loi de finances 2027 ne touche pas à ce barème : il ajoute seulement des exonérations pour des organismes précis (Coupe du monde 2030 notamment). Il a été voté le 7 décembre 2026 ; au 23 décembre, nous n'avons pas trouvé sa publication au Bulletin officiel. Le montant exact de votre voiture s'affiche au moment du paiement sur le site officiel : c'est lui qui fait foi.</div>
<h2>Quand la payer ?</h2>
<ul><li><strong>Voiture déjà en circulation :</strong> du 1er au 31 janvier de chaque année.</li>
<li><strong>Voiture neuve mise en circulation dans l'année :</strong> dans un délai qui court à partir de la carte grise. Renseignez-vous au moment de l'achat.</li></ul>
<figure class="mois" aria-label="Janvier 2027 : paiement du 1er au 31"><figcaption><strong>Janvier 2027</strong><span>Paiement sans majoration</span></figcaption><div class="jours"><b>L</b><b>M</b><b>M</b><b>J</b><b>V</b><b>S</b><b>D</b><span class="vide"></span><span class="vide"></span><span class="vide"></span><span class="vide"></span><span class="ok">1</span><span class="ok">2</span><span class="ok">3</span><span class="ok">4</span><span class="ok">5</span><span class="ok">6</span><span class="ok">7</span><span class="ok">8</span><span class="ok">9</span><span class="ok">10</span><span class="ok">11</span><span class="ok">12</span><span class="ok">13</span><span class="ok">14</span><span class="ok">15</span><span class="ok">16</span><span class="ok">17</span><span class="ok">18</span><span class="ok">19</span><span class="ok">20</span><span class="ok">21</span><span class="ok">22</span><span class="ok">23</span><span class="ok">24</span><span class="ok">25</span><span class="ok">26</span><span class="ok">27</span><span class="ok">28</span><span class="ok">29</span><span class="ok">30</span><span class="ok fin">31</span></div><p class="apres">1er février : pénalité et majoration</p></figure>
<p>Attention : en 2027, le <strong>31 janvier tombe un dimanche</strong>. N'attendez pas le dernier week-end, quand les sites de paiement sont les plus chargés.</p>
<p>Payer en retard coûte plus cher : une pénalité et une majoration s'ajoutent au montant, de l'ordre de <strong>10 % dès février</strong> selon les guides consultés, puis un peu plus chaque mois. Le plus simple est de ne pas dépasser le 31 janvier.</p>
<h2>Comment la payer ?</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("carte_grise", "Carte grise", cls="neutre") + """</div><p><strong>Prenez la carte grise.</strong> La puissance fiscale et le carburant qui y figurent fixent le montant.</p></li><li><div class="boutons">""" + tuile("paiement", "En ligne", cls="neutre") + """</div><p><strong>Payez en ligne,</strong> sur le site officiel <a href="https://www.mavignette.ma">mavignette.ma</a> ou depuis l'application de votre banque, dès les premiers jours de janvier.</p></li><li><div class="boutons">""" + tuile("recu", "Reçu", cls="neutre") + """</div><p><strong>Gardez le reçu.</strong> C'est lui qui prouve le paiement en cas de contrôle ou de vente de la voiture.</p></li></ol>
<h2>Des vignettes impayées sur une voiture de plus de 10 ans ?</h2>
<p>Le Parlement a ajouté à la loi de finances 2027 une régularisation exceptionnelle. Pour une voiture de <strong>plus de dix ans</strong>, les vignettes impayées d'<strong>avant 2026</strong> seraient effacées, avec leurs pénalités.</p>
<ul><li><strong>La condition :</strong> payer la vignette due au titre de <strong>2026</strong>, entre le 1er janvier et le 31 décembre 2027.</li>
<li><strong>Ce n'est pas automatique :</strong> sans ce paiement, les arriérés restent dus.</li>
<li><strong>Ce n'est pas une exonération :</strong> la vignette 2027 et les suivantes restent à payer.</li></ul>
<div class="note">Attendez la publication de la loi au Bulletin officiel, ou demandez confirmation à la Direction générale des impôts, avant de compter dessus.</div>
<h2>Ne plus l'oublier</h2>
<p>La vignette tombe toujours en janvier, au moment où l'on pense à tout sauf à la voiture. Notez la date, et gardez le reçu au même endroit que la carte grise et l'assurance.</p>
<p>Dans Rodo, la vignette a sa ligne dans les documents de la voiture : la date limite du 31 janvier est proposée d'office, et vous pouvez photographier le reçu. Si vous activez l'ajout au Calendrier, l'échéance s'y inscrit avec une alerte.</p>
<p class="sources">Sources : barème et dates recoupés sur plusieurs guides marocains (O'Voiture, Wafir, Virage, Infopratique) et le site officiel mavignette.ma, consultés le 3 décembre 2026 ; projet de loi de finances 2027 (n° 60-26), texte déposé au Parlement, lu le 4 décembre 2026 : articles 260 (exonérations) modifié, 262 (tarifs) inchangé. La page de la Direction générale des impôts n'a pas pu être lue directement. Arriérés des voitures de plus de dix ans : Finances News Hebdo (8 décembre 2026) et Auditus (9 décembre 2026), consultés le 23 décembre 2026.</p>""",
 "Vignette 2027", "Calculez le montant, et payez avant le 31 janvier.",
 ["papiers-voiture-maroc.html", "carte-grise-mutation-maroc.html", "assurance-auto-maroc.html"], publie="2026-12-03")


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
""" + passage("fr") + """<h2>Combien ça coûte en France ?</h2>
<p>Comptez en général entre 400 et 700 € dans un garage indépendant pour le kit avec pompe à eau, posé. Les écarts sont larges selon le moteur (de 250 à plus de 1 000 €) : demandez un devis qui précise « kit complet avec pompe à eau ».</p>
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
 "Contrôle technique en France : dates et résultats — Rodo",
 "Contrôle technique en France : quand le passer, les trois résultats, l'amende, et 10 minutes de vérifications pour éviter la contre-visite.",
 "Contrôle technique en France : quand le faire, et comment éviter la contre-visite",
 "Une bonne partie des contre-visites tient à une ampoule grillée ou à un pneu usé : des défauts qu'on aurait vus soi-même en dix minutes, la veille.",
 """<div class="note"><strong>À retenir :</strong> premier contrôle avant les 4 ans de la voiture, puis tous les 2 ans, et 2 mois pour la contre-visite.</div>
<h2>Quand passer le contrôle ?</h2>
<p>Une voiture particulière passe son premier contrôle technique dans les 6 mois qui précèdent le 4e anniversaire de sa première mise en circulation (la date est sur la carte grise, case B). Ensuite, c'est tous les 2 ans. Pour vendre une voiture de plus de 4 ans, il faut aussi remettre à l'acheteur un contrôle de moins de 6 mois.</p>
<p>Rouler sans contrôle à jour expose à une amende, en général de <strong>135 €</strong>, et l'assureur peut s'en servir en cas de sinistre lié à l'état de la voiture. La date du prochain contrôle est indiquée sur le procès-verbal remis à la fin de la visite.</p>
<div class="note">Le prix n'est pas fixé par l'État : chaque centre affiche le sien, et les écarts sont importants d'une ville à l'autre. Comparer deux ou trois centres proches vaut la peine.</div>
<h2>Les trois résultats possibles</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("papiers", "Favorable", "A", cls="neutre") + """</div><p><strong>Favorable.</strong> Aucune défaillance majeure ni critique. D'éventuelles défaillances mineures sont notées, sans contre-visite : c'est le moment de les faire réparer tranquillement.</p></li><li><div class="boutons">""" + tuile("delai", "Défavorable", "S", cls="orange") + """</div><p><strong>Défaillance majeure : contre-visite.</strong> Vous pouvez encore rouler, mais vous avez 2 mois pour réparer et faire la contre-visite. Passé ce délai, il faut repasser un contrôle complet, et le payer à nouveau.</p></li><li><div class="boutons">""" + tuile("danger", "Critique", "R", cls="rouge") + """</div><p><strong>Défaillance critique.</strong> Le contrôle ne vaut que pour le jour même : dès le lendemain, la voiture ne doit plus rouler tant qu'elle n'est pas réparée et repassée en contre-visite. Prévoyez donc de quoi rentrer.</p></li></ul>
<h2>Les défauts qui reviennent le plus souvent</h2>
<p>Les bilans publiés chaque année placent toujours les mêmes postes en tête des contre-visites : l'<strong>éclairage</strong> et les <strong>pneus</strong>, devant les freins. Environ une voiture sur cinq repart avec une contre-visite, et beaucoup de ces défauts se voient sans outil.</p>
<ul class="reglages"><li><div class="boutons">""" + tuile("phare", "Feux", cls="neutre") + """</div><p><strong>Une ampoule grillée</strong> ou un phare mal réglé. Feux de croisement, de route, stop, clignotants, recul et éclairage de plaque : tout est testé.</p></li><li><div class="boutons">""" + tuile("pneu", "Pneus", cls="neutre") + tuile("usure", "Usure", cls="neutre") + """</div><p><strong>Des pneus trop usés</strong> (la limite légale est de 1,6 mm, repérée par les petits témoins dans les rainures), entaillés, ou différents sur un même essieu.</p></li><li><div class="boutons">""" + tuile("frein", "Freins", cls="neutre") + """</div><p><strong>Un freinage déséquilibré</strong> entre la gauche et la droite, ou un frein à main trop faible. C'est mesuré sur un banc : difficile à vérifier soi-même, mais un bruit ou une voiture qui tire au freinage doit alerter.</p></li><li><div class="boutons">""" + tuile("impact", "Pare-brise", cls="neutre") + tuile("essuie_glace", "Essuie-glaces", cls="neutre") + """</div><p><strong>Un impact dans le champ de vision</strong> du conducteur, des essuie-glaces qui laissent des traces, ou un lave-glace vide.</p></li><li><div class="boutons">""" + tuile("moteur", "Voyant moteur", cls="orange") + """</div><p><strong>Un voyant allumé</strong> au tableau de bord, notamment le voyant moteur : il annonce souvent un défaut de dépollution, contrôlée elle aussi.</p></li><li><div class="boutons">""" + tuile("ceinture", "Ceintures", cls="neutre") + """</div><p><strong>Une ceinture qui se bloque mal</strong> ou s'enroule mal, une plaque d'immatriculation illisible ou mal fixée.</p></li></ul>
<h2>Dix minutes la veille</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("phare", "Feux", cls="neutre") + """</div><p><strong>Faites le tour des feux.</strong> Le soir, garé face à un mur ou une vitrine, allumez chaque feu et regardez le reflet. Pour les stops, demandez à quelqu'un d'appuyer sur la pédale.</p></li><li><div class="boutons">""" + tuile("pneu", "Pneus", cls="neutre") + """</div><p><strong>Regardez les pneus.</strong> Si la bande de roulement arrive au niveau des petits témoins d'usure, ils sont à changer avant le contrôle, pas après.</p></li><li><div class="boutons">""" + tuile("niveaux", "Niveaux", cls="neutre") + """</div><p><strong>Remplissez le lave-glace</strong> et vérifiez que les balais essuient sans laisser de traces.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Carte grise", cls="neutre") + """</div><p><strong>Prenez la carte grise</strong> et le procès-verbal du contrôle précédent : le centre en a besoin, et l'ancien PV aide à repérer les défauts déjà signalés.</p></li></ol>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, le contrôle technique a sa ligne dans les documents de chaque voiture : vous y notez sa date de fin de validité et vous photographiez le procès-verbal, qui reste à portée de main pour la contre-visite ou la vente. Si vous activez l'ajout au Calendrier, l'échéance s'y inscrit avec une alerte.</p>
<p>Le Check Day, la petite liste de vérifications de la semaine, passe justement par les postes qui font échouer le plus de contrôles : feux, pneus, essuie-glaces et niveaux. Fait régulièrement, il évite de les découvrir le jour de la visite.</p>
<p class="sources">Sources : service-public.gouv.fr (contrôle technique d'une voiture, fiche relue le 23 décembre 2026), ministère de la Transition écologique et ministère de l'Économie, consultés le 3 décembre 2026.</p>""",
 "Contrôle technique", "Quand le faire, les résultats, et comment éviter la contre-visite.",
 ["papiers-voiture-france.html", "carte-grise-france.html", "freins-plaquettes-usure.html", "pneus-quand-changer.html"], publie="2026-12-03")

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
""" + passage("ma") + """<h2>Au Maroc : souvent des « conditions sévères »</h2>
<p>Les carnets d'entretien ont presque tous deux colonnes : usage normal et <strong>conditions sévères</strong>. Ce qui fait basculer dans la seconde, c'est justement le quotidien de beaucoup de conducteurs au Maroc : la <strong>chaleur</strong> de l'été, la <strong>poussière</strong> des pistes et des chantiers, les petits trajets et les bouchons en ville. Chercher la colonne « conditions sévères » de votre carnet est souvent plus juste que de prendre l'intervalle normal.</p>
<p>La poussière touche aussi le <strong>filtre à air</strong> : si vous roulez souvent sur piste, faites-le contrôler à chaque vidange.</p>
""" + passage("ma") + """<h2>Combien coûte une vidange au Maroc ?</h2>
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
<p>Pensez aussi aux dates : assurance, <a href="controle-technique.html">contrôle technique</a> ou <a href="visite-technique-maroc.html">visite technique</a>, carte grise et, au Maroc, la <a href="vignette-maroc-2027.html">vignette à payer en janvier</a>. Elles se rappellent par le calendrier plutôt que par le kilométrage, et ce sont celles qu'on oublie le plus souvent.</p>""",
 "Calendrier d'entretien", "Quoi faire et quand, élément par élément.",
 ["vidange-quand-la-faire.html", "courroie-de-distribution.html", "papiers-voiture-france.html", "papiers-voiture-maroc.html"])

article("vendre-voiture-prouver-entretien.html",
 "Vendre sa voiture : prouver son entretien — Rodo",
 "Ce que demande un acheteur d'occasion et comment prouver que votre voiture a été bien entretenue : historique daté, factures, papiers, kilométrage cohérent.",
 "Vendre sa voiture d'occasion : comment prouver son entretien",
 "« Elle a toujours été bien entretenue » ne convainc personne. Ce qui convainc, c'est de pouvoir le montrer.",
 """<h2>Ce que cherche vraiment l'acheteur</h2>
<p>Un acheteur d'occasion a peur de deux choses : la panne cachée et le kilométrage qui ne correspond pas à l'état de la voiture. Tout ce que vous pouvez montrer pour lever ces doutes améliore votre position quand vient le moment de négocier.</p>
<h2>Les quatre preuves qui comptent</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("historique", "Historique", cls="neutre") + """</div><p><strong>Un historique daté :</strong> chaque entretien avec sa date, son kilométrage et les pièces changées.</p></li><li><div class="boutons">""" + tuile("recu", "Factures", cls="neutre") + """</div><p><strong>Les factures :</strong> une copie lisible vaut mieux qu'un souvenir. Photographiez-les au fur et à mesure.</p></li><li><div class="boutons">""" + tuile("papiers", "Papiers", cls="neutre") + """</div><p><strong>Des papiers à jour :</strong> carte grise, attestation d'assurance, <a href="controle-technique.html">contrôle technique</a> de moins de 6 mois en France ; au Maroc, <a href="visite-technique-maroc.html">visite technique</a> et reçu de la vignette.</p></li><li><div class="boutons">""" + tuile("compteur", "Kilométrage", cls="neutre") + """</div><p><strong>Un kilométrage cohérent :</strong> des relevés réguliers dans le temps montrent une progression crédible.</p></li></ol>
<h2>Le problème du carnet papier</h2>
<p>Il se perd, se froisse, se tache, et personne ne peut vérifier qu'il est complet. Un dossier propre, daté et facile à lire rassure bien davantage.</p>
<h2>Comment présenter le dossier</h2>
<p>Mettez-le dans l'annonce plutôt que d'attendre qu'on vous le demande. Une annonce qui annonce « historique complet disponible » attire des acheteurs plus sérieux et fait gagner du temps aux deux côtés.</p>
<div class="note">La vente se termine par le changement de carte grise, et les règles diffèrent : lisez <a href="carte-grise-france.html">la démarche en France</a> ou <a href="carte-grise-mutation-maroc.html">la démarche au Maroc</a>.</div>
<h2>Comment Rodo vous aide</h2>
<p>Rodo garde l'historique au fil de l'eau et génère en un geste un dossier PDF : entretiens, attestation de kilométrage, scans des documents. Le jour de la vente, il est déjà prêt.</p>""",
 "Vendre sa voiture d'occasion", "Comment prouver son entretien à l'acheteur.",
 ["carte-grise-france.html", "carte-grise-mutation-maroc.html", "vidange-quand-la-faire.html", "calendrier-entretien-voiture.html"], date="2026-12-03")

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
 ["controle-technique.html", "visite-technique-maroc.html", "pneus-quand-changer.html", "calendrier-entretien-voiture.html"], date="2026-12-04", publie="2026-12-04")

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
""" + passage("fr") + """<h2>L'hiver en montagne, en France</h2>
<p>Du <strong>1er novembre au 31 mars</strong>, dans certaines communes de 34 départements de montagne, il faut des pneus hiver, ou des chaînes ou chaussettes à neige dans le coffre. Les pneus hiver se reconnaissent au symbole d'une montagne avec un flocon (3PMSF) : avec le marquage « M+S » seul, il faut aussi des chaînes.</p>
<p>On lit partout que l'oubli coûte 135 €. Selon une réponse du ministère de l'Intérieur au Sénat en février 2026, cette sanction n'était pas encore applicable. En revanche, le panneau rond qui impose les chaînes sur une route enneigée, lui, peut déjà valoir une amende.</p>
<h2>Comment Rodo vous aide</h2>
<p>Le Check Day de Rodo, la petite liste de vérifications de la semaine, comprend la pression et l'état des pneus. Un pneu signalé à surveiller reste affiché sur l'écran de la voiture tant qu'il n'est pas réglé. Quand vous les changez, notez « Pneus avant » ou « Pneus arrière » dans l'historique, avec la date, le kilométrage, le prix et la facture : vous saurez toujours l'âge de vos pneus sans devoir lire le flanc.</p>
<p class="sources">Sources : Michelin, Continental et Allopneus (témoins d'usure, lecture du code DOT, âge des pneus), Allianz et préfecture des Alpes-de-Haute-Provence pour la limite légale française, consultés le 4 décembre 2026. Pneus hiver : service-public.gouv.fr (équipements obligatoires), Generali, jechange.fr et guichetcartegrise.com, consultés le 23 décembre 2026.</p>""",
 "Pneus : quand les changer", "Témoins d'usure, date de fabrication et défauts visibles.",
 ["controle-technique.html", "visite-technique-maroc.html", "freins-plaquettes-usure.html", "calendrier-entretien-voiture.html"], date="2026-12-04", publie="2026-12-04")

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
<ol class="reglages"><li><div class="boutons">""" + tuile("delai", "Échéance", cls="neutre") + """</div><p><strong>Repérez la date de fin</strong> sur votre attestation : c'est elle qui compte, pas la date à laquelle vous avez payé.</p></li><li><div class="boutons">""" + tuile("paiement", "Renouveler", cls="neutre") + """</div><p><strong>Renouvelez avant l'échéance</strong>, pas le jour même : comparez deux ou trois offres un mois avant, c'est le moment où vous avez le choix.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Dans la voiture", cls="neutre") + """</div><p><strong>Ayez l'attestation à chaque trajet</strong>, avec la carte grise et votre permis, et remplacez-la dès que la nouvelle arrive.</p></li></ol>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, l'assurance a sa ligne dans les papiers de chaque voiture : photographiez l'attestation, Rodo lit la date d'échéance et vous la propose. Il vous rappelle ensuite l'échéance <strong>un mois puis une semaine avant</strong>, et toucher le rappel ouvre directement les papiers de la voiture. Les scans sont protégés par Face ID.</p>
<p class="sources">Sources : Code des assurances (loi 17-99), version consolidée publiée par l'ACAPS, articles 120, 130, 131 et 134, consulté le 4 décembre 2026. Les montants peuvent changer avec la loi : en cas de doute, renseignez-vous auprès de votre assureur.</p>""",
 "Assurance auto", "Ce que l'on risque à la laisser expirer, et comment l'éviter.",
 ["papiers-voiture-maroc.html", "vignette-maroc-2027.html", "visite-technique-maroc.html"], date="2026-12-10", publie="2026-12-10")

article("carte-grise-mutation-maroc.html",
 "Carte grise au Maroc : changer de propriétaire — Rodo",
 "Acheter ou vendre une voiture d'occasion au Maroc : les étapes de la mutation de la carte grise, le délai de 30 jours, les papiers et le coût en dirhams.",
 "Carte grise au Maroc : changer de propriétaire après une vente",
 "La voiture est vendue, les clés sont données. Il reste une formalité, et tant qu'elle n'est pas faite, la voiture est encore au nom du vendeur.",
 """<div class="note"><strong>À retenir :</strong> l'acheteur a 30 jours après la légalisation du contrat pour déposer le dossier de mutation. La demande commence en ligne, puis se termine en agence.</div>
<h2>Les étapes, dans l'ordre</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("historique", "En ligne", cls="neutre") + """</div><p><strong>Créez la demande en ligne,</strong> sur <a href="https://www.mutationvehicule.ma">mutationvehicule.ma</a>. Le vendeur saisit la vente et reçoit un code. L'acheteur complète sa partie avec ce code.</p></li><li><div class="boutons">""" + tuile("phare", "Visite", cls="neutre") + """</div><p><strong>Faites la visite de mutation</strong> dans un centre de visite technique. Elle vérifie que la voiture correspond à sa carte grise. Faites-la avant de signer : c'est aussi une protection pour l'acheteur.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Signature", cls="neutre") + """</div><p><strong>Imprimez, signez et légalisez.</strong> Vendeur et acheteur font légaliser leurs signatures à la commune (moqataa). Reportez ensuite la légalisation sur le site.</p></li><li><div class="boutons">""" + tuile("paiement", "Frais", cls="neutre") + """</div><p><strong>Payez les frais de mutation</strong> une fois le contrat validé, et gardez le reçu.</p></li><li><div class="boutons">""" + tuile("papiers", "Dépôt", cls="neutre") + """</div><p><strong>Déposez le dossier</strong> en agence Barid Cash ou Al Barid Bank habilitée, ou au service d'immatriculation. Demandez le reçu : il sert en attendant la nouvelle carte.</p></li></ol>
<p>Depuis octobre 2026, le dossier peut se déposer du côté de l'acheteur <strong>ou</strong> du vendeur. Avant, il fallait passer par la ville de l'acheteur.</p>
<h2>Les papiers à préparer</h2>
<ul><li>la carte grise d'origine, au nom du vendeur ;</li>
<li>les cartes d'identité du vendeur et de l'acheteur ;</li>
<li>le formulaire de vente signé et légalisé ;</li>
<li>le procès-verbal de la visite de mutation ;</li>
<li>le reçu de la <a href="vignette-maroc-2027.html">vignette</a>, y compris des années précédentes encore dues ;</li>
<li>le reçu des frais de mutation ;</li>
<li>la mainlevée de la banque ou de l'organisme de crédit, si la voiture était financée.</li></ul>
<p>Les listes publiées diffèrent un peu, notamment sur le justificatif de domicile. Prenez-en un : cela peut éviter un second déplacement.</p>
<h2>Combien ça coûte ?</h2>
<p>Les frais de mutation suivent une formule simple : <strong>305 DH, plus 50 DH par cheval fiscal</strong>.</p>
<div class="tbl"><table class="cartes"><thead><tr><th>Puissance fiscale</th><th>Frais de mutation</th></tr></thead><tbody>
<tr><td data-label="Puissance">6 CV</td><td data-label="Frais">605 DH</td></tr>
<tr><td data-label="Puissance">8 CV</td><td data-label="Frais">705 DH</td></tr>
<tr><td data-label="Puissance">10 CV</td><td data-label="Frais">805 DH</td></tr>
<tr><td data-label="Puissance">12 CV</td><td data-label="Frais">905 DH</td></tr>
</tbody></table></div>
<p>Ajoutez la visite de mutation, de l'ordre de 300 DH. En cas de dépôt après les 30 jours, une amende de 500 DH est citée, augmentée de 10 % par mois de retard.</p>
<h2>Avant d'acheter : trois vérifications</h2>
<ul><li><strong>Le numéro de châssis</strong> gravé sur la voiture est le même que sur la carte grise.</li>
<li><strong>Aucune opposition</strong> ne bloque la vente : le site de mutation permet de le vérifier.</li>
<li><strong>Le kilométrage est crédible</strong> face aux factures. Demandez <a href="vendre-voiture-prouver-entretien.html">l'historique d'entretien</a>.</li></ul>
<h2>Comment Rodo vous aide</h2>
<p>Si vous vendez, Rodo réunit l'historique d'entretien, l'attestation de kilométrage et les scans des documents dans un seul PDF. Si vous achetez, ajoutez la voiture dès le premier jour, photographiez la nouvelle carte grise et notez la date de la dernière vidange : vous repartez sur une base claire.</p>
<p class="sources">Sources : demarchesmaroc.com (mis à jour le 21 décembre 2026), maroctl.com, consonews.ma (28 octobre 2026) et Hespress, consultés le 23 décembre 2026. Ce ne sont pas des sites officiels : les montants et les pièces demandées peuvent changer, vérifiez-les sur le site de mutation ou en agence avant de vous déplacer.</p>""",
 "Carte grise : changer de propriétaire", "Les étapes, le délai de 30 jours et le coût au Maroc.",
 ["vendre-voiture-prouver-entretien.html", "papiers-voiture-maroc.html", "vignette-maroc-2027.html"], date="2026-12-23", publie="2026-12-23")

article("permis-conduire-renouvellement-maroc.html",
 "Permis de conduire au Maroc : le renouveler — Rodo",
 "Le permis marocain se renouvelle tous les 10 ans. Délai après l'expiration, démarche en ligne, visite médicale, papiers et coût en dirhams.",
 "Permis de conduire au Maroc : quand et comment le renouveler",
 "Dix ans, c'est assez long pour oublier. La date est pourtant écrite sur la carte, et la démarche se fait maintenant en grande partie en ligne.",
 """<div class="note"><strong>À retenir :</strong> la carte est valable 10 ans. Vous avez ensuite 3 mois au plus pour la renouveler. Une bonne partie de la démarche se fait en ligne.</div>
<h2>Quand le renouveler ?</h2>
<ul><li><strong>Tous les 10 ans :</strong> au plus tard dans les 3 mois qui suivent la date d'expiration.</li>
<li><strong>Après un changement d'identité,</strong> un nom par exemple : dans les 2 mois.</li>
<li><strong>Ancien permis rose en papier :</strong> remplacez-le sans attendre.</li></ul>
<p>En cas de retard, une pénalité de 200 DH est citée, augmentée de 10 % par mois.</p>
<h2>La démarche en ligne</h2>
<p>La NARSA, l'agence de la sécurité routière, a présenté en novembre 2026 la plateforme <a href="https://e-rokhsati.narsa.gov.ma/">E-Rokhsati</a>. Elle sert au renouvellement et au duplicata en cas de perte ou de vol.</p>
<ol class="reglages"><li><div class="boutons">""" + tuile("niveaux", "Médecin", cls="neutre") + """</div><p><strong>Passez la visite médicale</strong> chez un médecin agréé. Le certificat est valable 3 mois : ne la faites pas trop tôt.</p></li><li><div class="boutons">""" + tuile("permis", "Identité", cls="neutre") + """</div><p><strong>Connectez-vous</strong> avec l'identité numérique liée à votre carte nationale, puis saisissez les informations du permis.</p></li><li><div class="boutons">""" + tuile("papiers", "Dossier", cls="neutre") + """</div><p><strong>Envoyez le dossier :</strong> certificat médical, photo et signature. Choisissez l'agence où retirer la carte.</p></li><li><div class="boutons">""" + tuile("paiement", "Paiement", cls="neutre") + """</div><p><strong>Payez et gardez le récépissé.</strong> Il sert de justificatif provisoire jusqu'au retrait.</p></li></ol>
<p>La plateforme est récente. Si elle ne répond pas, une agence Barid Cash ou Al Barid Bank peut vous dire si le dépôt sur place est encore possible près de chez vous.</p>
<h2>Combien ça coûte ?</h2>
<p>Les guides consultés donnent <strong>400 DH</strong> de droits, auxquels s'ajoute la visite médicale, autour de <strong>150 DH</strong>. Ces montants datent d'avant la nouvelle plateforme : c'est celui affiché au moment du paiement qui compte.</p>
<h2>Vos points ne bougent pas</h2>
<p>Changer la carte ne rend pas de points et n'en retire pas. Les guides signalent une exception pour les conducteurs encore en période probatoire (moins de 2 ans de permis) : renseignez-vous dans ce cas.</p>
<h2>Comment Rodo vous aide</h2>
<p>Le permis a sa place dans Rodo, à côté des papiers de la voiture. Photographiez-le : Rodo lit la date d'expiration et vous la propose, puis vous la rappelle <strong>un mois et une semaine avant</strong>. Le scan est protégé par Face ID.</p>
<p class="sources">Sources : Le Matin et maroc.ma (24 novembre 2026) pour E-Rokhsati ; wandaloo.com (30 mars 2026) et maroctl.com, qui cite la loi 52-05, pour les délais et les montants. Consultés le 23 décembre 2026. Vérifiez votre cas auprès de la NARSA.</p>""",
 "Renouveler son permis", "Tous les 10 ans : le délai, la démarche en ligne et le coût.",
 ["papiers-voiture-maroc.html", "assurance-auto-maroc.html", "carte-grise-mutation-maroc.html"], date="2026-12-23", publie="2026-12-23")

PAPIERS = [("vignette-maroc-2027.html", "recu", "Vignette", "Chaque année, avant le 31 janvier", "De 350 à 20 000 DH selon la voiture"),
           ("assurance-auto-maroc.html", "papiers", "Assurance", "À la date de fin écrite sur l'attestation", "De 1 200 à 6 000 DH d'amende, parfois plus, si l'on roule sciemment sans"),
           ("visite-technique-maroc.html", "phare", "Visite technique", "En général chaque année, à partir de 5 ans environ", "De l'ordre de 200 à 320 DH"),
           ("permis-conduire-renouvellement-maroc.html", "permis", "Permis de conduire", "Tous les 10 ans", "3 mois au plus après l'expiration"),
           ("carte-grise-mutation-maroc.html", "carte_grise", "Carte grise", "À la date de fin écrite dessus, et 30 jours après un achat", "305 DH + 50 DH par CV pour changer de propriétaire")]
lignes_papiers = "".join(f'<tr><td data-label="Papier"><span class="elt">{mini(i)}<a href="{f}">{n}</a></span></td><td data-label="Quand">{q}</td><td data-label="À savoir">{a}</td></tr>' for f, i, n, q, a in PAPIERS)
article("papiers-voiture-maroc.html",
 "Papiers de voiture au Maroc : dates et délais — Rodo",
 "Vignette, assurance, visite technique, permis, carte grise : tous les papiers d'une voiture au Maroc, quand les renouveler et ce qu'il faut savoir.",
 "Papiers de voiture au Maroc : tout ce qu'il faut renouveler, et quand",
 "Cinq papiers, cinq rythmes différents. Voici la liste complète sur une seule page, pour vérifier les vôtres en deux minutes.",
 f"""<div class="tbl"><table class="cartes"><thead><tr><th>Papier</th><th>Quand le renouveler</th><th>À savoir</th></tr></thead><tbody>{lignes_papiers}</tbody></table></div>
<p>Touchez un papier pour lire les étapes, les montants et les sources.</p>
<h2>Vérifiez les vôtres en deux minutes</h2>
<ol class="reglages"><li><div class="boutons">{tuile("papiers", "Sortir", cls="neutre")}</div><p><strong>Sortez tout de la boîte à gants</strong> et posez les papiers côte à côte.</p></li><li><div class="boutons">{tuile("delai", "Dates", cls="neutre")}</div><p><strong>Lisez la date de fin</strong> de chacun. Pour la vignette, il n'y a pas de date sur la voiture : cherchez le reçu de l'année.</p></li><li><div class="boutons">{tuile("historique", "Noter", cls="neutre")}</div><p><strong>Notez les dates au même endroit,</strong> et gardez une photo de chaque papier. En cas de perte, vous aurez au moins les numéros.</p></li></ol>
<h2>Dans la voiture, ou à la maison ?</h2>
<p>En cas de contrôle, il faut pouvoir présenter le permis, la carte grise, l'attestation d'assurance et le procès-verbal de la visite technique. Ayez-les à chaque trajet. Quand la voiture reste garée longtemps, mieux vaut ne pas y laisser les originaux : en cas de vol, tout partirait en même temps.</p>
<div class="note">Une photo aide à retrouver une date ou un numéro. Elle ne remplace pas l'original lors d'un contrôle.</div>
<h2>Le mois à surveiller : janvier</h2>
<p>La <a href="vignette-maroc-2027.html">vignette</a> se paie en janvier pour tout le monde. C'est le bon moment pour relire les quatre autres dates, et prendre rendez-vous pour ce qui expire dans l'année.</p>
<h2>Comment Rodo vous aide</h2>
<p>Rodo garde ces papiers dans l'écran de chaque voiture, avec leur date et leur photo, protégés par Face ID. Il vous rappelle chaque échéance <strong>un mois puis une semaine avant</strong>. Pour la vignette, la date du 31 janvier est proposée d'office.</p>
<p class="sources">Les sources et leurs dates de consultation sont indiquées au bas de chaque article. Page vérifiée le 23 décembre 2026.</p>""",
 "Tous les papiers de la voiture", "Vignette, assurance, visite, permis, carte grise : quand les renouveler.",
 ["vignette-maroc-2027.html", "permis-conduire-renouvellement-maroc.html", "carte-grise-mutation-maroc.html"], date="2026-12-23", publie="2026-12-23")

article("visite-technique-maroc.html",
 "Visite technique au Maroc : quand y aller, prix — Rodo",
 "Visite technique au Maroc : à partir de quel âge, tous les combien, le prix en dirhams, les papiers à prendre et 10 minutes de vérifications la veille.",
 "Visite technique au Maroc : quand la faire, et comment la réussir",
 "Une ampoule grillée ou un pneu usé suffit à faire revenir. Dix minutes la veille évitent souvent un second passage.",
 """<div class="note"><strong>À retenir :</strong> la visite se fait dans un centre agréé, en général chaque année une fois la voiture assez âgée. Le centre vous confirme la règle pour votre voiture.</div>
<h2>Quand la faire ?</h2>
<p>Les informations publiées ne concordent pas tout à fait : la plupart indiquent une première visite autour de <strong>5 ans</strong> après la première mise en circulation, puis une visite <strong>chaque année</strong>. La date de la prochaine figure sur le procès-verbal de la précédente : c'est elle qui compte.</p>
<h2>Combien ça coûte ?</h2>
<p>Comptez de l'ordre de <strong>200 à 320 DH</strong> selon le carburant. La visite de mutation, demandée quand on change de propriétaire, est une visite à part : voyez la page sur la <a href="carte-grise-mutation-maroc.html">carte grise</a>.</p>
<h2>Dix minutes la veille</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("phare", "Feux", cls="neutre") + """</div><p><strong>Faites le tour des feux.</strong> Le soir, garé face à un mur, allumez chaque feu et regardez le reflet. Pour les stops, demandez à quelqu'un d'appuyer sur la pédale.</p></li><li><div class="boutons">""" + tuile("pneu", "Pneus", cls="neutre") + """</div><p><strong>Regardez les pneus.</strong> Si la bande de roulement arrive au niveau des petits témoins dans les rainures, ils sont à changer avant la visite, pas après.</p></li><li><div class="boutons">""" + tuile("niveaux", "Niveaux", cls="neutre") + """</div><p><strong>Remplissez le lave-glace</strong> et vérifiez que les balais essuient sans laisser de traces.</p></li><li><div class="boutons">""" + tuile("frein", "Freins", cls="neutre") + """</div><p><strong>Écoutez les freins.</strong> Un bruit à chaque freinage ou une voiture qui tire d'un côté doit passer au garage d'abord : voyez <a href="freins-plaquettes-usure.html">les signes d'usure</a>.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Papiers", cls="neutre") + """</div><p><strong>Prenez la carte grise</strong> et le procès-verbal de la visite précédente.</p></li></ol>
<h2>Comment Rodo vous aide</h2>
<p>Dans Rodo, notez la date de fin de validité et photographiez le procès-verbal : vous êtes prévenu <strong>un mois puis une semaine avant</strong>. Le Check Day, la petite liste de la semaine, passe par les feux, les pneus, les essuie-glaces et les niveaux.</p>
<p class="sources">Sources : DEKRA Maroc, Salama et plusieurs guides marocains, consultés le 3 décembre 2026. Aucune page officielle marocaine n'a pu être lue directement : vérifiez auprès d'un centre agréé.</p>""",
 "Visite technique", "Quand la faire, le prix, et les vérifications de la veille.",
 ["papiers-voiture-maroc.html", "carte-grise-mutation-maroc.html", "freins-plaquettes-usure.html", "pneus-quand-changer.html"], date="2026-12-23", publie="2026-12-23")

article("assurance-auto-france.html",
 "Assurance auto en France : ce que dit la loi — Rodo",
 "Assurance auto en France : obligatoire même pour une voiture qui ne roule pas, fin de la carte verte, et ce que l'on risque sans assurance.",
 "Assurance auto en France : obligatoire, même au garage",
 "Deux idées reçues coûtent cher : croire qu'une voiture à l'arrêt n'a pas besoin d'assurance, et chercher encore la vignette verte sur le pare-brise.",
 """<div class="note"><strong>À retenir :</strong> toute voiture en état de rouler doit être assurée, même garée dans un garage privé. L'assurance se vérifie maintenant avec la plaque d'immatriculation.</div>
<h2>Ce qui est obligatoire</h2>
<p>Le minimum est la <strong>responsabilité civile</strong>, souvent appelée assurance « au tiers » : elle paie les dommages causés aux autres. Vol, incendie, bris de glace et tous risques restent au choix.</p>
<p>L'obligation vaut <strong>même si la voiture ne roule pas</strong>. La seule exception est une voiture clairement hors d'état de circuler, et c'est au propriétaire de pouvoir le prouver.</p>
<h2>La carte verte a disparu</h2>
<p>Depuis le <strong>1er avril 2024</strong>, vous n'avez plus à présenter de papier d'assurance lors d'un contrôle routier. Les forces de l'ordre consultent le fichier des véhicules assurés à partir de votre plaque.</p>
<p>Conséquence pratique : si vous changez de voiture ou d'assureur, vérifiez que la nouvelle immatriculation est bien enregistrée au contrat. Gardez aussi vos coordonnées d'assurance à portée de main pour remplir un constat.</p>
<h2>Ce que l'on risque sans assurance</h2>
<ul class="reglages"><li><div class="boutons">""" + tuile("recu", "Amende", cls="orange") + """</div><p><strong>Amende forfaitaire de 500 €</strong> dans certains cas, si l'infraction est relevée par procès-verbal électronique et que vous n'avez jamais été condamné pour ce motif.</p></li><li><div class="boutons">""" + tuile("danger", "Délit", cls="rouge") + """</div><p><strong>Sinon, jusqu'à 3 750 €.</strong> Rouler sans assurance est un délit. Le permis peut être suspendu et la voiture immobilisée ou confisquée.</p></li></ul>
<h2>Comment Rodo vous aide</h2>
<p>Notez la date d'échéance de votre contrat dans les papiers de la voiture : Rodo vous la rappelle <strong>un mois puis une semaine avant</strong>, le temps de comparer les offres. Vous pouvez y garder une photo du contrat, protégée par Face ID, pour avoir le numéro sous la main.</p>
<p class="sources">Sources : service-public.gouv.fr, « Assurance auto obligatoire » (vérifiée le 10 avril 2026) et « Documents obligatoires lors d'un contrôle routier » (vérifiée le 2 février 2026), consultées le 23 décembre 2026.</p>""",
 "Assurance auto", "Obligatoire même au garage, et la fin de la carte verte.",
 ["papiers-voiture-france.html", "controle-technique.html", "carte-grise-france.html"], date="2026-12-23", publie="2026-12-23")

article("carte-grise-france.html",
 "Carte grise en France : acheter ou vendre — Rodo",
 "Voiture d'occasion en France : la carte grise à demander sous 1 mois, le code de cession, le contrôle technique de moins de 6 mois et les papiers à réunir.",
 "Carte grise en France : les démarches après une vente",
 "Tout se fait en ligne, mais chacun a sa partie et son délai. Voici qui fait quoi, dans le bon ordre.",
 """<div class="note"><strong>À retenir :</strong> le vendeur a 15 jours pour déclarer la vente. L'acheteur a 1 mois pour demander la carte grise à son nom.</div>
<h2>Vous vendez</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("phare", "Contrôle", cls="neutre") + """</div><p><strong>Contrôle technique de moins de 6 mois</strong> si la voiture a plus de 4 ans.</p></li><li><div class="boutons">""" + tuile("historique", "Situation", cls="neutre") + """</div><p><strong>Certificat de situation administrative</strong> de moins de 15 jours, sur <a href="https://histovec.interieur.gouv.fr">HistoVec</a>. Il montre qu'aucune opposition ne bloque la vente.</p></li><li><div class="boutons">""" + tuile("carte_grise", "Carte barrée", cls="neutre") + """</div><p><strong>Barrez la carte grise,</strong> écrivez « Vendu le » avec la date, et signez. Remplissez avec l'acheteur le certificat de cession (cerfa 15776).</p></li><li><div class="boutons">""" + tuile("papiers", "En ligne", cls="neutre") + """</div><p><strong>Déclarez la vente sous 15 jours</strong> sur <a href="https://ants.gouv.fr">ants.gouv.fr</a>. Vous recevez un <strong>code de cession</strong> à donner à l'acheteur. Il est valable 15 jours.</p></li></ol>
<h2>Vous achetez</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("papiers", "Dossier", cls="neutre") + """</div><p><strong>Réunissez les papiers :</strong> code de cession, carte grise barrée, certificat de cession, contrôle technique, justificatif de domicile de moins de 6 mois, permis et assurance.</p></li><li><div class="boutons">""" + tuile("delai", "1 mois", cls="neutre") + """</div><p><strong>Demandez la carte grise sous 1 mois,</strong> sur ants.gouv.fr ou chez un professionnel habilité.</p></li><li><div class="boutons">""" + tuile("recu", "Provisoire", cls="neutre") + """</div><p><strong>Imprimez le certificat provisoire.</strong> Il permet de rouler 1 mois, en France uniquement, en attendant la carte par courrier.</p></li></ol>
<h2>Combien ça coûte ?</h2>
<p>Le prix dépend de la région, de la puissance fiscale et de la voiture : deux personnes ne paient pas la même chose pour le même modèle. Utilisez le <a href="https://www.service-public.gouv.fr/particuliers/vosdroits/R39696">simulateur officiel</a> avant d'acheter, et comptez-le dans votre budget.</p>
<div class="note"><strong>Attention aux sites payants</strong> qui ressemblent au site officiel. L'adresse de l'État se termine par <strong>.gouv.fr</strong>.</div>
<h2>Comment Rodo vous aide</h2>
<p>Si vous vendez, Rodo réunit l'historique d'entretien, l'attestation de kilométrage et les scans des papiers dans un seul PDF. Si vous achetez, ajoutez la voiture dès le premier jour et photographiez la nouvelle carte grise : vous repartez sur une base claire.</p>
<p class="sources">Sources : service-public.gouv.fr, « Carte grise d'un véhicule d'occasion » (vérifiée le 6 février 2026) et « Vendre ou donner son véhicule » (vérifiée le 13 octobre 2026), consultées le 23 décembre 2026. Ces étapes concernent une voiture déjà immatriculée en France.</p>""",
 "Carte grise : acheter ou vendre", "Qui fait quoi, le code de cession et les délais.",
 ["vendre-voiture-prouver-entretien.html", "papiers-voiture-france.html", "controle-technique.html"], date="2026-12-23", publie="2026-12-23")

article("permis-conduire-france.html",
 "Permis de conduire en France : le renouveler — Rodo",
 "Permis de conduire en France : carte valable 15 ans, permis rose valable jusqu'au 19 janvier 2033, renouvellement gratuit en ligne, 25 € en cas de perte.",
 "Permis de conduire en France : jusqu'à quand est-il valable ?",
 "Le grand permis rose est encore valable, mais il a une date de fin. Et le format carte en a une aussi, que presque personne ne regarde.",
 """<div class="note"><strong>À retenir :</strong> la carte est en général valable 15 ans. Le permis rose en trois volets reste valable jusqu'au 19 janvier 2033. Le remplacement est gratuit, hors photo.</div>
<h2>Trouver la date de fin</h2>
<ul><li><strong>Format carte :</strong> la date est écrite dessus, en général 15 ans après la délivrance.</li>
<li><strong>Permis rose en trois volets :</strong> pas de date sur le papier, mais il s'arrête le <strong>19 janvier 2033</strong>. Vous pouvez le remplacer avant.</li></ul>
<p>Pour certains conducteurs (poids lourds, raison médicale), la durée est plus courte.</p>
<h2>Le renouveler</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("permis", "Photo", cls="neutre") + """</div><p><strong>Faites une photo d'identité numérique</strong> avec signature, dans une cabine ou chez un photographe agréé. C'est le seul coût.</p></li><li><div class="boutons">""" + tuile("papiers", "En ligne", cls="neutre") + """</div><p><strong>Faites la demande</strong> sur <a href="https://ants.gouv.fr">ants.gouv.fr</a>, avec une pièce d'identité et un justificatif de domicile.</p></li></ol>
<p>Pour un permis voiture classique, il n'y a pas de visite médicale, sauf si votre permis est déjà soumis à un avis médical.</p>
<h2>Perdu ou volé</h2>
<p>La demande se fait aussi en ligne, mais elle coûte <strong>25 €</strong>. En cas de vol, passez d'abord au commissariat ou à la gendarmerie : le récépissé permet de conduire en France pendant <strong>2 mois</strong>.</p>
<h2>Comment Rodo vous aide</h2>
<p>Le permis a sa place dans Rodo, à côté des papiers de la voiture. Photographiez-le : Rodo lit la date d'expiration et vous la propose, puis vous la rappelle <strong>un mois et une semaine avant</strong>. Le scan est protégé par Face ID.</p>
<p class="sources">Sources : service-public.gouv.fr, fiches sur la durée de validité du permis et le permis rose (vérifiées le 2 février 2026), la perte et le vol (9 juillet 2026) et le renouvellement (13 février 2024), consultées le 23 décembre 2026.</p>""",
 "Renouveler son permis", "15 ans pour la carte, 2033 pour le permis rose, et c'est gratuit.",
 ["papiers-voiture-france.html", "assurance-auto-france.html", "carte-grise-france.html"], date="2026-12-23", publie="2026-12-23")

article("crit-air-zfe-france.html",
 "Crit'Air et ZFE en France : la vignette à 3,85 € — Rodo",
 "Vignette Crit'Air : à quoi elle sert, son prix officiel de 3,85 €, l'amende sans elle, et pourquoi les ZFE existent toujours fin 2026.",
 "Vignette Crit'Air et ZFE : ce qui s'applique encore",
 "On a beaucoup lu que les zones à faibles émissions étaient supprimées. Le Parlement l'a voté, mais le Conseil constitutionnel a annulé cette suppression.",
 """<div class="note"><strong>À retenir :</strong> la vignette coûte 3,85 €, envoi compris, et ne se renouvelle pas. Elle reste obligatoire pour entrer dans une zone à faibles émissions (ZFE).</div>
<h2>Les ZFE ne sont pas supprimées</h2>
<p>Le <strong>21 mai 2026</strong>, le Conseil constitutionnel a annulé l'article de loi qui les supprimait, pour une raison de procédure. Les zones et les règles locales sont donc restées en place. Chaque ville fixe les siennes : à Paris et à Lyon, par exemple, les voitures classées Crit'Air 3 sont concernées depuis janvier 2025. Vérifiez le site de la ville avant de partir, car ces règles peuvent changer.</p>
<h2>À quoi sert la vignette</h2>
<p>Elle classe la voiture selon ses émissions, d'après son carburant et son âge. Elle est demandée dans deux cas : pour circuler dans une <strong>ZFE</strong>, et quand le préfet met en place la <strong>circulation différenciée</strong> lors d'un pic de pollution.</p>
<h2>La demander sans se faire avoir</h2>
<ol class="reglages"><li><div class="boutons">""" + tuile("carte_grise", "Carte grise", cls="neutre") + """</div><p><strong>Prenez la carte grise.</strong> Les informations demandées y figurent.</p></li><li><div class="boutons">""" + tuile("paiement", "3,85 €", cls="neutre") + """</div><p><strong>Commandez sur <a href="https://www.certificat-air.gouv.fr">certificat-air.gouv.fr</a>,</strong> le seul site officiel. Un site qui demande beaucoup plus de 3,85 € n'est pas le bon.</p></li><li><div class="boutons">""" + tuile("PICTO_PAREBRISE", "Pare-brise", cls="neutre") + """</div><p><strong>Collez-la sur le pare-brise.</strong> Elle est valable aussi longtemps que la voiture.</p></li></ol>
<h2>Ce que l'on risque</h2>
<p>Entrer dans une ZFE avec une voiture non autorisée, ou sans vignette, expose en général à une amende forfaitaire de <strong>68 €</strong>.</p>
<h2>Rien à voir avec l'ancienne vignette auto</h2>
<p>Crit'Air n'est pas une taxe annuelle : on la paie une seule fois. Au Maroc, en revanche, une <a href="vignette-maroc-2027.html">vignette se paie chaque année en janvier</a>.</p>
<p class="sources">Sources : service-public.gouv.fr, « Vignette Crit'Air » (vérifiée le 4 décembre 2026) ; L'argus et L'Officiel des transporteurs pour la décision du Conseil constitutionnel ; portail-habitat.fr pour Paris et Lyon. Consultés le 23 décembre 2026.</p>""",
 "Crit'Air et ZFE", "La vignette à 3,85 €, et pourquoi les ZFE existent toujours.",
 ["papiers-voiture-france.html", "controle-technique.html", "carte-grise-france.html"], date="2026-12-23", publie="2026-12-23")

PAPIERS_FR = [("controle-technique.html", "phare", "Contrôle technique", "Avant les 4 ans de la voiture, puis tous les 2 ans", "En général 135 € d'amende s'il est dépassé"),
              ("assurance-auto-france.html", "papiers", "Assurance", "À l'échéance de votre contrat", "Obligatoire même si la voiture ne roule pas"),
              ("carte-grise-france.html", "carte_grise", "Carte grise", "Sous 1 mois après un achat d'occasion", "En ligne sur ants.gouv.fr"),
              ("permis-conduire-france.html", "permis", "Permis de conduire", "Tous les 15 ans pour le format carte", "Permis rose valable jusqu'au 19 janvier 2033"),
              ("crit-air-zfe-france.html", "PICTO_AIR", "Vignette Crit'Air", "Une seule fois par voiture", "3,85 €, obligatoire dans les ZFE")]
lignes_papiers_fr = "".join(f'<tr><td data-label="Papier"><span class="elt">{mini(i)}<a href="{f}">{n}</a></span></td><td data-label="Quand">{q}</td><td data-label="À savoir">{a}</td></tr>' for f, i, n, q, a in PAPIERS_FR)
article("papiers-voiture-france.html",
 "Papiers de voiture en France : dates et délais — Rodo",
 "Contrôle technique, assurance, carte grise, permis, Crit'Air : tous les papiers d'une voiture en France, quand s'en occuper et lesquels présenter.",
 "Papiers de voiture en France : lesquels, et quand s'en occuper",
 "Cinq papiers, cinq rythmes différents. Voici la liste complète sur une seule page, pour vérifier les vôtres en deux minutes.",
 f"""<div class="tbl"><table class="cartes"><thead><tr><th>Papier</th><th>Quand s'en occuper</th><th>À savoir</th></tr></thead><tbody>{lignes_papiers_fr}</tbody></table></div>
<p>Touchez un papier pour lire les étapes, les montants et les sources.</p>
<h2>Que présenter lors d'un contrôle routier ?</h2>
<ul class="reglages"><li><div class="boutons">{tuile("permis", "Permis", cls="neutre")}</div><p><strong>Le permis de conduire,</strong> sur papier ou en version numérique avec France Identité.</p></li><li><div class="boutons">{tuile("carte_grise", "Carte grise", cls="neutre")}</div><p><strong>La carte grise,</strong> ou le certificat provisoire si elle est en cours.</p></li></ul>
<p>Le papier d'assurance n'est <strong>plus demandé</strong> depuis le 1er avril 2024 : tout se vérifie avec la plaque.</p>
<p>Un document oublié expose à une amende pouvant aller jusqu'à 38 €. Vous avez ensuite 5 jours pour le présenter : passé ce délai, elle peut atteindre 750 €.</p>
<h2>Vérifiez les vôtres en deux minutes</h2>
<ol class="reglages"><li><div class="boutons">{tuile("delai", "Dates", cls="neutre")}</div><p><strong>Lisez trois dates :</strong> la prochaine visite sur le procès-verbal du contrôle technique, l'échéance de l'assurance, et la fin du permis.</p></li><li><div class="boutons">{tuile("historique", "Noter", cls="neutre")}</div><p><strong>Notez-les au même endroit,</strong> et gardez une photo de chaque papier.</p></li></ol>
<div class="note">Une photo aide à retrouver une date ou un numéro. Elle ne remplace pas l'original lors d'un contrôle.</div>
<h2>Comment Rodo vous aide</h2>
<p>Rodo garde ces papiers dans l'écran de chaque voiture, avec leur date et leur photo, protégés par Face ID. Il vous rappelle le contrôle technique, l'assurance et le permis <strong>un mois puis une semaine avant</strong> leur échéance.</p>
<p class="sources">Sources : service-public.gouv.fr, « Documents obligatoires lors d'un contrôle routier » (vérifiée le 2 février 2026), consultée le 23 décembre 2026, et les fiches citées au bas de chaque article.</p>""",
 "Tous les papiers de la voiture", "Contrôle technique, assurance, carte grise, permis, Crit'Air.",
 ["controle-technique.html", "assurance-auto-france.html", "carte-grise-france.html"], date="2026-12-23", publie="2026-12-23")

write_articles()

# ---------------------------------------------------------------------------------------------------------------
# Accueil : l'app d'abord (captures de la 1.6), puis les conseils
# ---------------------------------------------------------------------------------------------------------------
PAPIERS_PAYS = {"fr": ["papiers-voiture-france.html", "controle-technique.html", "assurance-auto-france.html", "carte-grise-france.html", "permis-conduire-france.html", "crit-air-zfe-france.html"],
                "ma": ["papiers-voiture-maroc.html", "vignette-maroc-2027.html", "assurance-auto-maroc.html", "visite-technique-maroc.html", "carte-grise-mutation-maroc.html", "permis-conduire-renouvellement-maroc.html"]}
ENTRETIEN = ["calendrier-entretien-voiture.html", "vidange-quand-la-faire.html", "courroie-de-distribution.html", "freins-plaquettes-usure.html", "pneus-quand-changer.html", "buee-pare-brise.html", "essuie-glaces-quand-changer.html", "vendre-voiture-prouver-entretien.html"]
# Un article oublié ici n'aurait aucun lien depuis l'accueil, ou serait rangé dans le mauvais pays : la génération s'arrête.
assert sorted(PAPIERS_PAYS["fr"] + PAPIERS_PAYS["ma"] + ENTRETIEN) == sorted(ARTICLES), "un article n'est pas rangé sur l'accueil"
assert all(pays_de(f) == p for p, l in PAPIERS_PAYS.items() for f in l) and all(pays_de(f) == "deux" for f in ENTRETIEN), "article rangé dans le mauvais pays"
# Sans JavaScript, les deux pays s'affichent l'un sous l'autre avec leur titre ; site.js en fait un sélecteur.
panneaux = "".join(f'<div class="panneau" id="{NOMS[p].lower()}"><h3 class="panneau-titre">{DRAPEAUX[p]}{NOMS[p]}</h3><div class="sujets">{"".join(sujet(f, "h4") for f in l)}</div>'
                   f'<p class="panneau-note">{LIBELLES[p]}. Les sources sont citées dans chaque article.</p></div>' for p, l in PAPIERS_PAYS.items())
CONSEILS = f"""<section class="rubrique" id="conseils"><div class="wrap"><h2 class="big center">Vos papiers.<br><span class="dim">Selon votre pays.</span></h2>
<div class="segments" id="choix-pays" hidden>{"".join(f'<button type="button" data-pays="{NOMS[p].lower()}">{DRAPEAUX[p]}{NOMS[p]}</button>' for p in PAPIERS_PAYS)}</div>{panneaux}</div></section>
<section class="rubrique rubrique-alt" id="entretien"><div class="wrap"><h2 class="big center">Votre entretien.<br><span class="dim">Le même partout.</span></h2>
<p class="portee center">{DRAPEAUX["deux"]}{LIBELLES["deux"]}</p><div class="sujets quatre">{"".join(sujet(f) for f in ENTRETIEN)}</div></div></section>"""
app_ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": "Rodo", "operatingSystem": "iOS, iPadOS",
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
  "titre": "Rodo : le carnet d'entretien de votre voiture, iPhone et iPad",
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
  "money": ("3 141", "290", "Dirham ou euro", "Vos dépenses dans votre devise."),
  "widget": ("BMW Série 3 · 38 400 km", "Plaquettes de frein avant", "Dans environ 7 semaines", "Widget", "Le prochain entretien, d'un coup d'œil, sans ouvrir l'app."),
  "invoice": ("1 620 MAD", "30/06/2026", "Factures lues", "Montant et date relevés sur la photo. Vous confirmez, Rodo enregistre."),
  "ipad": ("Aussi sur iPad.", "Tout en plus grand.", "L'année entière, chaque poste et chaque intervention sur un seul écran. Pour retrouver le même garage sur votre iPhone et votre iPad, activez iCloud. Si vous le voulez.",
           "Rodo sur iPad : dépenses des douze derniers mois, dépenses par poste et historique des entretiens"),
  "phrase": "Gratuit. Sans publicité. Sans inscription. Par défaut, vos données restent sur votre appareil.",
  "conseils": True,
  "faq": ("Des questions ?", "Des réponses.", [
    ("Rodo est-il vraiment gratuit ?", "Oui. Il n'y a ni abonnement, ni publicité, ni achat dans l'app."),
    ("Sur quels appareils fonctionne-t-il ?", "Sur iPhone et iPad, à partir d'iOS 18. Il n'existe pas de version Android pour le moment."),
    ("Faut-il créer un compte ?", "Non. Se connecter avec Apple est facultatif, et ne sert qu'à retrouver le même garage sur vos autres appareils."),
    ("Où sont mes données ?", "Sur votre appareil. Si vous activez la synchronisation, elles passent par votre propre espace iCloud. Les scans de documents sont protégés par Face ID."),
    ("Peut-on suivre plusieurs voitures ?", "Oui. Chaque voiture a son kilométrage, son historique et ses papiers."),
    ("D'où viennent les intervalles d'entretien ?", "Ce sont des repères par type d'entretien, que vous pouvez régler. Le carnet du constructeur reste la référence pour votre modèle."),
    ("Et si je change de téléphone ?", "Exportez une sauvegarde depuis les Réglages, ou activez la synchronisation iCloud avant de changer.")]),
  "final": ("Votre voiture vous dira merci.", "Rodo est gratuit, sur iPhone et iPad.", "Télécharger sur l'App Store"),
 },
 "en": {
  "fichier": "index-en.html", "img": "en-",
  "titre": "Rodo: the service book for your car, iPhone & iPad",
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
  "money": ("3,141", "290", "Dirham or euro", "Your spending in your own currency."),
  "widget": ("BMW 3 Series · 38,400 km", "Front brake pads", "In about 7 weeks", "Widget", "Your next service at a glance, without opening the app."),
  "invoice": ("1,620 MAD", "30/06/2026", "Invoices read for you", "Amount and date picked up from the photo. You confirm, Rodo saves."),
  "ipad": ("Also on iPad.", "Everything, bigger.", "The whole year, every category and every service on a single screen. To keep the same garage on your iPhone and iPad, turn on iCloud. Only if you want to.",
           "Rodo on iPad: spending over the last twelve months, spending by category and service history"),
  "phrase": "Free. No ads. No sign-up. By default, your data stays on your device.",
  "conseils": None,
  "faq": ("Questions?", "Answers.", [
    ("Is Rodo really free?", "Yes. There is no subscription, no advertising and no in-app purchase."),
    ("Which devices does it run on?", "iPhone and iPad, with iOS 18 or later. There is no Android version for now."),
    ("Do I need an account?", "No. Sign in with Apple is optional, and only serves to find the same garage on your other devices."),
    ("Where is my data?", "On your device. If you turn on sync, it goes through your own iCloud space. Document scans are protected by Face ID."),
    ("Can I track several cars?", "Yes. Each car has its own mileage, history and documents."),
    ("Where do the service intervals come from?", "They are guidelines for each type of service, and you can adjust them. The manufacturer's service book remains the reference for your model."),
    ("What if I change phones?", "Export a backup from Settings, or turn on iCloud sync before you switch.")]),
  "final": ("Your car will thank you.", "Rodo is free on iPhone and iPad.", "Download on the App Store"),
 },
}
APPLE_SVG = '<svg viewBox="0 0 384 512" width="17" height="20" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'


def accueil(lang):
    T = ACCUEIL[lang]
    im = T["img"]
    etapes = "".join(
        f'<article class="step" data-shot="{i}"><p class="kicker">{k}</p><h3>{t}</h3><p>{d}</p>'
        f'<div class="phone step-shot"><img src="img/{im}{n}.jpg" alt="{a}" width="300" height="652" loading="lazy"></div></article>'
        for i, (n, k, t, d, a) in enumerate(T["histoire"]))
    ecrans = "".join(f'<img class="screen{" on" if i == 0 else ""}" src="img/{im}{n}.jpg" alt="" width="300" height="652" loading="{"eager" if i == 0 else "lazy"}">'
                     for i, (n, *_) in enumerate(T["histoire"]))
    # Bandeau défilant : les mots que l'on écrit vraiment dans un carnet d'entretien.
    bande = "".join(f"<span>{m}</span>" for m in T["mots"])
    # Phrase qui s'éclaire mot à mot au défilement (style.css, animation liée au défilement).
    phrase = " ".join(f'<span class="w">{m}</span>' for m in T["phrase"].split())
    conseils = ""
    if T["conseils"]:
        conseils = CONSEILS
    q = T["faq"]
    faq = (f'<section class="rubrique" id="questions"><div class="wrap"><h2 class="big center">{q[0]}<br><span class="dim">{q[1]}</span></h2><div class="questions">'
           + "".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in q[2]) + "</div></div></section>")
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

<section class="ipad-section" id="ipad"><div class="wrap">
<h2 class="big center">{T["ipad"][0]}<br><span class="dim">{T["ipad"][1]}</span></h2>
<p class="lede center">{T["ipad"][2]}</p>
<div class="duo-appareils"><figure class="phone ipad"><img src="img/{im}ipad-historique.jpg" alt="{T["ipad"][3]}" width="1000" height="1451" loading="lazy"></figure>
<figure class="phone" aria-hidden="true"><img src="img/{im}garage.jpg" alt="" width="300" height="652" loading="lazy"></figure></div>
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
</div></div></section>

<section class="statement"><div class="wrap"><p class="words">{phrase}</p></div></section>
{conseils}
{faq}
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


# ---------------------------------------------------------------------------------------------------------------
# Empreinte des fichiers (style.css?v=3fa2…). GitHub Pages laisse les navigateurs garder chaque fichier 10 minutes : sans
# elle, un visiteur qui revient juste après une publication reçoit la nouvelle page avec l'ancien style, et les captures
# s'affichent brutes, sans cadre (constaté par l'utilisateur le 24 décembre 2026). L'adresse change dès que le contenu change.
# ---------------------------------------------------------------------------------------------------------------
def empreinte(m):
    chemin = m.group(2) + m.group(3)
    v = hashlib.sha256(open(m.group(3), "rb").read()).hexdigest()[:10]
    return f'{m.group(1)}="{chemin}?v={v}"'


for page in glob.glob("*.html"):
    if page.startswith("google"):  # fichier de validation Google, à ne jamais modifier
        continue
    texte = open(page, encoding="utf-8").read()
    neuf = re.sub(r'(href|src)="((?:https://simodi\.github\.io)?(?:/rodo/)?)(style\.css|site\.js|img/[^"?]+)"', empreinte, texte)
    assert "style.css?v=" in neuf, f"{page} : feuille de style sans empreinte"
    open(page, "w", encoding="utf-8").write(neuf)
