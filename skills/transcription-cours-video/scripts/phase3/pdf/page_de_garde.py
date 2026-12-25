"""La page de garde."""

from html import escape

from mise_en_forme.markdown_en_html import integrer
from mise_en_forme.personnes_du_cours import etiquette, intervenants, noms
from socle.horodatages_affiches import date_fr, hms


def garde(infos, logo, provisoire=False):
    """Une information absente ne laisse ni ligne ni étiquette vide."""

    def champ(cle):
        return escape(str(infos.get(cle) or ""))

    def reunir(separateur, *morceaux):
        return separateur.join(m for m in morceaux if m)

    ue = reunir(" · ", f"UE {champ('ue_numero')}" if infos.get("ue_numero") else "", champ("ue_nom"))
    seance = reunir(" ", champ("type"), champ("numero"))
    orateurs = intervenants(infos)
    faits = {
        etiquette("Intervenant", "Intervenants", orateurs): escape(noms(orateurs)),
        "Année universitaire": champ("annee_universitaire"),
        "Semestre": champ("semestre"),
        "Date de la vidéo": escape(date_fr(infos.get("date_video")) or ""),
        "Durée": hms(infos["duree"]) if infos.get("duree") else "",
    }
    diplome = reunir(" · ", champ("diplome"), champ("annee_etude"))
    ecole = reunir(
        "",
        f'<div class="organisme">{champ("organisme")}</div>' if infos.get("organisme") else "",
        f'<div class="diplome">{diplome}</div>' if diplome else "",
    )
    etablissement = reunir("", image(logo), f"<div>{ecole}</div>" if ecole else "")
    return f"""<div class="garde">
<div class="centre">{'<div class="provisoire">Version provisoire</div>' if provisoire else ""}
{f'<div class="ue">{ue}</div>' if ue else ""}
<h1>{champ("titre")}</h1>
{f'<div class="seance">{seance}</div>' if seance else ""}
</div>
<div class="bas">{"".join(f"<div><span>{k}</span><b>{v}</b></div>" for k, v in faits.items() if v)}</div>
{f'<div class="etablissement">{etablissement}</div>' if etablissement else ""}
</div>"""


def image(chemin):
    return f'<img src="{integrer(chemin)}" alt="">' if chemin and chemin.is_file() else ""
