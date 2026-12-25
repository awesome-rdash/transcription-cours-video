"""L'audio d'un cours recomposé : les extraits bout à bout, dans un seul fichier."""

HZ = 44100
DEBIT = 128_000


def trames(fichier, debut, fin):
    """Les échantillons de l'extrait. Comptés depuis le début du fichier, comme le fait la transcription."""
    import av

    premier, dernier, lus = round(debut * HZ), None if fin is None else round(fin * HZ), 0
    with av.open(str(fichier)) as entree:
        vers = av.AudioResampler(format="fltp", layout="stereo", rate=HZ)
        for trame in entree.decode(audio=0):
            for t in vers.resample(trame):
                bloc = t.to_ndarray()
                a = max(premier - lus, 0)
                b = bloc.shape[1] if dernier is None else min(dernier - lus, bloc.shape[1])
                lus += bloc.shape[1]
                if a < b:
                    yield bloc[:, a:b]
            if dernier is not None and lus >= dernier:
                return


def reunir(extraits, sortie):
    """Réencode : d'une vidéo à l'autre, la fréquence change. Rend la durée de chaque extrait, en secondes."""
    import av
    import numpy as np

    partiel, durees, total = sortie.with_name(f"partiel-{sortie.name}"), [], 0
    with av.open(str(partiel), "w") as s:
        # « fast » : près de quatre fois plus rapide que le réglage d'origine, au même débit.
        piste = s.add_stream("aac", rate=HZ, layout="stereo", options={"aac_coder": "fast"})
        piste.bit_rate = DEBIT
        for fichier, debut, fin in extraits:
            avant = total
            for bloc in trames(fichier, debut, fin):
                trame = av.AudioFrame.from_ndarray(np.ascontiguousarray(bloc), format="fltp", layout="stereo")
                trame.sample_rate, trame.pts = HZ, total
                total += bloc.shape[1]
                s.mux(piste.encode(trame))
            durees.append((total - avant) / HZ)
        s.mux(piste.encode(None))
    partiel.replace(sortie)
    return durees
