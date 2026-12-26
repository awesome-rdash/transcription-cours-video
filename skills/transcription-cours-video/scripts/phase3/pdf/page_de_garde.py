"""La page de garde : de quel cours il s'agit, son plan, et comment le texte a été fait."""

import re

from mise_en_forme.markdown_en_html import integrer
from mise_en_forme.mention_relecture_humaine import etendue
from mise_en_forme.personnes_du_cours import etiquette, intervenants, noms
from phase3.pdf.briques_html import reunir, texte
from phase3.pdf.intitules_du_cours import periode, seance, unite
from socle.horodatages_affiches import date_fr, duree_fr


def garde(infos, logo, texte_redige, provisoire=False):
    """Une information absente ne laisse ni ligne ni étiquette vide."""
    # Un pivot assemblé avant la 0.16.0 n'a que la durée de l'enregistrement.
    duree = infos.get("duree_du_cours") or infos.get("duree")
    orateurs = intervenants(infos)
    faits = {
        etiquette("Intervenant", "Intervenants", orateurs): noms(orateurs),
        "Période": periode(infos),
        "Mise en ligne": date_fr(infos.get("date_video")),
        "Durée": duree_fr(duree) if duree else "",
    }
    diplome = reunir(" · ", texte(infos.get("diplome")), texte(infos.get("annee_etude")))
    return f"""<div class="garde">
<div class="haut">
<div class="etablissement"><div><b>{texte(infos.get("organisme"))}</b>{diplome}</div>{image(logo)}</div>
{'<div class="provisoire">Version provisoire</div>' if provisoire else ""}
<div>{etiquettes(infos)}</div>
<h1>{texte(infos["titre"])}</h1>
<div class="faits">{"".join(f"<div><span>{k}</span><b>{texte(v)}</b></div>" for k, v in faits.items() if v)}</div>
</div>
{plan(texte_redige)}
<p class="origine">{origine(infos, provisoire)}</p>
</div>"""


def etiquettes(infos):
    classes = {"seance": seance(infos), "ue": unite(infos)}
    return "".join(f'<span class="{classe}">{texte(v)}</span>' for classe, v in classes.items() if v)


def plan(texte_redige):
    """Les grandes parties du texte rédigé, en liens, avec leur numéro. Rien si le texte n'en a pas."""
    parties = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', texte_redige)
    liens = "".join(f'<li><a href="#{ancre}">{titre}</a></li>' for ancre, titre in parties)
    return f'<div class="plan"><h2>Dans ce cours</h2><ol>{liens}</ol></div>' if liens else ""


def origine(infos, provisoire):
    """« Provisoire » vient de l'état du cours : sans relecture humaine, un cours peut être définitif."""
    r, debut = infos.get("relecture_humaine"), "Transcription du cours rédigée par une IA"
    if not r:
        attente = " Version provisoire dans l'attente de la validation humaine." if provisoire else ""
        return f"{debut} sans relecture humaine.{attente}"
    qui = f" ({texte(r['par'])})" if r.get("par") else ""
    fin = " Version provisoire." if provisoire else ""
    return f"{debut}, relue{' en partie' if etendue(r) else ''} par un humain{qui}.{fin}"


def image(chemin):
    return f'<img src="{integrer(chemin)}" alt="">' if chemin and chemin.is_file() else ""
