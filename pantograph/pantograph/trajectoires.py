"""Trajectoires simples du crayon, en mm dans le repère du modèle (A1 à l'origine).

python3 -m pantograph.trajectoires : trace la zone atteignable et les exemples dans zone.png
"""
import math

import numpy as np

from pantograph import calibration as cal
from pantograph.kinematics import L0, mgi

# Positions par défaut, à ajuster d'après zone.png puis sur la maquette
HOME = (70.0, 165.0)
SEGMENT = ((45.0, 165.0), (95.0, 165.0))
CERCLE = ((70.0, 165.0), 20.0)  # centre, rayon


def segment(p0, p1, n=30):
    """n points régulièrement espacés de p0 à p1."""
    return [tuple(p) for p in np.linspace(p0, p1, n)]


def cercle(centre, rayon, n=60):
    """n points sur un cercle, le premier et le dernier confondus."""
    return [(centre[0] + rayon * math.cos(a), centre[1] + rayon * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, n)]


def atteignable(x, y):
    """Vrai si le crayon peut aller en (x, y) en respectant les limites des moteurs."""
    try:
        q1, q4 = mgi(x, y)
        cal.angle_vers_position(cal.MOTEUR_Q1, q1)
        cal.angle_vers_position(cal.MOTEUR_Q4, q4)
        return True
    except ValueError:
        return False


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    xs, ys = np.meshgrid(np.arange(-80, 220, 3), np.arange(0, 320, 3))
    ok = np.vectorize(atteignable)(xs, ys)
    plt.scatter(xs[ok], ys[ok], s=2, c="lightgray", label="zone atteignable")
    plt.plot(*zip(*segment(*SEGMENT)), "b-", label="segment")
    plt.plot(*zip(*cercle(*CERCLE)), "g-", label="cercle")
    plt.plot(*HOME, "r*", markersize=12, label="home")
    plt.plot([0, L0], [0, 0], "ko", label="moteurs (A1, A5)")
    plt.axis("equal")
    plt.xlabel("x (mm)")
    plt.ylabel("y (mm)")
    plt.legend()
    plt.savefig("zone.png", dpi=120)
    print("Image enregistrée : zone.png")
