"""Le nom du PDF livré."""

import re


def nom_pdf(infos):
    """S3 - UE 2.11 - CM 4 - Titre.pdf ; ce qui n'est pas connu disparaît."""
    semestre = str(infos.get("semestre") or "")
    morceaux = [
        f"S{semestre}" if semestre.isdigit() else semestre,
        f"UE {infos['ue_numero']}" if infos.get("ue_numero") else "",
        f"{infos.get('type') or ''} {infos['numero']}" if infos.get("numero") else "",
        infos["titre"][:120],
    ]
    # Les caractères interdits dans un nom de fichier Windows deviennent des espaces.
    propres = [" ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", m).split()) for m in morceaux]
    return " - ".join(m for m in propres if m) + ".pdf"
