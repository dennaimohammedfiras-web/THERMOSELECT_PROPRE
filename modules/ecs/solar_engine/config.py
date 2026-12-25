"""
Configuration centralisée.

* ParametresInternes : valeurs de référence du cahier des charges (immuables).
* EntreesUtilisateur : données saisies par l'utilisateur.
* CHAMPS : métadonnées d'affichage (libellés, unités, pas) pour l'interface.

Les dataclasses sont « frozen » : la configuration de référence ne peut pas être
écrasée par erreur. Le mode ingénieur crée de NOUVEAUX objets (dataclasses.replace).
"""
from __future__ import annotations

from dataclasses import dataclass, fields


@dataclass(frozen=True)
class EntreesUtilisateur:
    """Données de base du mode Utilisateur Standard."""
    N: int = 5            # nombre d'occupants
    Vp: float = 100.0     # L/personne/jour
    Tec: float = 50.0     # °C, eau chaude requise
    Tf: float = 18.0      # °C, eau froide
    Tb: float = 60.0      # °C, consigne du ballon
    ts: float = 6.0       # h/jour, ensoleillement équivalent
    # GT = irradiance GLOBALE dans le plan du capteur (W/m²). Le DNI n'intervient pas
    # dans le modèle du capteur plan : le rayonnement diffus est capté par le plan.
    GT: float = 650.0     # W/m²


@dataclass(frozen=True)
class ParametresInternes:
    """Valeurs de référence du cahier des charges (non modifiables en mode standard)."""
    tau: float = 0.88              # transmittance du vitrage
    alpha: float = 0.95            # absorptivité de l'absorbeur
    FR: float = 0.80               # facteur d'évacuation de chaleur
    UL: float = 5.5                # W/m².K
    Ta: float = 25.0               # °C
    Cp: float = 4.186              # kJ/kg.K
    rho: float = 1000.0            # kg/m³
    mdot: float = 0.066            # kg/s
    A_unit: float = 2.0            # m² par capteur
    fs_target: float = 0.70        # couverture solaire visée (fraction)
    marge_capteurs: float = 0.15   # fraction
    marge_ballon: float = 0.20     # fraction
    Tm: float = 45.0               # °C, température moyenne du fluide (standard)

    @property
    def tau_alpha(self) -> float:
        """Produit optique τα = τ × α, TOUJOURS recalculé (0,88 × 0,95 = 0,836)."""
        return self.tau * self.alpha


REFERENCE_INTERNES = ParametresInternes()

# Cas de référence : valeurs d'entrée DÉDUITES des résultats attendus (Qj ≈ 18,60 kWh/j,
# η ≈ 53,34 %, Ac ≈ 6,26 m², 4 capteurs, ballon ≈ 457 L). Seuls les produits
# Vj×(Tec−Tf) ≈ 16 000 L·K, Tb−Tf = 42 K, GT = 650 W/m² et ts = 6 h sont contraints :
# la répartition (N, Vp) et (Tec, Tf) est un choix plausible, pas une donnée du document.
ENTREES_EXEMPLE = EntreesUtilisateur()
ENTREES_REFERENCE = ENTREES_EXEMPLE


@dataclass(frozen=True)
class RecommandationsTechniques:
    """Informations techniques de référence (non utilisées dans les équations,
    sauf pour émettre des avertissements). Immuables."""
    irradiation_annuelle_moy_kwh_m2_j: float = 6.5   # kWh/m²/jour
    inclinaison_deg: float = 30.0                    # degrés
    orientation: str = "Sud"
    T_ballon_max_c: float = 60.0                     # °C
    fluide: str = "Eau traitée ou mélange eau-glycol"
    debit_circulateur_m3_h: float = 0.30             # m³/h
    regulation: str = "Sonde capteur et sonde ballon"
    appoint: str = "Électrique, gaz ou chaudière"


RECOMMANDATIONS = RecommandationsTechniques()


# ----------------------------------------------------------------------------------
# Métadonnées d'affichage
# ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class ChampMeta:
    nom: str
    symbole: str
    libelle: str
    unite: str          # unité telle qu'affichée dans l'interface
    groupe: str
    pas: float
    fmt: str
    facteur_ui: float = 1.0   # valeur_ui = valeur_interne * facteur_ui (ex. fraction -> %)
    aide: str = ""
    derive: bool = False      # valeur calculée automatiquement (lecture seule)


