"""Le mot de passe du PDF : le demander, chiffrer."""


def demander_mot_de_passe():
    """Tapé deux fois dans une fenêtre ; None si la personne annule."""
    import tkinter
    from tkinter import messagebox, simpledialog

    racine = tkinter.Tk()
    racine.withdraw()
    racine.attributes("-topmost", True)
    try:
        while True:
            mdp = simpledialog.askstring("PDF protégé", "Mot de passe du PDF :", show="•", parent=racine)
            if not mdp:
                return None
            if mdp == simpledialog.askstring("PDF protégé", "Encore une fois :", show="•", parent=racine):
                return mdp
            messagebox.showerror("PDF protégé", "Les deux mots de passe sont différents.", parent=racine)
    finally:
        racine.destroy()


def chiffrer(source, sortie, mot_de_passe):
    from pypdf import PdfReader, PdfWriter

    pdf = PdfWriter(clone_from=PdfReader(str(source)))
    pdf.encrypt(mot_de_passe, algorithm="AES-256")
    provisoire = sortie.with_name(sortie.name + ".tmp")
    pdf.write(str(provisoire))
    provisoire.replace(sortie)
