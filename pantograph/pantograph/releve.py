"""Couple coupé : affiche les positions pendant qu'on bouge les bras à la main.

Sert à calibrer et à trouver les limites. Ctrl+C pour quitter.
python3 -m pantograph.releve
"""
import math
import time

from pantograph import calibration as cal
from pantograph.ax12 import AX12Bus
from pantograph.kinematics import mgd


def main():
    m1, m4 = cal.MOTEUR_Q1, cal.MOTEUR_Q4
    if not cal.CALIBRE:
        print("Calibration pas encore faite : seules les positions moteur sont justes.\n")
    bus = AX12Bus(cal.PORT, cal.BAUDRATE)
    seen1, seen4 = [], []
    try:
        bus.torque(m1["id"], False)
        bus.torque(m4["id"], False)
        while True:
            p1, p4 = bus.read_position(m1["id"]), bus.read_position(m4["id"])
            seen1.append(p1)
            seen4.append(p4)
            q1, q4 = cal.position_vers_angle(m1, p1), cal.position_vers_angle(m4, p4)
            line = f"pos {p1:4d} {p4:4d} | q1 {math.degrees(q1):6.1f}°  q4 {math.degrees(q4):6.1f}°"
            try:
                x, y = mgd(q1, q4)
                line += f" | crayon x {x:6.1f}  y {y:6.1f} mm"
            except ValueError:
                line += " | crayon : configuration impossible"
            print(line.ljust(90), end="\r", flush=True)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print()
    finally:
        bus.close()
    if seen1:
        print(f"Positions extrêmes vues : moteur {m1['id']} [{min(seen1)}, {max(seen1)}], "
              f"moteur {m4['id']} [{min(seen4)}, {max(seen4)}]")


if __name__ == "__main__":
    main()
