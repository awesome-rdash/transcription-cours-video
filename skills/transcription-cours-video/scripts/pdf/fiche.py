"""La fiche technique : d'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

from pathlib import Path

from cours.corrections import maintenus, sources_citees
from mise_en_forme.markdown_en_html import icone
from mise_en_forme.mention_relecture_humaine import relecture_humaine
from mise_en_forme.origines_des_extraits import origines
from mise_en_forme.personnes_du_cours import auteurs_support, etiquette, intervenants, noms
from pdf.balises import enumerer, lien, texte
from socle.temps import date_fr


def fiche(infos, transcription, credits, corrections):
    """D'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

    def info(cle):
        return texte(infos.get(cle))

    def releve(cle):
        return texte(transcription.get(cle))

    orateurs, auteurs = intervenants(infos), auteurs_support(infos)
    est_relu, relue = bool(infos.get("relecture_humaine")), texte(relecture_humaine(infos))
    source = lien(infos.get("lien")) or texte(infos.get("fichier") and Path(infos["fichier"]).name)
    videos = "<br>".join(f"{lien(url, titre)}, {minutes}" for titre, url, minutes in origines(infos))
    calcul = f"{transcription['calcul_s'] / 60:.0f} min" if transcription.get("calcul_s") else ""
    volume = f"{transcription['mots']} mots" if transcription.get("mots") else ""
    blocs = {
        "Source": {
            "Vidéo récupérée depuis": source,
            "Vidéos d'origine": videos,
            "Par": info("realise_par"),
            "Accès le": texte(date_fr(infos.get("date_acces"))),
            "Ressource associée": info("ressource"),
            "Parties manquantes": enumerer(infos.get("manques"), " ; "),
        },
        "Droits": {
            etiquette("Intervenant", "Intervenants", orateurs): texte(noms(orateurs)),
            etiquette("Auteur du support", "Auteurs du support", auteurs): texte(noms(auteurs)),
            "Organisme": info("organisme"),
            "Partage": info("partage") or "usage personnel, ne pas diffuser",
        },
        "Transcription audio": {
            "Logiciel": releve("logiciel"),
            "Modèle": releve("modele"),
            "Langue": releve("langue"),
            "Machine": releve("materiel"),
            "Temps de calcul": calcul,
            "Faite le": texte(date_fr(transcription.get("date"))),
            "Volume": volume,
        },
        "Rédaction, résumé et relecture": {
            "Modèle d'IA": info("redaction_modele"),
            "Niveau d'effort": info("redaction_effort"),
            "Relecture par l'IA": info("relecture_modele"),
            "Résumé écrit par": info("resume_modele"),
            "Relecture humaine": relue.removeprefix("Relecture humaine ") if est_relu else "aucune",
        },
        "Vérification des doutes": {"Sources consultées": sources(corrections) or "aucune"},
        "Outil": {
            "Nom": texte(credits["outil"]),
            "Conçu par": texte(credits["auteur"]),
            "Version": texte(credits["version"]),
            "Licence": texte(credits["licence"]) + " (outil seulement, pas le contenu du cours)",
            "Code source": lien(credits["depot"]),
            "Ça vous aide ? Faites un don": lien(credits.get("don")),
        },
    }
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
{"" if est_relu else alerte(infos, corrections)}
<div class="blocs">{"".join(definitions(titre, lignes) for titre, lignes in blocs.items())}</div>
<p class="avertissement">{texte(credits["avertissement"])}</p></section>"""


def alerte(infos, corrections):
    """Le bandeau rouge d'un texte que personne n'a relu."""
    types = [c.get("type") for c in corrections]
    corrigees = types.count("correction")
    tranchees = types.count("doute") + types.count("ecart")
    juge = texte(infos.get("realise_par")) or "la personne qui a réalisé ce document"
    restants = len(maintenus(corrections))
    issue = f"tous tranchés par {juge}"
    if restants:
        issue = f"tranchés par {juge}, sauf {restants} doute(s) maintenu(s) et signalé(s) par {icone('doute')}"
    return f"""<div class="alerte">Texte produit par une IA à partir de l'enregistrement, non relu par l'intervenant.
<b>{texte(relecture_humaine(infos))}.</b>
{corrigees} correction(s) de la transcription.
{tranchees} incertitude(s) ou écart(s), {issue} : voir la fin du document.</div>"""


def sources(corrections):
    return "<br>".join(lien(url, titre) for titre, url in sources_citees(corrections).items())


def definitions(titre, lignes):
    pleines = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in lignes.items() if v)
    return f'<div class="bloc"><h3>{titre}</h3><dl>{pleines}</dl></div>' if pleines else ""
