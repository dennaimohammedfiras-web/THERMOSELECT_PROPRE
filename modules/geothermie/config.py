from dataclasses import dataclass

@dataclass(frozen=True)
class Parametres:
    # Références préliminaires : modifiables dans l'interface ingénieur
    V: float = 300.0                 # m3, volume de référence caché en mode utilisateur
    R_vitre: float = 1.0 / 1.4       # m2.K/W ; U vitrage = 1/R
    R1: float = 1.33                 # m2.K/W
    R2: float = 0.50                 # m2.K/W
    Rsi: float = 0.13                # m2.K/W
    Rse: float = 0.04                # m2.K/W
    n_air: float = 0.50              # vol/h
    T_sol: float = 10.0              # degC
    eta_carnot: float = 0.40         # -
    T_depart_max: float = 55.0       # degC
    dT_eau: float = 5.0              # K
    H_rad: float = 0.60              # m
    eps: float = 0.90                # -
    q_forage: float = 40.0           # W/m
    reserve_pct: float = 10.0        # %
    rho_cp_air: float = 1200.0       # J/(m3.K)
    cp_eau: float = 4180.0           # J/(kg.K)
    sigma: float = 5.670374e-8       # W/(m2.K4)
