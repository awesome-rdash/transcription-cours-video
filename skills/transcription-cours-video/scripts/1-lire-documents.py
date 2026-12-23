"""Texte d'une ressource associée (PDF, PPTX, texte), page par page, dans travail/ressource.md.

1-lire-documents.py <cours> <fichier> [<fichier> ...]
"""

import sys

from recuperation.documents import lire_documents
from socle.console import erreur


def main():
    if len(sys.argv) < 3:
        erreur(__doc__)
    lire_documents(sys.argv[1], sys.argv[2:])


if __name__ == "__main__":
    main()
