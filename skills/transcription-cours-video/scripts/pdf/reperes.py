"""Les signes et les encadrés du document, leur sens, et ce que la notice rappelle."""

from pdf.sections import SECTIONS

# Icône de assets/icones/ ou signe, sens.
REPERES = [
    ("attention", "<b>Attention</b> : mise en garde."),
    ("important", "<b>Important</b> : point qui compte, choisi à la rédaction."),
    ("savoir", "<b>À savoir</b> : l'intervenant l'a demandé lui-même."),
    ("pas-savoir", "<b>Pas à savoir</b> : l'intervenant l'a dit lui-même."),
    ("doute", "<b>Doute</b> : à vérifier avant de s'en servir."),
    ("ecart", "<b>Écart</b> : différence possible entre le cours et une source fiable."),
    ("question", "<b>Question</b> d'un participant et réponse."),
    ("<b>G</b>", "Gras : mise en valeur faite à la rédaction."),
]


REPERE_ORAL = ("🗣", "Dit à l'oral seulement. Sans ce signe : aussi sur la diapo.")


A_SAVOIR = [
    "L'audio et la vidéo ne sont pas envoyés à l'IA. Le texte et les images des diapos sont lus par Claude, "
    "donc envoyés à Anthropic.",
    "Une erreur peut rester. En cas de doute, l'enregistrement et la diapo font foi, pas ce texte.",
    "L'intervenant n'a pas relu ce document. Chaque correction est listée, avec sa minute, dans "
    f"« {SECTIONS['corrections']} ».",
]


# Mot en gras qui ouvre un paragraphe, classe CSS et nom de l'icône.
ENCADRES = {
    "Attention": "attention",
    "Important": "important",
    "À savoir": "savoir",
    "À retenir": "savoir",  # cours rédigés avant « À savoir »
    "Pas à savoir": "pas-savoir",
    "Doute": "doute",
    "Écart": "ecart",
    "Question": "question",
}
