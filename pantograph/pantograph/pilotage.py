"""Fait dessiner la maquette.

python3 -m pantograph.pilotage [--simu] [--vitesse 80] {home,segment,cercle}
--simu : sans la maquette, avec un faux bus (pour tester le code chez soi).
Ctrl+C coupe le couple des moteurs.
"""
import argparse
import math

from pantograph import calibration as cal
from pantograph.ax12 import AX12Bus, FakeBus, wait_until_stopped
from pantograph.kinematics import mgd, mgi
from pantograph.trajectoires import CERCLE, HOME, SEGMENT, cercle, segment

M1, M4 = cal.MOTEUR_Q1, cal.MOTEUR_Q4


def consignes(points):
    """Positions moteur de tous les points, calculées AVANT de bouger :
    si un seul point est hors limites, rien ne part."""
    return [(cal.angle_vers_position(M1, q1), cal.angle_vers_position(M4, q4))
            for q1, q4 in (mgi(x, y) for x, y in points)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("forme", choices=["home", "segment", "cercle"])
    parser.add_argument("--simu", action="store_true")
    parser.add_argument("--vitesse", type=int, default=cal.VITESSE)
    args = parser.parse_args()

    points = {"home": [HOME], "segment": segment(*SEGMENT), "cercle": cercle(*CERCLE)}[args.forme]
    targets = consignes(points)

    ids = (M1["id"], M4["id"])
    if args.simu:
        bus = FakeBus(ids)
    elif not cal.CALIBRE:
        raise SystemExit("Calibration pas faite : remplis calibration.py et mets CALIBRE = True "
                         "(ou lance avec --simu).")
    else:
        bus = AX12Bus(cal.PORT, cal.BAUDRATE)

    worst = 0.0
    try:
        for i in ids:
            bus.set_speed(i, args.vitesse)  # toujours AVANT d'activer le couple
            bus.torque(i, True)
        for (x, y), (p1, p4) in zip(points, targets):
            bus.write_position(M1["id"], p1)
            bus.write_position(M4["id"], p4)
            wait_until_stopped(bus, ids)
            # Où est vraiment le crayon, d'après les positions relues ?
            q1 = cal.position_vers_angle(M1, bus.read_position(M1["id"]))
            q4 = cal.position_vers_angle(M4, bus.read_position(M4["id"]))
            worst = max(worst, math.dist(mgd(q1, q4), (x, y)))
        print(f"Terminé : {len(points)} points, écart max au tracé voulu {worst:.2f} mm")
    except KeyboardInterrupt:
        print("\nArrêt demandé.")
    finally:
        for i in ids:
            try:
                bus.torque(i, False)
            except Exception:
                pass
        bus.close()


if __name__ == "__main__":
    main()
