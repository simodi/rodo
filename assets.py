"""Images du site Rodo : icônes, image de partage (1200 × 630) et captures de l'app pour l'accueil.

Usage : python3 assets.py <dossier des captures iPhone FR> [<dossier des captures anglaises de la fiche App Store>]
(les captures 1320 × 2868 de la fiche App Store : 0 garage, 1 dossier de vente, 3 historique,
4 check-day, 5 documents).
Les icônes viennent de marketing/comptes/photo_profil_1024.png (logo Rodo sur fond noir).
L'image de partage est rendue par Chrome sans fenêtre, comme les visuels des réseaux (Fraunces + Work Sans de Google Fonts pour ce rendu local seulement, doré #C6A664).
"""
import base64, io, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LOGO = os.path.join(HERE, "..", "comptes", "photo_profil_1024.png")


def icones():
    logo = Image.open(LOGO).convert("RGB")
    logo.resize((32, 32), Image.LANCZOS).save(os.path.join(HERE, "favicon-32.png"), optimize=True)
    logo.resize((180, 180), Image.LANCZOS).save(os.path.join(HERE, "apple-touch-icon.png"), optimize=True)


def captures(dossier):
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    for i, nom in [(0, "garage"), (1, "dossier"), (3, "historique"), (4, "checkday"), (5, "documents")]:
        im = Image.open(os.path.join(dossier, f"{i}.png")).convert("RGB")
        im.resize((600, 1304), Image.LANCZOS).save(os.path.join(HERE, "img", f"{nom}.jpg"), quality=82, optimize=True, progressive=True)


def captures_en(dossier):
    """Mêmes écrans, app en anglais, pour l'accueil anglais (index-en.html). Les captures viennent du script de la
    fiche App Store anglaise : APP_IPHONE_67_01_garage.png, …_02_dossier, …_04_historique, …_05_checkday, …_06_documents."""
    for fichier, nom in [("01_garage", "garage"), ("02_dossier", "dossier"), ("04_historique", "historique"),
                         ("05_checkday", "checkday"), ("06_documents", "documents")]:
        im = Image.open(os.path.join(dossier, f"APP_IPHONE_67_{fichier}.png")).convert("RGB")
        im.resize((600, 1304), Image.LANCZOS).save(os.path.join(HERE, "img", f"en-{nom}.jpg"), quality=82, optimize=True, progressive=True)


def image_partage(dossier):
    buf = io.BytesIO()
    Image.open(os.path.join(dossier, "0.png")).convert("RGB").resize((440, 956), Image.LANCZOS).save(buf, "JPEG", quality=85)
    shot = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Work+Sans:wght@400;600&display=swap">
<style>*{{margin:0;box-sizing:border-box}}html,body{{width:1200px;height:630px;overflow:hidden;background:#000}}
.b{{position:relative;width:1200px;height:630px;background:radial-gradient(900px 600px at 25% 40%,#2a2417 0%,#000 70%);color:#f5f5f3;font-family:'Work Sans',sans-serif;padding:96px 0 0 90px}}
.brand{{font-family:'Fraunces',serif;font-weight:600;font-size:46px}}.brand span{{color:#c6a664}}
h1{{font-family:'Fraunces',serif;font-weight:600;font-size:66px;line-height:1.06;margin-top:44px;width:640px}}h1 em{{font-style:normal;color:#c6a664}}
p{{font-size:28px;color:#c9c9ce;margin-top:28px}}
img{{position:absolute;right:90px;top:70px;width:330px;border-radius:44px;border:8px solid #2a2620;box-shadow:0 30px 90px rgba(198,166,100,.22)}}
</style></head><body><div class="b"><div class="brand">Rodo<span>.</span></div>
<h1>Le carnet d'entretien <em>de votre voiture.</em></h1><p>Gratuit sur iPhone et iPad</p><img src="{shot}"></div></body></html>"""
    p = os.path.join(HERE, "_og.html")
    open(p, "w", encoding="utf-8").write(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
                    "--virtual-time-budget=8000", f"--screenshot={os.path.join(HERE, 'og-image.jpg')}", f"file://{p}"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    os.remove(p)
    # WhatsApp n'affiche pas l'aperçu d'une image de plus de 300 Ko : JPEG plutôt que PNG.
    png = os.path.join(HERE, "og-image.jpg")
    Image.open(png).convert("RGB").save(png, "JPEG", quality=86, optimize=True, progressive=True)


if __name__ == "__main__":
    # python3 assets.py <captures FR> [<captures EN>]
    icones(); captures(sys.argv[1]); image_partage(sys.argv[1])
    if len(sys.argv) > 2:
        captures_en(sys.argv[2])
    print("ok")
