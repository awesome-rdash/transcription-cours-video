"""Le bas de page."""

import re

from mise_en_forme.personnes_du_cours import auteurs_support, intervenants, noms


def pied(infos, provisoire=False):
    """Règle CSS : « Support par : organisme / auteur / année », puis « S3 - UE 2.11 - CM 7 titre »."""

    def champ(cle):
        return str(infos.get(cle) or "").strip()

    auteurs = noms(auteurs_support(infos) or intervenants(infos))
    annee = re.search(r"\d{4}", champ("date_video"))
    support = " / ".join(m for m in (champ("organisme"), auteurs, annee[0] if annee else "") if m)
    semestre = champ("semestre")
    cours = [
        f"S{semestre}" if semestre.isdigit() else semestre,
        f"UE {champ('ue_numero')}" if champ("ue_numero") else "",
        f"{champ('type')} {champ('numero')} {champ('titre')}".strip() if champ("numero") else champ("titre"),
    ]
    lignes = [f"Support par : {support}" if support else "", " - ".join(m for m in cours if m)]
    if provisoire:
        lignes[1] = f"Version provisoire - {lignes[1]}"
    # Tout ce qui n'est pas lettre ou chiffre est codé : un guillemet ou « </style> » casserait la page.
    texte_css = re.sub(r"[^\w ]", lambda m: f"\\{ord(m[0]):x} ", "\n".join(m for m in lignes if m))
    return f'@page {{ @bottom-left {{ content: "{texte_css}"; }} }}'
