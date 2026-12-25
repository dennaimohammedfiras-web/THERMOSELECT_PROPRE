from dataclasses import dataclass

@dataclass(frozen=True)
class EntreesUtilisateur:
    P_e_kW: float
    DNI: float
    heures: float
    T_entree: float
    T_sortie: float

@dataclass(frozen=True)
class ParametresInternes:
    eta_cycle: float = 0.38
    facteur_aval: float = 0.95
    Cp: float = 2.1
    rho: float = 800.0
    eta_opt: float = 0.72
    eta_rec: float = 0.85
    marge_surface: float = 0.10
    largeur_module: float = 5.77
    longueur_module: float = 12.0

REFERENCE_ENTREES = EntreesUtilisateur(1000.0, 750.0, 6.0, 290.0, 390.0)
REFERENCE_INTERNES = ParametresInternes()
