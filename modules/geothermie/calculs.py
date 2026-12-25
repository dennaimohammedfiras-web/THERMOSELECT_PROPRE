import math

def h_conv_laminaire(T_paroi, T_air, H):
    return 1.42 * (abs(T_paroi - T_air) / H) ** 0.25

def h_rayonnement(T_paroi, T_air, eps, sigma):
    Tm = 0.5 * (T_paroi + T_air) + 273.15
    return 4.0 * eps * sigma * Tm ** 3

def dimensionner(S_vitres, S_murs, T_ext, T_consigne, p):
    dT = T_consigne - T_ext
    R_tot = p.Rsi + p.R1 + p.R2 + p.Rse
    U_mur = 1.0 / R_tot
    U_vitre = 1.0 / p.R_vitre

    Q_murs = U_mur * S_murs * dT
    Q_vitres = U_vitre * S_vitres * dT
    Q_vent = p.rho_cp_air * p.n_air * p.V / 3600.0 * dT
    Q_total = Q_murs + Q_vitres + Q_vent

    # Surface de radiateur nécessaire à la température maximale autorisée.
    T_rad_max = p.T_depart_max - p.dT_eau / 2.0
    hc = h_conv_laminaire(T_rad_max, T_consigne, p.H_rad)
    hr = h_rayonnement(T_rad_max, T_consigne, p.eps, p.sigma)
    q_surface = (hc + hr) * (T_rad_max - T_consigne)
    S_rad_requise = Q_total / q_surface

    # Température moyenne de radiateur théoriquement nécessaire avec une surface de référence de 8 m2.
    S_rad_ref = 8.0
    lo, hi = T_consigne + 0.1, max(p.T_depart_max + 30.0, 100.0)
    for _ in range(100):
        mid = (lo + hi) / 2
        hc_mid = h_conv_laminaire(mid, T_consigne, p.H_rad)
        hr_mid = h_rayonnement(mid, T_consigne, p.eps, p.sigma)
        power = S_rad_ref * (hc_mid + hr_mid) * (mid - T_consigne)
        if power < Q_total:
            lo = mid
        else:
            hi = mid
    T_rad_req_ref = (lo + hi) / 2
    T_depart_ref = T_rad_req_ref + p.dT_eau / 2.0
    depart_OK = T_depart_ref <= p.T_depart_max

    # COP estimé au régime de départ maximal autorisé (calcul de dimensionnement prudent).
    T_hot = p.T_depart_max + 273.15
    T_cold = p.T_sol - 5.0 + 273.15
    if T_hot <= T_cold:
        raise ValueError("Les températures source et départ ne permettent pas le calcul du COP.")
    COP = p.eta_carnot * T_hot / (T_hot - T_cold)
    P_elec = Q_total / COP
    Q_sol = Q_total - P_elec
    debit_kg_s = Q_total / (p.cp_eau * p.dT_eau)
    debit_L_h = debit_kg_s * 3600.0
    L_forage = (Q_sol / p.q_forage) * (1.0 + p.reserve_pct / 100.0)

    return {
        "dT": dT, "R_tot": R_tot, "U_mur": U_mur, "U_vitre": U_vitre,
        "Q_murs": Q_murs, "Q_vitres": Q_vitres, "Q_vent": Q_vent, "Q_total": Q_total,
        "S_rad_requise": S_rad_requise, "T_rad_max": T_rad_max,
        "T_rad_requise_ref": T_rad_req_ref, "T_depart_eau": T_depart_ref,
        "depart_OK": depart_OK, "COP": COP, "P_elec": P_elec, "Q_sol": Q_sol,
        "debit_kg_s": debit_kg_s, "debit_L_h": debit_L_h, "L_forage": L_forage,
        "h_conv": hc, "h_ray": hr,
    }
