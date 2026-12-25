"""Lire le presse-papiers, puis l'effacer."""

from socle.console_du_script import erreur


def lire_presse_papiers(attendu):
    """Lit le presse-papiers et le vide, seulement si c'est bien le contenu attendu."""
    import tkinter

    racine = tkinter.Tk()
    racine.withdraw()
    try:
        contenu = racine.clipboard_get().strip()
        if not contenu.startswith(attendu):
            erreur("le presse-papiers ne contient pas ce qui était attendu : recliquer sur le bouton de la page.")
        racine.clipboard_clear()
        racine.clipboard_append(" ")
        racine.update()
        return contenu
    except tkinter.TclError:
        erreur("le presse-papiers est vide ou illisible.")
    finally:
        racine.destroy()
