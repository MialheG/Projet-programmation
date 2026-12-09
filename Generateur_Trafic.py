"""Générateur automatique de trafic aérien.

Produit un fichier texte décrivant des avions qui vont entrer dans le secteur.
Une ligne = un avion, champs séparés par des points-virgules :

    indicatif;balise_entree;balise_sortie;t_entree;niveau_vol;vitesse_kt;taux_montee_ft_min;taux_descente_ft_min;taux_virage_deg_min

Exemple (AF1234 entre par BAL2 au pas de temps 412, au FL350, et doit
sortir par BAL4 ; virage standard à 180°/min) :

    AF1234;BAL2;BAL4;412;350;450;2500;1250;180

Les vols sont triés par heure d'entrée croissante.

Utilisation en ligne de commande :

    python Generateur_Trafic.py 20 -o trafic.txt --graine 42
    python Generateur_Trafic.py 20 --duree 7200
    python Generateur_Trafic.py 20 --balises ALPHA BRAVO CHARLIE

Utilisation depuis un autre module :

    from Generateur_Trafic import generer_trafic, ecrire_trafic, lire_trafic
    vols = generer_trafic(20, graine=42)
    ecrire_trafic(vols, "trafic.txt")
    vols = lire_trafic("trafic.txt")
"""

import argparse
import random
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Paramètres fixes pour l'instant (on les fera varier plus tard)
# ---------------------------------------------------------------------------

VITESSE_KT = 450               # vitesse (kt) : valeur provisoire, à ajuster
TAUX_MONTEE_FT_MIN = 2500      # taux de montée (ft/min)
TAUX_DESCENTE_FT_MIN = 1250    # taux de descente (ft/min)
TAUX_VIRAGE_DEG_MIN = 180      # taux de virage standard ("rate one") : 3°/s = 180°/min

# Niveaux de vol possibles à l'entrée (en centaines de pieds : 350 = FL350),
# tirés de 10 en 10 entre le minimum et le maximum (inclus).
NIVEAU_MIN = 290
NIVEAU_MAX = 410
PAS_NIVEAU = 10

# Les heures d'entrée sont tirées entre 0 et cette durée (en pas de temps).
DUREE_DEFAUT = 3600

# Balises d'entrée/sortie du secteur : noms provisoires, à remplacer par les
# vraies balises dès que le secteur sera défini.
BALISES = ["BAL1", "BAL2", "BAL3", "BAL4"]

# Codes IATA de compagnies (2 caractères) utilisés pour fabriquer les indicatifs.
COMPAGNIES_IATA = [
    "AF", "KL", "LH", "BA", "IB", "LX", "SN", "TP",
    "AZ", "U2", "FR", "VY", "TO", "EW",
]

ENTETE = ("# indicatif;balise_entree;balise_sortie;t_entree;niveau_vol;"
          "vitesse_kt;taux_montee_ft_min;taux_descente_ft_min;"
          "taux_virage_deg_min")

NB_CHAMPS = 9


@dataclass
class Vol:
    """Un avion généré.

    - indicatif : code IATA de la compagnie + numéro de vol (ex. "AF1234")
    - balise_entree : nom de la balise par laquelle l'avion entre dans le secteur
    - balise_sortie : nom de la balise par laquelle l'avion doit sortir du secteur
    - t_entree : heure d'entrée dans le secteur (en pas de temps de la simulation)
    - niveau_vol : niveau de vol à l'entrée (ex. 350 pour FL350)
    - vitesse : vitesse en nœuds
    - taux_montee : taux de montée en ft/min
    - taux_descente : taux de descente en ft/min
    - taux_virage : taux de virage en degrés/min (standard : 180°/min = 3°/s)
    """
    indicatif: str
    balise_entree: str
    balise_sortie: str
    t_entree: int
    niveau_vol: int
    vitesse: int = VITESSE_KT
    taux_montee: int = TAUX_MONTEE_FT_MIN
    taux_descente: int = TAUX_DESCENTE_FT_MIN
    taux_virage: int = TAUX_VIRAGE_DEG_MIN

    def en_ligne(self):
        """Ligne de texte correspondant au vol (sans retour à la ligne)."""
        return (f"{self.indicatif};{self.balise_entree};{self.balise_sortie};"
                f"{self.t_entree};{self.niveau_vol};{self.vitesse};"
                f"{self.taux_montee};{self.taux_descente};{self.taux_virage}")

    @classmethod
    def depuis_ligne(cls, ligne):
        """Relit un vol à partir d'une ligne produite par `en_ligne`."""
        champs = ligne.strip().split(";")
        if len(champs) != NB_CHAMPS:
            raise ValueError(
                f"Ligne invalide ({NB_CHAMPS} champs attendus) : {ligne!r}")
        (indicatif, balise_entree, balise_sortie, t_entree, niveau, vitesse,
         montee, descente, virage) = champs
        return cls(indicatif, balise_entree, balise_sortie, int(t_entree),
                   int(niveau), int(vitesse), int(montee), int(descente),
                   int(virage))


