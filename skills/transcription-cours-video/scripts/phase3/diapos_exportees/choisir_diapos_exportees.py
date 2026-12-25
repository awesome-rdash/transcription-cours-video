"""Les diapos que le PDF et le fichier des cartes montrent. Les données du cours, elles, les gardent toutes."""


def diapos_exportees(diapos):
    """Sans texte ni point à trancher, une diapo n'est pas reprise : son titre de partie passe à la suivante."""
    gardees, titres = [], []
    for d in diapos:
        titres += d["parties"]
        if d["texte"] or points_ouverts(d):
            gardees.append({**d, "parties": titres})
            titres = []
    return gardees


def points_ouverts(diapo):
    return sorted((p for p in diapo["points"] if p["etat"] == "ouvert"), key=lambda p: p["t"])