CHAMPS: tuple[ChampMeta, ...] = (
    # --- Besoins en eau chaude
    ChampMeta("N", "N", "Nombre d'occupants", "personnes", "Besoins en eau chaude", 1, "%d"),
    ChampMeta("Vp", "Vp", "Consommation par personne", "L/pers/jour", "Besoins en eau chaude", 5.0, "%.1f"),
    ChampMeta("Tec", "Tec", "Température d'eau chaude requise", "°C", "Besoins en eau chaude", 1.0, "%.1f"),
    ChampMeta("Tf", "Tf", "Température d'eau froide", "°C", "Besoins en eau chaude", 1.0, "%.1f"),
    ChampMeta("Tb", "Tb", "Température de consigne du ballon", "°C", "Besoins en eau chaude", 1.0, "%.1f"),
    # --- Conditions solaires
    ChampMeta("ts", "ts", "Ensoleillement équivalent journalier", "h/jour", "Conditions solaires", 0.5, "%.2f"),
    ChampMeta("GT", "GT", "Irradiance globale (plan du capteur)", "W/m²", "Conditions solaires", 10.0, "%.1f"),
    ChampMeta("Ta", "Ta", "Température ambiante", "°C", "Conditions solaires", 1.0, "%.1f"),
    # --- Capteur
    ChampMeta("tau", "τ", "Transmittance du vitrage", "-", "Capteur plan", 0.01, "%.3f"),
    ChampMeta("alpha", "α", "Absorptivité de l'absorbeur", "-", "Capteur plan", 0.01, "%.3f"),
    ChampMeta("tau_alpha", "τα", "Produit optique", "-", "Capteur plan", 0.001, "%.4f",
              aide="Calculé automatiquement : τα = τ × α.", derive=True),
    ChampMeta("FR", "FR", "Facteur d'évacuation de chaleur", "-", "Capteur plan", 0.01, "%.3f"),
    ChampMeta("UL", "UL", "Coefficient de pertes thermiques", "W/m².K", "Capteur plan", 0.1, "%.2f"),
    ChampMeta("Tm", "Tm", "Température moyenne du fluide", "°C", "Capteur plan", 1.0, "%.1f",
              aide="Référence : 45 °C (non recalculée automatiquement)."),
    # --- Fluide
    ChampMeta("Cp", "Cp", "Chaleur massique de l'eau", "kJ/kg.K", "Fluide", 0.001, "%.3f"),
    ChampMeta("rho", "ρ", "Masse volumique de l'eau", "kg/m³", "Fluide", 1.0, "%.1f"),
    ChampMeta("mdot", "ṁ", "Débit massique", "kg/s", "Fluide", 0.001, "%.3f"),
    # --- Dimensionnement
    ChampMeta("A_unit", "A_unit", "Surface d'un capteur", "m²", "Dimensionnement", 0.1, "%.2f"),
    ChampMeta("fs_target", "fs cible", "Taux de couverture solaire visé", "%", "Dimensionnement", 1.0, "%.1f", 100.0),
    ChampMeta("marge_capteurs", "marge capt.", "Marge de sécurité sur la surface", "%", "Dimensionnement", 1.0, "%.1f", 100.0),
    ChampMeta("marge_ballon", "marge ballon", "Marge de sécurité sur le ballon", "%", "Dimensionnement", 1.0, "%.1f", 100.0),
)

NOMS_ENTREES = tuple(f.name for f in fields(EntreesUtilisateur))
NOMS_INTERNES = tuple(f.name for f in fields(ParametresInternes))
META = {c.nom: c for c in CHAMPS}
GROUPES = tuple(dict.fromkeys(c.groupe for c in CHAMPS))


def vers_valeurs_ui(entrees: EntreesUtilisateur, internes: ParametresInternes) -> dict:
    """Convertit la configuration en valeurs affichables (fractions -> %)."""
    vals = {}
    for nom in NOMS_ENTREES:
        vals[nom] = getattr(entrees, nom)
    for nom in NOMS_INTERNES:
        vals[nom] = getattr(internes, nom) * META[nom].facteur_ui
    vals["tau_alpha"] = internes.tau_alpha       # grandeur dérivée, affichage seulement
    vals["N"] = int(vals["N"])
    for nom in vals:
        if nom != "N":
            vals[nom] = float(vals[nom])
    return vals


def depuis_valeurs_ui(vals: dict) -> tuple[EntreesUtilisateur, ParametresInternes]:
    """Inverse de vers_valeurs_ui : construit de NOUVEAUX objets de configuration."""
    n = vals["N"]
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    e = EntreesUtilisateur(**{**{k: vals[k] for k in NOMS_ENTREES}, "N": n})
    p = ParametresInternes(**{k: vals[k] / META[k].facteur_ui for k in NOMS_INTERNES})
    return e, p
