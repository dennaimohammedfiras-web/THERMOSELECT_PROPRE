from modules.ecs.solar_engine import EntreesUtilisateur as ECSInputs, REFERENCE_INTERNES as ECS_REF, calculer as ecs_calculer
from modules.csp.engine import REFERENCE_ENTREES as CSP_E, REFERENCE_INTERNES as CSP_P, calculer as csp_calculer
from modules.geothermie.engine import Parametres as GeoParams, valider as geo_valider, dimensionner as geo_calculer

def test_ecs_engine():
    result = ecs_calculer(ECSInputs(), ECS_REF)
    assert result.Qj > 0 and result.N_capteurs >= 1

def test_csp_engine():
    result = csp_calculer(CSP_E, CSP_P)
    assert result.A_miroirs > 0 and result.N_modules >= 1

def test_geothermie_engine():
    p = GeoParams()
    errors, _ = geo_valider(12.0, 220.0, -5.0, 20.0, p)
    assert not errors
    result = geo_calculer(12.0, 220.0, -5.0, 20.0, p)
    assert result["Q_total"] > 0 and result["L_forage"] > 0
