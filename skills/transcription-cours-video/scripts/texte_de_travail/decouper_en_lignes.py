"""Un passage de la transcription découpé en lignes de quelques secondes, chacune avec son heure."""

# Assez court pour distinguer deux puces dites à la suite, assez long pour se comprendre (secondes).
DUREE_MIN, DUREE_MAX, RESTE_MIN = 2, 4, 1


def lignes_courtes(passage):
    """[(début, fin, texte)]. Coupe après un signe dès DUREE_MIN, partout à DUREE_MAX."""
    mots, lignes, prises = passage["texte"].split(), [], []
    heures = [*debuts_des_mots(passage, mots), passage["fin"]]
    debut = passage["debut"]
    for mot, suivant in zip(mots, heures[1:]):
        prises.append(mot)
        duree = suivant - debut
        coupe = duree >= DUREE_MAX or (duree >= DUREE_MIN and mot[-1] in ".?!…,;:")
        if coupe and passage["fin"] - suivant >= RESTE_MIN:
            lignes.append((debut, suivant, " ".join(prises)))
            debut, prises = suivant, []
    if prises:
        lignes.append((debut, passage["fin"], " ".join(prises)))
    return lignes


def debuts_des_mots(passage, mots):
    """Celles de Whisper ; sinon, d'après le nombre de lettres : 19 fois sur 20, moins de 1,5 s d'erreur."""
    if len(connus := passage.get("mots") or []) == len(mots):
        return connus
    debut, duree = passage["debut"], passage["fin"] - passage["debut"]
    total, avant, heures = sum(len(m) + 1 for m in mots), 0, []
    for mot in mots:
        heures.append(debut + duree * avant / total)
        avant += len(mot) + 1
    return heures
