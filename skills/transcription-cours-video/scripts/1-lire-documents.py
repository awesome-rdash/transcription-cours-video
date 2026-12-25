"""Texte des ressources associées (PDF, PPTX, texte), page par page, dans sources/ressource.md. Les garde à côté.

1-lire-documents.py <cours> <fichier> [<fichier> ...]
"""

import sys

from phase1.recuperation.extraire_texte_documents import lire_documents
from socle.console_du_script import erreur


def main():
    if len(sys.argv) < 3:
        erreur(__doc__)
    lire_documents(sys.argv[1], sys.argv[2:])


if __name__ == "__main__":
    main()
