from dataclasses import dataclass
from math import ceil
from .config import EntreesUtilisateur, ParametresInternes

@dataclass
class Resultats:
    P_e: float; P_cycle: float; P_champ: float; q_u: float
    eta_opt: float; eta_rec: float; eta_total: float
    A_miroirs: float; A_miroirs_reelle: float; A_module: float
    N_modules: int; A_installee: float; marge_reelle_pct: float
    delta_T: float; m_dot: float; Qv_m3_h: float
    P_solaire_incidente: float; E_champ_kWh: float; E_elec_kWh: float
    eta_solaire_elec: float; avertissements: list[str]

def calculer(e: EntreesUtilisateur, p: ParametresInternes) -> Resultats:
    dT = e.T_sortie-e.T_entree
    eta_tot = p.eta_opt*p.eta_rec
    P_cycle = e.P_e_kW/p.eta_cycle
    P_champ = P_cycle/p.facteur_aval
    q_u = e.DNI*eta_tot
    A = P_champ*1000/q_u
    A_reel = A*(1+p.marge_surface)
    A_module = p.largeur_module*p.longueur_module
    N = ceil(A_reel/A_module)
    A_inst = N*A_module
    mdot = P_champ/(p.Cp*dT)
    Qv = mdot/p.rho*3600
    P_solaire = e.DNI*A/1000
    eta_solaire_elec = e.P_e_kW/P_solaire
    warnings=[]
    if e.DNI < 500: warnings.append("DNI faible pour une centrale CSP : vérifier les conditions nominales et la stratégie d'exploitation.")
    if e.T_sortie > 400: warnings.append("Température de sortie supérieure à la plage indicative 300–400 °C citée dans le cahier des charges.")
    if dT < 20: warnings.append("Écart de température faible : le débit massique calculé devient élevé.")
    if eta_solaire_elec > 1: warnings.append("Le rendement solaire-électrique dépasse 100 % : vérifiez les entrées et les hypothèses.")
    return Resultats(e.P_e_kW,P_cycle,P_champ,q_u,p.eta_opt,p.eta_rec,eta_tot,
        A,A_reel,A_module,N,A_inst,(A_inst/A-1)*100,dT,mdot,Qv,P_solaire,
        P_champ*e.heures,e.P_e_kW*e.heures,eta_solaire_elec,warnings)
