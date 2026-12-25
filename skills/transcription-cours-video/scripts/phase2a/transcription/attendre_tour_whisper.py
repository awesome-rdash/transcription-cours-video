"""Un seul Whisper à la fois sur cette machine : une carte de 2 Go n'en contient pas deux."""

import os
import time
from contextlib import contextmanager

from socle.chemins_du_skill import MAISON

SONDAGE = 2  # secondes entre deux essais


def prendre(f):
    """Verrou du système : il se libère tout seul si le script est tué."""
    if os.name == "nt":
        import msvcrt

        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextmanager
def tour():
    """Attend que l'autre transcription ait fini, quel que soit le cours."""
    MAISON.mkdir(parents=True, exist_ok=True)
    # Fermer le fichier rend le tour.
    with open(MAISON / "whisper.lock", "a+b") as f:
        prevenu = False
        while True:
            try:
                prendre(f)
                break
            except OSError:
                if not prevenu:
                    print("Une autre transcription est en cours : celle-ci attend son tour.", flush=True)
                    prevenu = True
                time.sleep(SONDAGE)
        yield
