"""La fiche technique : d'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

from mise_en_forme.markdown_en_html import icone
from mise_en_forme.mention_relecture_humaine import relecture_humaine
from mise_en_forme.origines_des_extraits import origines
from mise_en_forme.personnes_du_cours import auteurs_support, etiquette, intervenants, noms
from phase3.pdf.briques_html import enumerer, lien, texte
from socle.horodatages_affiches import date_fr


def fiche(infos, pivot, credits):
    """D'où vient le texte, comment il a été fait, à quelles conditions il se partage."""
    transcription, verification = pivot["transcription"], pivot["verification"]

    def info(cle):
        return texte(infos.get(cle))

    def releve(cle):
        return texte(transcription.get(cle))

    orateurs, auteurs = intervenants(infos), auteurs_support(infos)
    est_relu, relue = bool(infos.get("relecture_humaine")), texte(relecture_humaine(infos))
    source = lien(infos.get("lien")) or texte(infos.get("fichier"))
    videos = "<br>".join(f"{lien(url, titre)}, {minutes}" for titre, url, minutes in origines(infos))
    supports = sorted({d["support"]["fichier"] for d in pivot["diapos"] if d["support"]})
    calcul = f"{transcription['calcul_s'] / 60:.0f} min" if transcription.get("calcul_s") else ""
    volume = f"{transcription['mots']} mots" if transcription.get("mots") else ""
    blocs = {
        "Source": {
            "Vidéo récupérée depuis": source,
            "Vidéos d'origine": videos,
            "Par": info("realise_par"),
            "Accès le": texte(date_fr(infos.get("date_acces"))),
            "Ressource associée": info("ressource"),
            "Support du cours": enumerer(supports, " ; "),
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
        "Vérification des doutes": sources(verification, pivot["etat"].get("niveau")),
        "Outil": {
            "Nom": texte(credits["outil"]),
            "Conçu par": texte(credits["auteur"]),
            "Version": texte(credits["version"]),
            "Licence": texte(credits["licence"]) + " (outil seulement, pas le contenu du cours)",
            "Code source": lien(credits["depot"]),
            "Ça vous aide ? Faites un don": lien(credits.get("don")),
        },
    }
    etat = pivot["etat"]
    rouge = "" if est_relu else alerte(infos, verification, etat["points_ouverts"])
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
{bandeau_provisoire(etat["raisons"])}{rouge}
<div class="blocs">{"".join(definitions(titre, lignes) for titre, lignes in blocs.items())}</div>
<p class="avertissement">{texte(credits["avertissement"])}</p></section>"""


def bandeau_provisoire(raisons):
    if not raisons:
        return ""
    return f'<div class="provisoire"><b>Version provisoire</b> : {texte(" ; ".join(raisons))}.</div>'


def alerte(infos, verification, ouverts):
    """Le bandeau rouge d'un texte que personne n'a relu."""
    points = verification["doutes"] + verification["ecarts"]
    juge = texte(infos.get("realise_par")) or "la personne qui a réalisé ce document"
    restants = verification["doutes_maintenus"]
    issue = f"tous tranchés par {juge}"
    if restants:
        issue = (
            f"tranchés par {juge}, sauf {restants} doute(s) maintenu(s) et signalé(s) par {icone('ecart')} dans le "
            f"texte, {icone('doute')} dans le résumé"
        )
    if ouverts:
        issue = f"dont {ouverts} que personne n'a encore tranché(s), signalé(s) par {icone('ecart')} dans le texte"
    return f"""<div class="alerte">Texte produit par une IA à partir de l'enregistrement, non relu par l'intervenant.
<b>{texte(relecture_humaine(infos))}.</b>
{verification["corrections"]} correction(s) de la transcription.
{points} incertitude(s) ou écart(s), {issue} : voir la fin du document.</div>"""


def sources(verification, niveau):
    """Consultées et citées. Une liste jamais notée se dit, si le cours devait en avoir une."""
    citees = "<br>".join(lien(s.get("lien"), s["titre"]) for s in verification["sources"])
    consultees = verification.get("sources_consultees")
    if consultees is not None:
        liste = "<br>".join(texte(s["titre"]) + ("" if s["points_trouves"] else ", rien trouvé") for s in consultees)
    elif citees or niveau == 3:
        liste = "non notées pour ce cours"
    else:
        return {}
    return {"Sources consultées": liste or "aucune", "Sources citées": citees or "aucune"}


def definitions(titre, lignes):
    pleines = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in lignes.items() if v)
    return f'<div class="bloc"><h3>{titre}</h3><dl>{pleines}</dl></div>' if pleines else ""
