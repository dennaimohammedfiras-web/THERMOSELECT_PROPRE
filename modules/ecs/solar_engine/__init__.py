"""Moteur de calcul du dimensionnement solaire thermique (indépendant de l'interface)."""
from .config import (
    EntreesUtilisateur,
    ParametresInternes,
    REFERENCE_INTERNES,
    ENTREES_EXEMPLE,
    ENTREES_REFERENCE,
    RECOMMANDATIONS,
)
from .calculs import calculer, Resultats
from .validation import valider, ErreurDimensionnement, ErreurValidation, ErreurPhysique

__all__ = [
    "EntreesUtilisateur", "ParametresInternes", "REFERENCE_INTERNES", "ENTREES_EXEMPLE", "ENTREES_REFERENCE", "RECOMMANDATIONS",
    "calculer", "Resultats", "valider",
    "ErreurDimensionnement", "ErreurValidation", "ErreurPhysique",
]
