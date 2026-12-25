"""
Modèle physique : une fonction par étape du cahier des charges.

Conventions d'unités
--------------------
* Cp en kJ/kg.K, rho en kg/m³, volumes en m³ dans les formules (L/1000).
* Énergies : 1 kWh = 3600 kJ.
* GT en W/m² dans le rendement, converti en kW/m² pour l'énergie journalière.
* GT est l'irradiance GLOBALE dans le plan du capteur ; le DNI n'est pas utilisé.
* τα = τ × α est une propriété dérivée de ParametresInternes (jamais saisie).
Aucune de ces fonctions ne dépend de Streamlit.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import EntreesUtilisateur, ParametresInternes
from .validation import valider, ErreurValidation, ErreurPhysique

KJ_PAR_KWH = 3600.0
TOLERANCE_ARRONDI = 1e-9  # évite ceil(3.0000000000000004) = 4 (bruit flottant)


# ---------------------------------------------------------------- étapes 1 à 12
def volume_journalier_l(N: float, Vp: float) -> float:
    """Vj = N × Vp  [L/jour]."""
    return N * Vp


def energie_journaliere_kwh(rho: float, Vj_l: float, Cp: float, Tec: float, Tf: float) -> float:
    """Étape 1 : Qj = rho × Vj × Cp × (Tec − Tf). Vj en m³ -> kg -> kJ -> kWh/jour."""
    masse_kg = rho * (Vj_l / 1000.0)
    return masse_kg * Cp * (Tec - Tf) / KJ_PAR_KWH


def energie_solaire_utile_kwh(fs_target: float, Qj: float) -> float:
    """Étape 2 : Qu = fs_target × Qj  [kWh/jour]."""
    return fs_target * Qj


def rendement_capteur(FR: float, tau_alpha: float, UL: float, Tm: float, Ta: float, GT: float) -> float:
    """Étape 3 : eta_c = FR·τα − FR·UL·(Tm − Ta)/GT  (sans dimension)."""
    if GT <= 0:
        raise ErreurValidation(["L'irradiance globale (GT) doit être strictement positive."])
    return FR * tau_alpha - FR * UL * (Tm - Ta) / GT


def irradiance_minimale_w_m2(UL: float, Tm: float, Ta: float, tau_alpha: float) -> float:
    """GT pour laquelle eta_c = 0 : GT_min = UL·(Tm − Ta)/τα (dérivée de l'étape 3)."""
    return UL * (Tm - Ta) / tau_alpha


def energie_utile_par_m2_kwh(eta_c: float, GT: float, ts: float) -> float:
    """Étape 4 : qu = eta_c × GT[kW/m²] × ts[h]  [kWh/m²/jour]."""
    return eta_c * (GT / 1000.0) * ts


def surface_theorique_m2(Qu: float, qu: float) -> float:
    """Étape 5 : Ac = Qu / qu  [m²]."""
    if qu <= 0:
        raise ErreurPhysique(["L'énergie utile par m² est nulle ou négative : surface non calculable."])
    return Qu / qu


def surface_reelle_m2(Ac: float, marge: float) -> float:
    """Étape 6 : Ac_real = (1 + marge) × Ac."""
    return (1.0 + marge) * Ac


def nombre_capteurs(Ac_real: float, A_unit: float) -> int:
    """Étape 7 : arrondi à l'entier SUPÉRIEUR."""
    return max(1, math.ceil(Ac_real / A_unit - TOLERANCE_ARRONDI))


def surface_installee_m2(n_capteurs: int, A_unit: float) -> float:
    """Étape 8 : A_installed = N_collectors × A_unit."""
    return n_capteurs * A_unit


def energie_utile_reelle_kwh(A_installee: float, qu: float) -> float:
    """Étape 9 : Qu_real = A_installed × qu  [kWh/jour]."""
    return A_installee * qu


def taux_couverture(Qu_real: float, Qj: float) -> float:
    """Étape 10 : fs = Qu_real / Qj (fraction)."""
    return Qu_real / Qj


def volume_ballon_theorique_l(Qj_kwh: float, rho: float, Cp: float, Tb: float, Tf: float) -> float:
    """Étape 11 : V = Qj×3600 / [rho·Cp·(Tb − Tf)]  (m³) -> litres."""
    return Qj_kwh * KJ_PAR_KWH / (rho * Cp * (Tb - Tf)) * 1000.0


def volume_ballon_recommande_l(V_tank: float, marge: float) -> float:
    """Étape 11 : V_tank_real = (1 + marge) × V_tank."""
    return (1.0 + marge) * V_tank


def debit_volumique_l_h(mdot: float, rho: float) -> float:
    """Étape 12 : débit volumique équivalent = mdot/rho [m³/s] × 3600 × 1000 [L/h]."""
    return mdot / rho * 3600.0 * 1000.0


# ---------------------------------------------------------------- orchestration
@dataclass(frozen=True)
class Resultats:
    Vj: float            # L/jour
    Qj: float            # kWh/jour
    Qu: float            # kWh/jour
    eta_c: float         # fraction
    qu: float            # kWh/m²/jour
    Ac: float            # m²
    Ac_real: float       # m²
    N_capteurs: int
    A_installee: float   # m²
    Qu_real: float       # kWh/jour
    fs: float            # fraction
    V_ballon: float      # L
    V_ballon_reco: float # L
    mdot: float          # kg/s
    debit_l_h: float     # L/h
    GT_min: float        # W/m²
    avertissements: tuple[str, ...] = ()


def calculer(e: EntreesUtilisateur, p: ParametresInternes) -> Resultats:
    """Exécute les 12 étapes dans l'ordre. Lève ErreurValidation / ErreurPhysique."""
    verif = valider(e, p)
    if verif.erreurs:
        raise ErreurValidation(list(verif.erreurs))
    avert = list(verif.avertissements)

    Vj = volume_journalier_l(e.N, e.Vp)
    Qj = energie_journaliere_kwh(p.rho, Vj, p.Cp, e.Tec, e.Tf)
    Qu = energie_solaire_utile_kwh(p.fs_target, Qj)

    eta = rendement_capteur(p.FR, p.tau_alpha, p.UL, p.Tm, p.Ta, e.GT)
    gt_min = irradiance_minimale_w_m2(p.UL, p.Tm, p.Ta, p.tau_alpha)
    if eta <= 0:
        raise ErreurPhysique([
            f"Rendement du capteur nul ou négatif ({eta * 100:.1f} %) : le capteur perd plus de chaleur "
            f"qu'il n'en capte. Dimensionnement impossible.",
            f"Irradiance minimale pour un rendement positif : GT > {gt_min:.1f} W/m² "
            f"(avec UL, Tm, Ta et τα actuels). Augmentez GT, ou réduisez UL ou (Tm − Ta).",
        ])
    if eta > 1:
        raise ErreurPhysique([f"Rendement supérieur à 100 % ({eta * 100:.1f} %) : physiquement impossible. "
                              "Vérifiez FR, τα, UL, Tm et Ta."])

    qu = energie_utile_par_m2_kwh(eta, e.GT, e.ts)
    Ac = surface_theorique_m2(Qu, qu)
    Ac_real = surface_reelle_m2(Ac, p.marge_capteurs)
    n = nombre_capteurs(Ac_real, p.A_unit)
    A_inst = surface_installee_m2(n, p.A_unit)
    Qu_real = energie_utile_reelle_kwh(A_inst, qu)
    fs = taux_couverture(Qu_real, Qj)
    if fs > 1:
        avert.append(f"Le champ installé produit {fs * 100:.0f} % du besoin journalier : "
                     "sur-dimensionnement (arrondi au capteur entier et marge de sécurité).")

    V_th = volume_ballon_theorique_l(Qj, p.rho, p.Cp, e.Tb, e.Tf)
    V_reco = volume_ballon_recommande_l(V_th, p.marge_ballon)

    # Contrôle final : aucune grandeur de sortie ne doit être non finie ou négative.
    controle = {"Qj": Qj, "Qu": Qu, "qu": qu, "Ac": Ac, "Ac_real": Ac_real, "Qu_real": Qu_real,
                "fs": fs, "V_ballon": V_th, "V_ballon_reco": V_reco}
    anormaux = [k for k, v in controle.items() if not math.isfinite(v) or v < 0]
    if anormaux:
        raise ErreurPhysique([f"Résultat physiquement invalide pour : {', '.join(anormaux)} "
                              "(valeur non finie ou négative). Vérifiez les paramètres saisis."])

    return Resultats(
        Vj=Vj, Qj=Qj, Qu=Qu, eta_c=eta, qu=qu, Ac=Ac, Ac_real=Ac_real, N_capteurs=n,
        A_installee=A_inst, Qu_real=Qu_real, fs=fs, V_ballon=V_th, V_ballon_reco=V_reco,
        mdot=p.mdot, debit_l_h=debit_volumique_l_h(p.mdot, p.rho), GT_min=gt_min,
        avertissements=tuple(avert),
    )
