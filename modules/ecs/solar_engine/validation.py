"""Validation de cohérence physique des entrées (messages en français)."""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import EntreesUtilisateur, ParametresInternes, META, RECOMMANDATIONS


class ErreurDimensionnement(Exception):
    """Erreur de base : porte une liste de messages en français."""
    def __init__(self, messages: list[str]):
        self.messages = list(messages)
        super().__init__(" | ".join(self.messages))


class ErreurValidation(ErreurDimensionnement):
    """Entrées invalides."""


class ErreurPhysique(ErreurDimensionnement):
    """Résultat intermédiaire physiquement impossible (ex. rendement <= 0)."""


@dataclass(frozen=True)
class Verification:
    erreurs: tuple[str, ...]
    avertissements: tuple[str, ...]


def _fini(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def valider(e: EntreesUtilisateur, p: ParametresInternes) -> Verification:
    """Retourne erreurs (bloquantes) et avertissements (informatifs). Ne modifie rien."""
    err: list[str] = []
    warn: list[str] = []

    # 1) Valeurs numériques valides
    toutes = {**e.__dict__, **p.__dict__}
    for nom, val in toutes.items():
        if not _fini(val):
            err.append(f"Valeur non numérique ou infinie pour « {META[nom].libelle} » ({META[nom].symbole}).")
    if err:
        return Verification(tuple(err), tuple(warn))

    # 2) Besoins en eau chaude
    if e.N != int(e.N) or e.N < 1:
        err.append("Le nombre d'occupants doit être un entier supérieur ou égal à 1.")
    if e.Vp <= 0:
        err.append("La consommation par personne (Vp) doit être strictement positive.")
    if e.Tf <= 0:
        err.append("La température d'eau froide (Tf) doit être supérieure à 0 °C (eau liquide).")
    if e.Tec <= 0 or e.Tec > 100:
        err.append("La température d'eau chaude requise (Tec) doit être comprise entre 0 °C (exclu) et 100 °C.")
    if e.Tb <= 0 or e.Tb > 100:
        err.append("La température de consigne du ballon (Tb) doit être comprise entre 0 °C (exclu) et 100 °C.")
    if e.Tec <= e.Tf:
        err.append("La température d'eau chaude requise (Tec) doit être supérieure à la température d'eau froide (Tf).")
    if e.Tb <= e.Tf:
        err.append("La consigne du ballon (Tb) doit être supérieure à la température d'eau froide (Tf) : "
                   "le volume de stockage n'est pas calculable (division par zéro ou volume négatif).")
    elif e.Tb < e.Tec:
        warn.append("Tb est inférieure à Tec : l'eau stockée n'atteint pas la température d'usage requise.")
    if e.Tb > RECOMMANDATIONS.T_ballon_max_c:
        warn.append(f"Tb ({e.Tb:g} °C) dépasse la température maximale recommandée du ballon "
                    f"({RECOMMANDATIONS.T_ballon_max_c:g} °C) : risque de brûlure, d'entartrage et de pertes accrues.")

    # 3) Conditions solaires
    if e.GT <= 0:
        err.append("L'irradiance globale (GT) doit être strictement positive.")
    elif e.GT > 1400:
        warn.append("GT dépasse 1400 W/m² : valeur très élevée, à vérifier.")
    if e.ts <= 0:
        err.append("La durée d'ensoleillement équivalente (ts) doit être strictement positive.")
    elif e.ts > 24:
        err.append("La durée d'ensoleillement (ts) ne peut pas dépasser 24 h/jour.")
    elif e.ts > 12:
        warn.append("ts dépasse 12 h/jour : valeur peu réaliste, à vérifier.")
    H = e.GT * e.ts / 1000.0
    if e.GT > 0 and e.ts > 0 and H > RECOMMANDATIONS.irradiation_annuelle_moy_kwh_m2_j:
        warn.append(f"GT × ts = {H:.2f} kWh/m²/jour dépasse l'irradiation annuelle moyenne de référence "
                    f"({RECOMMANDATIONS.irradiation_annuelle_moy_kwh_m2_j:g} kWh/m²/jour) : "
                    "conditions plus favorables que la moyenne annuelle, le champ pourrait être sous-dimensionné le reste de l'année.")
    if not -50 <= p.Ta <= 60:
        err.append("La température ambiante (Ta) doit être comprise entre -50 °C et 60 °C.")
    if p.Tm <= 0 or p.Tm >= 150:
        err.append("La température moyenne du fluide (Tm) doit être comprise entre 0 °C et 150 °C (exclus).")
    elif p.Tm <= p.Ta:
        warn.append("Tm est inférieure ou égale à Ta : le capteur ne perd pas de chaleur, résultat à interpréter avec prudence.")
    if _fini(e.Tf) and p.Tm < e.Tf:
        warn.append("Tm est inférieure à la température d'eau froide Tf : fluide du capteur plus froid que l'eau d'arrivée, cas peu cohérent.")

    # 4) Propriétés du capteur
    if not 0 < p.tau <= 1:
        err.append("La transmittance du vitrage (τ) doit être comprise entre 0 (exclu) et 1.")
    if not 0 < p.alpha <= 1:
        err.append("L'absorptivité (α) doit être comprise entre 0 (exclu) et 1.")
    if not 0 < p.FR <= 1:
        err.append("Le facteur d'évacuation de chaleur (FR) doit être compris entre 0 (exclu) et 1.")
    if p.UL < 0:
        err.append("Le coefficient de pertes (UL) ne peut pas être négatif.")
    elif p.UL == 0:
        warn.append("UL = 0 : capteur sans pertes thermiques, cas idéal non réaliste.")

    # 5) Fluide et dimensionnement
    if p.Cp <= 0:
        err.append("La chaleur massique (Cp) doit être strictement positive.")
    if p.rho <= 0:
        err.append("La masse volumique (ρ) doit être strictement positive.")
    if p.mdot <= 0:
        err.append("Le débit massique (ṁ) doit être strictement positif.")
    if p.A_unit <= 0:
        err.append("La surface unitaire d'un capteur (A_unit) doit être strictement positive.")
    if not 0 < p.fs_target <= 1:
        err.append("Le taux de couverture visé doit être compris entre 0 % (exclu) et 100 %.")
    if p.marge_capteurs < 0:
        err.append("La marge de sécurité sur les capteurs ne peut pas être négative.")
    if p.marge_ballon < 0:
        err.append("La marge de sécurité sur le ballon ne peut pas être négative.")

    return Verification(tuple(err), tuple(warn))
