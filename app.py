import math
import pandas as pd
import streamlit as st

from modules.ecs.solar_engine import (
    EntreesUtilisateur as ECSInputs, ParametresInternes as ECSParams,
    REFERENCE_INTERNES as ECS_REF, calculer as ecs_calculer,
    valider as ecs_valider, ErreurDimensionnement
)
from modules.csp.engine import EntreesUtilisateur as CSPInputs, ParametresInternes as CSPParams, REFERENCE_ENTREES as CSP_E_REF, REFERENCE_INTERNES as CSP_P_REF, calculer as csp_calculer, valider as csp_valider
from modules.geothermie.engine import Parametres as GeoParams, valider as geo_valider, dimensionner as geo_calculer

st.set_page_config(page_title="THERMOSELECT", page_icon="🌞", layout="wide")
st.markdown("""
<style>
.block-container{max-width:1450px;padding-top:1.2rem}
.hero{padding:1.35rem 1.6rem;border-radius:18px;background:linear-gradient(110deg,#102b46,#176b78);color:white;margin-bottom:1rem}
.hero h1{color:white;margin:0;font-size:2.25rem}
.logo-thermo{color:#ff4545;font-weight:900}
.logo-select{color:#4da3ff;font-weight:900}
.hero p{color:#e1f0f2;margin:.35rem 0 0}
div[data-testid="stMetric"]{background:rgba(128,128,128,.07);border:1px solid rgba(128,128,128,.15);padding:13px;border-radius:12px}
</style>
""",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1><span class="logo-thermo">THERMO</span><span class="logo-select">SELECT</span></h1><p>Plateforme intégrée de pré-dimensionnement des systèmes thermiques renouvelables</p></div>',unsafe_allow_html=True)
module=st.sidebar.radio("Choisir un système",["ECS solaire — capteurs plans","CSP — cylindro-parabolique","Géothermie — PAC et radiateurs"])
mode=st.sidebar.radio("Mode",["Utilisateur","Ingénieur"])
st.sidebar.caption("Outil pédagogique de pré-dimensionnement. Les résultats ne remplacent pas une étude professionnelle.")

def metrics(items,ncol=3):
    cols=st.columns(ncol)
    for i,(label,val,unit) in enumerate(items):
        cols[i%ncol].metric(label,f"{val:,.2f} {unit}" if isinstance(val,(int,float)) else str(val))

if module.startswith("ECS"):
    st.header("☀️ Eau chaude sanitaire — capteurs solaires plans")
    st.caption("Modèle d'origine conservé : irradiance globale GT dans le plan du capteur (et non DNI).")
    e0=ECSInputs()
    if mode=="Utilisateur":
        with st.form("ecs_user"):
            a,b=st.columns(2)
            with a:
                N=st.number_input("Nombre d'occupants",1,100,int(e0.N))
                Vp=st.number_input("Consommation [L/personne/jour]",1.0,500.0,float(e0.Vp))
                Tec=st.number_input("Température eau chaude requise [°C]",1.0,100.0,float(e0.Tec))
                Tf=st.number_input("Température eau froide [°C]",0.1,60.0,float(e0.Tf))
            with b:
                Tb=st.number_input("Consigne ballon [°C]",1.0,100.0,float(e0.Tb))
                ts=st.number_input("Ensoleillement équivalent [h/jour]",0.1,24.0,float(e0.ts))
                GT=st.number_input("Irradiance globale GT [W/m²]",1.0,1400.0,float(e0.GT))
            go=st.form_submit_button("Calculer",type="primary",use_container_width=True)
        e=ECSInputs(int(N),Vp,Tec,Tf,Tb,ts,GT); p=ECS_REF
    else:
        st.info("Mode ingénieur : modification des paramètres internes du capteur et du fluide.")
        with st.form("ecs_eng"):
            a,b,c=st.columns(3)
            with a:
                N=st.number_input("Occupants",1,100,int(e0.N)); Vp=st.number_input("L/personne/jour",1.0,500.0,float(e0.Vp))
                Tec=st.number_input("Tec [°C]",1.0,100.0,float(e0.Tec)); Tf=st.number_input("Tf [°C]",0.1,60.0,float(e0.Tf)); Tb=st.number_input("Tb [°C]",1.0,100.0,float(e0.Tb))
            with b:
                ts=st.number_input("ts [h/j]",0.1,24.0,float(e0.ts)); GT=st.number_input("GT [W/m²]",1.0,1400.0,float(e0.GT))
                tau=st.number_input("Transmittance τ",0.01,1.0,float(ECS_REF.tau)); alpha=st.number_input("Absorptivité α",0.01,1.0,float(ECS_REF.alpha))
                FR=st.number_input("Facteur FR",0.01,1.0,float(ECS_REF.FR))
            with c:
                UL=st.number_input("Pertes UL [W/m².K]",0.0,30.0,float(ECS_REF.UL)); Ta=st.number_input("Température ambiante [°C]",-50.0,60.0,float(ECS_REF.Ta))
                Tm=st.number_input("Température moyenne fluide [°C]",1.0,149.0,float(ECS_REF.Tm)); Cp=st.number_input("Cp [kJ/kg.K]",0.1,10.0,float(ECS_REF.Cp))
                rho=st.number_input("ρ [kg/m³]",1.0,2000.0,float(ECS_REF.rho))
            go=st.form_submit_button("Calculer",type="primary",use_container_width=True)
        e=ECSInputs(int(N),Vp,Tec,Tf,Tb,ts,GT)
        p=ECSParams(tau,alpha,FR,UL,Ta,Cp,rho,ECS_REF.mdot,ECS_REF.A_unit,ECS_REF.fs_target,ECS_REF.marge_capteurs,ECS_REF.marge_ballon,Tm)
    if go:
        try:
            res=ecs_calculer(e,p)
            for w in res.avertissements: st.warning(w)
            metrics([("Besoin journalier",res.Qj,"kWh/j"),("Rendement capteur",res.eta_c*100,"%"),("Surface théorique",res.Ac,"m²"),("Nombre de capteurs",res.N_capteurs,""),("Surface installée",res.A_installee,"m²"),("Ballon recommandé",res.V_ballon_reco,"L")],3)
            st.subheader("Bilan détaillé")
            st.dataframe(pd.DataFrame([
                ["Volume d'eau journalier",res.Vj,"L/j"],["Énergie solaire visée",res.Qu,"kWh/j"],["Énergie utile par m²",res.qu,"kWh/m²/j"],
                ["Surface avec marge",res.Ac_real,"m²"],["Énergie utile réelle",res.Qu_real,"kWh/j"],["Couverture solaire réelle",res.fs*100,"%"],
                ["Volume théorique ballon",res.V_ballon,"L"],["Débit massique",res.mdot,"kg/s"],["Débit volumique",res.debit_l_h,"L/h"],["GT minimal",res.GT_min,"W/m²"]
            ],columns=["Grandeur","Valeur","Unité"]),hide_index=True,use_container_width=True)
        except (ErreurDimensionnement,ValueError) as ex: st.error(str(ex))
    else: st.info("Saisissez les données puis cliquez sur Calculer.")

elif module.startswith("CSP"):
    st.header("☀️ Centrale solaire thermodynamique — capteurs cylindro-paraboliques")
    st.caption("Moteur reconstruit selon les équations et valeurs de référence documentées dans le README CSP reçu.")
    if mode=="Utilisateur":
        with st.form("csp_user"):
            a,b=st.columns(2)
            with a:
                Pe=st.number_input("Puissance électrique nette visée [kW]",1.0,100000.0,1000.0,50.0)
                dni=st.number_input("DNI [W/m²]",1.0,1400.0,750.0,25.0)
                h=st.number_input("Durée [h]",0.1,24.0,6.0,0.5)
            with b:
                tin=st.number_input("Température entrée huile [°C]",-50.0,600.0,290.0,5.0)
                tout=st.number_input("Température sortie huile [°C]",-50.0,700.0,390.0,5.0)
            go=st.form_submit_button("Calculer",type="primary",use_container_width=True)
        e=CSPInputs(Pe,dni,h,tin,tout); p=CSP_P_REF
    else:
        with st.form("csp_eng"):
            st.subheader("Entrées de fonctionnement")
            a,b,c=st.columns(3)
            with a:
                Pe=st.number_input("Puissance électrique nette [kW]",1.0,100000.0,1000.0,50.0)
                dni=st.number_input("DNI [W/m²]",1.0,1400.0,750.0,25.0)
                h=st.number_input("Durée [h]",0.1,24.0,6.0,0.5)
            with b:
                tin=st.number_input("Température entrée [°C]",-50.0,600.0,290.0,5.0)
                tout=st.number_input("Température sortie [°C]",-50.0,700.0,390.0,5.0)
                cycle=st.number_input("Rendement cycle",0.01,1.0,0.38,0.01)
                aval=st.number_input("Facteur aval",0.01,1.0,0.95,0.01)
            with c:
                cp=st.number_input("Cp huile [kJ/kg.K]",0.01,10.0,2.1,0.05)
                rho=st.number_input("Masse volumique [kg/m³]",1.0,2000.0,800.0,10.0)
                opt=st.number_input("Rendement optique",0.01,1.0,0.72,0.01)
                rec=st.number_input("Rendement récepteur",0.01,1.0,0.85,0.01)
            margin=st.number_input("Marge surface [fraction]",0.0,2.0,0.10,0.01)
            width=st.number_input("Largeur module [m]",0.1,20.0,5.77,0.1)
            length=st.number_input("Longueur module [m]",0.1,100.0,12.0,0.5)
            go=st.form_submit_button("Calculer",type="primary",use_container_width=True)
        e=CSPInputs(Pe,dni,h,tin,tout); p=CSPParams(cycle,aval,cp,rho,opt,rec,margin,width,length)
    if go:
        errors=csp_valider(e,p)
        if errors:
            for x in errors: st.error(x)
        else:
            r=csp_calculer(e,p)
            metrics([("Surface miroirs",r.A_miroirs,"m²"),("Surface avec marge",r.A_miroirs_reelle,"m²"),("Modules",r.N_modules,"modules"),("Surface installée",r.A_installee,"m²"),("Puissance thermique champ",r.P_champ,"kWth"),("Débit massique",r.m_dot,"kg/s"),("Débit volumique",r.Qv_m3_h,"m³/h"),("Rendement optique-thermique",r.eta_total*100,"%")],4)
            st.dataframe(pd.DataFrame([
                ["Puissance cycle",r.P_cycle,"kWth"],["Puissance utile par m²",r.q_u,"W/m²"],["Surface module",r.A_module,"m²"],
                ["Écart installé / théorique",r.marge_reelle_pct,"%"],["Écart de température huile",r.delta_T,"K"],["Énergie thermique champ",r.E_champ_kWh,"kWhth"],
                ["Énergie électrique nette",r.E_elec_kWh,"kWhe"],["Rendement solaire-électrique estimé",r.eta_solaire_elec*100,"%"]
            ],columns=["Grandeur","Valeur","Unité"]),hide_index=True,use_container_width=True)
            for w in r.avertissements: st.warning(w)
    else: st.info("Saisissez les conditions de fonctionnement puis cliquez sur Calculer.")

else:
    st.header("🌍 Pompe à chaleur géothermique — chauffage par radiateurs")
    d=GeoParams()
    with st.form("geo_form"):
        st.subheader("Données du bâtiment")
        a,b=st.columns(2)
        with a:
            Sv=st.number_input("Surface totale vitrages [m²]",0.1,1000.0,12.0,0.5)
            Sm=st.number_input("Surface nette murs [m²]",1.0,10000.0,220.0,5.0)
        with b:
            Text=st.number_input("Température extérieure de dimensionnement [°C]",-40.0,25.0,-5.0,1.0)
            Tcons=st.number_input("Température intérieure de consigne [°C]",10.0,30.0,20.0,0.5)
        if mode=="Ingénieur":
            st.subheader("Paramètres avancés")
            a,b,c=st.columns(3)
            with a:
                V=st.number_input("Volume chauffé [m³]",10.0,100000.0,d.V,10.0)
                Rv=st.number_input("Résistance vitrage [m².K/W]",0.05,10.0,d.R_vitre,0.05)
                R1=st.number_input("Résistance couche 1",0.01,20.0,d.R1,0.1)
                R2=st.number_input("Résistance couche 2",0.01,20.0,d.R2,0.1)
            with b:
                Rsi=st.number_input("Rsi",0.001,2.0,d.Rsi,0.01)
                Rse=st.number_input("Rse",0.001,2.0,d.Rse,0.01)
                na=st.number_input("Renouvellement air [vol/h]",0.0,5.0,d.n_air,0.1)
                Tsol=st.number_input("Température sol [°C]",-5.0,25.0,d.T_sol,0.5)
            with c:
                eta=st.number_input("Facteur correction COP Carnot",0.1,0.8,d.eta_carnot,0.01)
                Tdmax=st.number_input("Départ eau max [°C]",25.0,80.0,d.T_depart_max,1.0)
                dTe=st.number_input("Écart départ-retour [K]",1.0,20.0,d.dT_eau,0.5)
                Hrad=st.number_input("Hauteur caractéristique radiateur [m]",0.1,3.0,d.H_rad,0.1)
            eps=st.number_input("Émissivité radiateur",0.1,1.0,d.eps,0.05)
            qf=st.number_input("Extraction sol [W/m]",10.0,100.0,d.q_forage,5.0)
            reserve=st.number_input("Marge forage [%]",0.0,50.0,d.reserve_pct,1.0)
            p=GeoParams(V,Rv,R1,R2,Rsi,Rse,na,Tsol,eta,Tdmax,dTe,Hrad,eps,qf,reserve)
        else: p=d
        go=st.form_submit_button("Calculer le dimensionnement",type="primary",use_container_width=True)
    if go:
        errors,warnings=geo_valider(Sv,Sm,Text,Tcons,p)
        if errors:
            for x in errors: st.error(x)
        else:
            r=geo_calculer(Sv,Sm,Text,Tcons,p)
            for w in warnings+r["avertissements"]: st.warning(w)
            metrics([("Puissance chauffage",r["Q_total"]/1000,"kW"),("COP estimé",r["COP"],""),("Surface radiateurs",r["S_rad_requise"],"m²"),("Longueur sondes",r["L_forage"],"m"),("Puissance électrique",r["P_elec"]/1000,"kW"),("Puissance prélevée sol",r["Q_sol"]/1000,"kW")],3)
            st.subheader("Bilan thermique")
            st.dataframe(pd.DataFrame([
                ["Pertes murs",r["Q_murs"]/1000,"kW"],["Pertes vitrages",r["Q_vitres"]/1000,"kW"],["Pertes ventilation",r["Q_vent"]/1000,"kW"],
                ["ΔT intérieur-extérieur",r["dT"],"K"],["Débit massique eau",r["debit_kg_s"],"kg/s"],["Débit volumique eau",r["debit_L_h"],"L/h"],
                ["Température départ calculée",r["T_depart_eau"],"°C"],["Température moyenne radiateur",r["T_rad_max"],"°C"],
                ["Résistance totale mur",r["R_tot"],"m².K/W"],["Coefficient U mur",r["U_mur"],"W/m².K"],["Coefficient U vitrage",r["U_vitre"],"W/m².K"]
            ],columns=["Grandeur","Valeur","Unité"]),hide_index=True,use_container_width=True)
            if not r["depart_OK"]: st.error("La température de départ requise dépasse la limite : augmenter la surface d'émission ou choisir des émetteurs adaptés.")
    else: st.info("Saisissez les données du bâtiment puis cliquez sur Calculer.")

st.divider()
st.caption("THERMOSELECT • Version intégrée • Résultats indicatifs")
