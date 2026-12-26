"""La fiche technique : d'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

from pathlib import Path

from cours.corrections import maintenus, sources_citees
from cours.extraits import origines
from cours.intitules import periode, seance, unite
from cours.manques import manques
from cours.personnes import auteurs_support, etiquette, intervenants, noms
from cours.reference import decouper
from cours.relecture import etendue, relecture_humaine
from pdf.balises import lien, reunir, texte
from pdf.contenu import icone
from socle.temps import date_fr


def fiche(infos, transcription, credits, corrections):
    """D'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

    def info(cle):
        return texte(infos.get(cle))

    def releve(cle):
        return texte(transcription.get(cle))

    orateurs, auteurs = intervenants(infos), auteurs_support(infos)
    videos = "<br>".join(f"{lien(url, titre)}, {minutes}" for titre, url, minutes in origines(infos))
    calcul = f"{transcription['calcul_s'] / 60:.0f} min" if transcription.get("calcul_s") else ""
    volume = f"{transcription['mots']} mots" if transcription.get("mots") else ""
    annee_etude = f"({info('annee_etude')})" if infos.get("annee_etude") else ""
    fichier = Path(infos["fichier"]).name if infos.get("fichier") else ""
    # Ordre de préséance choisi par la personne, un groupe par ligne.
    source = [
        {"Cours": reunir(" · ", texte(seance(infos)) if infos.get("numero") else "", info("titre"))},
        {
            "Unité d'enseignement": texte(unite(infos)),
            "Période": texte(periode(infos)),
        },
        {"Diplôme": reunir(" ", info("diplome"), annee_etude)},
        {
            "Structure": info("organisme"),
            etiquette("Intervenant", "Intervenants", orateurs): texte(noms(orateurs)),
        },
        {etiquette("Auteur du support", "Auteurs du support", auteurs): texte(noms(auteurs))},
        {
            "Mise en ligne": texte(date_fr(infos.get("date_video"))),
            "Accès": texte(date_fr(infos.get("date_acces"))),
        },
        {"Lien d'origine": lien(infos.get("lien"))},
        {"Fichier d'origine": texte(fichier)},
        {"Vidéos d'origine": videos},
        {"Licence d'utilisation": info("partage") or "usage personnel, ne pas diffuser"},
        {"Notes": texte(manques(infos))},
    ]
    transcrire = {
        "Logiciel": releve("logiciel"),
        "Modèle": releve("modele"),
        "Langue": releve("langue"),
        "Temps de calcul": calcul,
        "Volume": volume,
        "Faite le": texte(date_fr(transcription.get("date"))),
        "Machine": releve("materiel"),
    }
    rediger = {
        "Modèle d'IA": info("redaction_modele"),
        "Niveau d'effort": info("redaction_effort"),
        "Relecture par l'IA": info("relecture_modele"),
        "Résumé écrit par": info("resume_modele"),
        "Relecture humaine": relecteur(infos.get("relecture_humaine")),
    }
    outil = {
        "Nom": texte(credits["outil"]),
        "Conçu par": texte(credits["auteur"]),
        "Version": texte(credits["version"]),
        "Licence": texte(credits["licence"]) + " (l'outil, pas le cours)",
        "Code source": lien(credits["depot"]),
        "Ça vous aide ? Faites un don": lien(credits.get("don")),
    }
    details = definitions(transcrire, "Transcription audio") + definitions(rediger, "Rédaction, résumé et relecture")
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
{"" if infos.get("relecture_humaine") else alerte(infos, corrections)}
<div class="blocs">{bloc("Source", "".join(map(definitions, source)))}
{bloc("Outil", definitions(outil) + details)}
{bloc("Sources externes", sources(corrections))}</div>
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
    citees = "".join(f"<li>{reference(titre, url)}</li>" for titre, url in sources_citees(corrections).items())
    return f"<ul>{citees}</ul>" if citees else "<p>aucune</p>"


def reference(titre, url):
    """Le nom du document en italique, comme dans une bibliographie."""
    avant, document, apres = map(texte, decouper(titre))
    return lien(url, titre).replace(texte(titre), f"{avant}<i>{document}</i>{apres}")


def relecteur(relecture):
    """Qui, quand, et l'étendue si elle est partielle, chacun sur sa ligne."""
    if not relecture:
        return "aucune"
    partie = etendue(relecture)
    lignes = [relecture.get("par"), f"Le {date_fr(relecture['date'])}", f"Partielle : {partie}" if partie else ""]
    return "<br>".join(texte(ligne) for ligne in lignes if ligne)


def bloc(titre, contenu):
    return f'<div class="bloc"><h3>{titre}</h3>{contenu}</div>'


def definitions(lignes, sous_titre=""):
    pleines = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in lignes.items() if v)
    return (f"<h4>{sous_titre}</h4>" if sous_titre else "") + f"<dl>{pleines}</dl>" if pleines else ""
