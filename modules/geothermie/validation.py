def valider(S_vitres, S_murs, T_ext, T_consigne, p):
    errors, warnings = [], []
    if S_vitres <= 0:
        errors.append("La surface des vitrages doit être strictement positive.")
    if S_murs <= 0:
        errors.append("La surface nette des murs opaques doit être strictement positive.")
    if T_consigne <= T_ext:
        errors.append("La température de consigne doit être supérieure à la température extérieure.")
    if p.V <= 0:
        errors.append("Le volume chauffé doit être positif.")
    if p.R_vitre <= 0 or p.R1 <= 0 or p.R2 <= 0 or p.Rsi <= 0 or p.Rse <= 0:
        errors.append("Toutes les résistances thermiques doivent être strictement positives.")
    if p.n_air < 0:
        errors.append("Le taux de renouvellement d’air ne peut pas être négatif.")
    if p.eta_carnot <= 0 or p.eta_carnot > 1:
        errors.append("Le facteur η_Carnot doit être compris entre 0 et 1.")
    if p.dT_eau <= 0 or p.q_forage <= 0 or p.H_rad <= 0:
        errors.append("Les paramètres hydrauliques et géométriques doivent être positifs.")
    if p.T_depart_max <= T_consigne + p.dT_eau / 2:
        errors.append("La température maximale de départ est trop faible par rapport à la consigne.")
    if p.n_air > 2:
        warnings.append("Taux de renouvellement d’air élevé : vérifiez qu’il correspond au bâtiment.")
    if p.R1 + p.R2 + p.Rsi + p.Rse < 0.5:
        warnings.append("Résistance totale des murs faible : les pertes thermiques seront élevées.")
    if p.q_forage > 60:
        warnings.append("Extraction linéique élevée : à confirmer par une étude géologique.")
    return errors, warnings
