"""Les passages reconnus, recoupés aux fins de phrase et aux silences."""

from types import SimpleNamespace


def fin_de_phrase(mots, suivant):
    """Vrai s'il faut couper avant `suivant` : silence, fin de phrase, ou passage déjà long."""
    duree, signe = mots[-1].end - mots[0].start, mots[-1].word.strip()[-1:]
    return (
        suivant.start - mots[-1].end > 1.5
        or (signe in ".?!…" and duree > 4)
        or (signe in ",;:" and duree > 15)
        or duree > 25
    )


def reunir(mots):
    return SimpleNamespace(start=mots[0].start, end=mots[-1].end, text="".join(m.word for m in mots), words=mots)


def heures_des_mots(passage, decalage):
    """Le début de chaque mot, au sens de split(). Whisper coupe parfois un mot en deux : la suite n'a pas d'espace."""
    mots = [m for m in passage.words or [] if m.word.strip()]
    return [round(float(m.start) + decalage, 2) for n, m in enumerate(mots) if not n or m.word[0].isspace()]


def en_phrases(segments):
    """Coupe les passages de 30 s aux fins de phrase et aux silences, d'après l'heure de chaque mot."""
    for segment in segments:
        if not segment.words:
            yield segment
            continue
        mots = []
        for mot in segment.words:
            if mots and fin_de_phrase(mots, mot):
                yield reunir(mots)
                mots = []
            mots.append(mot)
        yield reunir(mots)
