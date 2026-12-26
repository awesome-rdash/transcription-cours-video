"""La fiche technique : d'où vient le texte, comment il a été fait, à quelles conditions il se partage."""

from datetime import datetime

from mise_en_forme.mention_relecture_humaine import etendue
from mise_en_forme.origines_des_extraits import origines
from mise_en_forme.parties_manquantes import manques
from mise_en_forme.personnes_du_cours import auteurs_support, etiquette, intervenants, noms
from phase3.pdf.bilans_de_la_fiche import bilan_diapos, bilan_doutes
from phase3.pdf.briques_html import lien, reunir, texte
from phase3.pdf.intitules_du_cours import periode, seance, unite
from phase3.pdf.titre_dans_une_source import decouper
from socle.horodatages_affiches import date_fr

# Un texte que personne n'a relu.
ALERTE = """<div class="alerte">Texte produit par une IA à partir de l'enregistrement, non relu par l'intervenant.
<b>Pas de relecture humaine.</b> Corrections, doutes et écarts : voir la fin du document.</div>"""


def fiche(infos, pivot, credits):
    """D'où vient le texte, comment il a été fait, à quelles conditions il se partage."""
    etat, verification = pivot["etat"], pivot["verification"]
    en_tete = bandeau_provisoire(etat["raisons"]) + ("" if infos.get("relecture_humaine") else ALERTE)
    transcrire = definitions(transcription(pivot["transcription"]), "Transcription audio")
    rediger = definitions(redaction(infos, verification, etat["points_ouverts"]), "Rédaction, résumé et relecture")
    return f"""<section class="fiche"><h2 class="section">Fiche technique</h2>
{en_tete}
<div class="blocs">{bloc("Source", "".join(map(definitions, source(infos, pivot["diapos"]))))}
{bloc("Outil", definitions(outil(credits)) + transcrire + rediger)}
{bloc("Sources externes", sources(verification, etat.get("niveau")))}</div>
<p class="avertissement">{texte(credits["avertissement"])}</p></section>"""


def bandeau_provisoire(raisons):
    if not raisons:
        return ""
    return f'<div class="provisoire"><b>Version provisoire</b> : {texte(" ; ".join(raisons))}.</div>'


def source(infos, diapos):
    """Ordre de préséance choisi par la personne, un groupe par ligne."""

    def info(cle):
        return texte(infos.get(cle))

    orateurs, auteurs = intervenants(infos), auteurs_support(infos)
    annee_etude = f"({info('annee_etude')})" if infos.get("annee_etude") else ""
    videos = "<br>".join(f"{lien(url, titre)}, {minutes}" for titre, url, minutes in origines(infos))
    return [
        {"Cours": reunir(" · ", texte(seance(infos)) if infos.get("numero") else "", info("titre"))},
        {"Unité d'enseignement": texte(unite(infos)), "Période": texte(periode(infos))},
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
        {"Fichier d'origine": info("fichier")},
        {"Vidéos d'origine": videos},
        {"Diapos": bilan_diapos(diapos)},
        {"Licence d'utilisation": info("partage") or "usage personnel, ne pas diffuser"},
        {"Notes": texte(manques(infos))},
    ]


def outil(credits):
    return {
        "Nom": texte(credits["outil"]),
        "Conçu par": texte(credits["auteur"]),
        "Version": texte(credits["version"]),
        "Licence": texte(credits["licence"]) + " (l'outil, pas le cours)",
        "Code source": lien(credits["depot"]),
        "Ça vous aide ? Faites un don": lien(credits.get("don")),
    }


def transcription(releve):
    return {
        "Logiciel": texte(releve.get("logiciel")),
        "Modèle": texte(releve.get("modele")),
        "Langue": texte(releve.get("langue")),
        "Temps de calcul": f"{releve['calcul_s'] / 60:.0f} min" if releve.get("calcul_s") else "",
        "Volume": f"{releve['mots']} mots" if releve.get("mots") else "",
        "Faite le": texte(date_fr(releve.get("date"))),
        "Machine": texte(releve.get("materiel")),
    }


def redaction(infos, verification, ouverts):
    points, juge = verification["doutes"] + verification["ecarts"], texte(infos.get("realise_par"))
    return {
        "Modèle d'IA": texte(infos.get("redaction_modele")),
        "Niveau d'effort": texte(infos.get("redaction_effort")),
        "Relecture par l'IA": texte(infos.get("relecture_modele")),
        "Résumé écrit par": texte(infos.get("resume_modele")),
        "Corrections": str(verification["corrections"]),
        "Doutes et écarts": bilan_doutes(points, verification["doutes_maintenus"], ouverts, juge),
        "Relecture humaine": relecteur(infos.get("relecture_humaine")),
        "PDF créé le": texte(date_fr(datetime.now().date().isoformat())),
    }


def relecteur(relecture):
    """Qui, quand, et l'étendue si elle est partielle, chacun sur sa ligne."""
    if not relecture:
        return "aucune"
    partie = etendue(relecture)
    lignes = [relecture.get("par"), f"Le {date_fr(relecture['date'])}", f"Partielle : {partie}" if partie else ""]
    return "<br>".join(texte(ligne) for ligne in lignes if ligne)


def sources(verification, niveau):
    """Consultées et citées. Une liste jamais notée se dit, si le cours devait en avoir une."""
    citees = [reference(s["titre"], s.get("lien")) for s in verification["sources"]]
    consultees = verification.get("sources_consultees")
    if consultees is None and not citees and niveau != 3:
        return liste([])
    if consultees is None:
        ouvertes = "<p>non notées pour ce cours</p>"
    else:
        ouvertes = liste([reference(s["titre"]) + ("" if s["points_trouves"] else ", rien trouvé") for s in consultees])
    return f"<h4>Consultées</h4>{ouvertes}<h4>Citées</h4>{liste(citees)}"


def liste(lignes):
    return f"<ul>{''.join(f'<li>{x}</li>' for x in lignes)}</ul>" if lignes else "<p>aucune</p>"


def reference(titre, url=None):
    """Le nom du document en italique, comme dans une bibliographie."""
    avant, document, apres = map(texte, decouper(titre))
    return lien(url, titre).replace(texte(titre), f"{avant}<i>{document}</i>{apres}")


def bloc(titre, contenu):
    return f'<div class="bloc"><h3>{titre}</h3>{contenu}</div>'


def definitions(lignes, sous_titre=""):
    pleines = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in lignes.items() if v)
    return (f"<h4>{sous_titre}</h4>" if sous_titre else "") + f"<dl>{pleines}</dl>" if pleines else ""