def generer_trafic(nb_vols, balises=None, graine=None, duree=DUREE_DEFAUT):
    """Génère `nb_vols` avions aléatoires.

    Args:
        nb_vols: (int) nombre d'avions à créer.
        balises: (list[str]) balises d'entrée/sortie possibles (`BALISES` par
            défaut). Il en faut au moins deux : la balise de sortie d'un vol
            est toujours différente de sa balise d'entrée.
        graine: (int) graine du générateur aléatoire, pour obtenir
            le même trafic à chaque lancement (None = trafic différent à
            chaque fois).
        duree: (int) les heures d'entrée sont tirées entre 0 et `duree`
            (en pas de temps).

    Returns:
        Une liste de `Vol` triée par heure d'entrée croissante, avec des
        indicatifs tous différents.
    """
    if balises is None:
        balises = BALISES
    if len(balises) < 2:
        raise ValueError("Il faut au moins deux balises (entrée et sortie).")
    if nb_vols > len(COMPAGNIES_IATA) * 9999:
        raise ValueError("Trop de vols demandés pour avoir des indicatifs uniques.")

    if duree < 0:
        raise ValueError("La durée doit être positive.")

    alea = random.Random(graine)
    niveaux = range(NIVEAU_MIN, NIVEAU_MAX + 1, PAS_NIVEAU)
    indicatifs_utilises = set()
    vols = []
    while len(vols) < nb_vols:
        indicatif = f"{alea.choice(COMPAGNIES_IATA)}{alea.randint(1, 9999)}"
        if indicatif in indicatifs_utilises:
            continue
        indicatifs_utilises.add(indicatif)
        balise_entree = alea.choice(balises)
        balise_sortie = alea.choice([b for b in balises if b != balise_entree])
        vols.append(Vol(
            indicatif=indicatif,
            balise_entree=balise_entree,
            balise_sortie=balise_sortie,
            t_entree=alea.randint(0, duree),
            niveau_vol=alea.choice(niveaux),
        ))
    vols.sort(key=lambda vol: vol.t_entree)
    return vols


def ecrire_trafic(vols, chemin):
    """Écrit la liste de vols dans un fichier texte (une ligne par vol)."""
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(ENTETE + "\n")
        for vol in vols:
            f.write(vol.en_ligne() + "\n")


def lire_trafic(chemin):
    """Lit un fichier produit par `ecrire_trafic` et renvoie la liste de `Vol`.

    Les lignes vides et les lignes commençant par '#' sont ignorées.
    """
    vols = []
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            if ligne.strip() and not ligne.startswith("#"):
                vols.append(Vol.depuis_ligne(ligne))
    return vols


def main():
    parseur = argparse.ArgumentParser(
        description="Génère un fichier texte de trafic aérien.")
    parseur.add_argument("nb_vols", type=int, help="nombre d'avions à générer")
    parseur.add_argument("-o", "--sortie", default="trafic.txt",
                         help="fichier de sortie (défaut : trafic.txt)")
    parseur.add_argument("--graine", type=int, default=None,
                         help="graine aléatoire (trafic reproductible)")
    parseur.add_argument("--duree", type=int, default=DUREE_DEFAUT,
                         help="les heures d'entrée sont tirées entre 0 et cette "
                              "durée, en pas de temps (défaut : %d)" % DUREE_DEFAUT)
    parseur.add_argument("--balises", nargs="+", default=None,
                         help="noms des balises d'entrée/sortie, au moins deux "
                              "(défaut : %s)" % " ".join(BALISES))
    args = parseur.parse_args()

    vols = generer_trafic(args.nb_vols, args.balises, args.graine, args.duree)
    ecrire_trafic(vols, args.sortie)
    print(f"{len(vols)} vols écrits dans {args.sortie}")


if __name__ == "__main__":
    main()
