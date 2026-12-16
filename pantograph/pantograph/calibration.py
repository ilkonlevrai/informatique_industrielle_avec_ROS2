"""Réglages mesurés sur la maquette : à remplir devant la maquette.

Tant que CALIBRE vaut False, pilotage.py refuse de piloter la vraie maquette
(le mode --simu marche quand même, avec les valeurs provisoires ci-dessous).
"""
import math

PORT = "/dev/ttyUSB0"  # le vrai nom se trouve avec : ls /dev/ttyUSB* /dev/serial*
BAUDRATE = 1_000_000   # valeur par défaut de l'AX-12A ; scan.py la confirme
VITESSE = 80           # de 1 (très lent) à 1023. Jamais 0 : 0 = vitesse maximale

CALIBRE = False        # passer à True une fois les valeurs ci-dessous mesurées

# Un dictionnaire par moteur. Valeurs PROVISOIRES tant que CALIBRE = False.
#   id           : ID Dynamixel du moteur (donné par scan.py)
#   pos_ref      : position lue quand le bras est à l'angle q_ref
#   q_ref        : angle connu du bras, en degrés depuis l'axe x (sens trigonométrique)
#   sens         : +1 si la position augmente quand q augmente, sinon -1
#   q_min, q_max : angles extrêmes atteignables sans collision, en degrés
MOTEUR_Q1 = dict(id=1, pos_ref=512, q_ref=110.0, sens=1, q_min=80.0, q_max=150.0)  # moteur gauche (A1)
MOTEUR_Q4 = dict(id=2, pos_ref=512, q_ref=65.0, sens=1, q_min=30.0, q_max=100.0)   # moteur droit (A5)

UNITES_PAR_DEGRE = 1023 / 300


def angle_vers_position(m, q):
    """Angle q du modèle (rad) -> position moteur (0..1023). Refuse un angle hors limites."""
    q_deg = math.degrees(q)
    if not m["q_min"] <= q_deg <= m["q_max"]:
        raise ValueError(f"Moteur {m['id']} : {q_deg:.1f}° hors des limites [{m['q_min']}, {m['q_max']}]")
    pos = round(m["pos_ref"] + m["sens"] * (q_deg - m["q_ref"]) * UNITES_PAR_DEGRE)
    if not 0 <= pos <= 1023:
        raise ValueError(f"Moteur {m['id']} : position {pos} hors de 0..1023")
    return pos


def position_vers_angle(m, pos):
    """Position moteur -> angle q du modèle (rad)."""
    return math.radians(m["q_ref"] + m["sens"] * (pos - m["pos_ref"]) / UNITES_PAR_DEGRE)
