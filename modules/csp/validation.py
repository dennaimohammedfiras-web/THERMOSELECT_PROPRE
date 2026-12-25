from .config import EntreesUtilisateur, ParametresInternes

def valider(e: EntreesUtilisateur, p: ParametresInternes) -> list[str]:
    errors=[]
    if e.P_e_kW<=0: errors.append("La puissance électrique visée doit être strictement positive.")
    if e.DNI<=0: errors.append("Le DNI doit être strictement positif.")
    if e.heures<=0: errors.append("La durée de fonctionnement doit être strictement positive.")
    if e.T_sortie<=e.T_entree: errors.append("La température de sortie doit être supérieure à celle d'entrée.")
    if e.T_entree<0 or e.T_sortie<0: errors.append("Les températures doivent être positives ou nulles en °C.")
    if not 0<p.eta_cycle<=1: errors.append("Le rendement du cycle doit être compris entre 0 et 1.")
    if not 0<p.facteur_aval<=1: errors.append("Le facteur aval doit être compris entre 0 et 1.")
    if p.Cp<=0 or p.rho<=0: errors.append("Cp et la masse volumique doivent être strictement positifs.")
    if not 0<p.eta_opt<=1 or not 0<p.eta_rec<=1: errors.append("Les rendements optique et récepteur doivent être compris entre 0 et 1.")
    if p.marge_surface<0: errors.append("La marge de surface ne peut pas être négative.")
    if p.largeur_module<=0 or p.longueur_module<=0: errors.append("Les dimensions du module doivent être positives.")
    return errors
