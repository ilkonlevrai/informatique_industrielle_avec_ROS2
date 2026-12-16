import math

import pytest

from pantograph import calibration as cal

MOTEURS = [cal.MOTEUR_Q1, cal.MOTEUR_Q4]


@pytest.mark.parametrize("m", MOTEURS)
def test_aller_retour_angle_position(m):
    """Angle -> position -> angle redonne l'angle, à la résolution du moteur près (0,29°)."""
    q = math.radians((m["q_min"] + m["q_max"]) / 2)
    pos = cal.angle_vers_position(m, q)
    assert cal.position_vers_angle(m, pos) == pytest.approx(q, abs=math.radians(0.3))


@pytest.mark.parametrize("m", MOTEURS)
def test_angle_hors_limites_refuse(m):
    with pytest.raises(ValueError):
        cal.angle_vers_position(m, math.radians(m["q_max"] + 5))
