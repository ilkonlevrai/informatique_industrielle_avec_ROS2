"""Cherche les moteurs Dynamixel branchés.

python3 -m pantograph.scan [--port /dev/ttyUSB0]
"""
import argparse

from pantograph import calibration as cal
from pantograph.ax12 import AX12Bus

BAUDRATES = [1_000_000, 57_600, 115_200, 500_000, 250_000, 200_000, 19_200, 9_600]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=cal.PORT)
    args = parser.parse_args()

    for baud in BAUDRATES:
        print(f"Recherche à {baud} bit/s...", flush=True)
        bus = AX12Bus(args.port, baud)
        found = [i for i in range(254) if bus.ping(i)]
        bus.close()
        if found:
            print(f"Moteurs trouvés à {baud} bit/s : ID {found}")
            print("Reporte ces valeurs dans calibration.py (BAUDRATE et id des moteurs).")
            return
    print("Aucun moteur trouvé : vérifie l'alimentation des moteurs, les câbles et le port.")


if __name__ == "__main__":
    main()
