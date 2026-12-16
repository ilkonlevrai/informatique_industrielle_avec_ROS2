"""Communication avec les servomoteurs Dynamixel AX-12A (protocole 1.0).

Positions moteur : 0 à 1023 pour 0° à 300° (environ 0,29° par unité).
"""
import time

# Adresses de la table de contrôle de l'AX-12A
TORQUE_ENABLE = 24
GOAL_POSITION = 30
MOVING_SPEED = 32
PRESENT_POSITION = 36
MOVING = 46


class AX12Bus:
    """Bus réel : la carte d'interface Dynamixel branchée au Raspberry Pi."""

    def __init__(self, port, baudrate):
        # Importé ici pour que le mode --simu marche sans le SDK installé
        from dynamixel_sdk import PacketHandler, PortHandler

        self.port = PortHandler(port)
        self.packet = PacketHandler(1.0)
        try:
            opened = self.port.openPort()
        except Exception as e:
            opened, reason = False, e
        else:
            reason = "refusé"
        if not opened:
            raise RuntimeError(f"Impossible d'ouvrir {port} ({reason}) : carte branchée ? "
                               "bon nom de port ? groupe dialout ?")
        if not self.port.setBaudRate(baudrate):
            raise RuntimeError(f"Vitesse {baudrate} refusée par le port")

    def _check(self, result, error, action):
        from dynamixel_sdk import COMM_SUCCESS

        if result != COMM_SUCCESS:
            raise RuntimeError(f"{action} : {self.packet.getTxRxResult(result)}")
        if error:
            raise RuntimeError(f"{action} : {self.packet.getRxPacketError(error)}")

    def ping(self, dxl_id):
        from dynamixel_sdk import COMM_SUCCESS

        _, result, _ = self.packet.ping(self.port, dxl_id)
        return result == COMM_SUCCESS

    def torque(self, dxl_id, on):
        result, error = self.packet.write1ByteTxRx(self.port, dxl_id, TORQUE_ENABLE, int(on))
        self._check(result, error, f"Couple du moteur {dxl_id}")

    def set_speed(self, dxl_id, speed):
        """Vitesse de 1 (très lent) à 1023. 0 voudrait dire « vitesse maximale » : interdit ici."""
        if not 1 <= speed <= 1023:
            raise ValueError("La vitesse doit être entre 1 et 1023")
        result, error = self.packet.write2ByteTxRx(self.port, dxl_id, MOVING_SPEED, speed)
        self._check(result, error, f"Vitesse du moteur {dxl_id}")

    def read_position(self, dxl_id):
        pos, result, error = self.packet.read2ByteTxRx(self.port, dxl_id, PRESENT_POSITION)
        self._check(result, error, f"Lecture du moteur {dxl_id}")
        return pos

    def write_position(self, dxl_id, pos):
        if not 0 <= pos <= 1023:
            raise ValueError(f"Position {pos} hors de 0..1023")
        result, error = self.packet.write2ByteTxRx(self.port, dxl_id, GOAL_POSITION, pos)
        self._check(result, error, f"Consigne du moteur {dxl_id}")

    def is_moving(self, dxl_id):
        moving, result, error = self.packet.read1ByteTxRx(self.port, dxl_id, MOVING)
        self._check(result, error, f"État du moteur {dxl_id}")
        return bool(moving)

    def close(self):
        self.port.closePort()


class FakeBus:
    """Faux bus pour tester sans la maquette : les moteurs vont instantanément à la consigne."""

    def __init__(self, ids, start=512):
        self.pos = {i: start for i in ids}

    def ping(self, dxl_id):
        return dxl_id in self.pos

    def torque(self, dxl_id, on):
        pass

    def set_speed(self, dxl_id, speed):
        if not 1 <= speed <= 1023:
            raise ValueError("La vitesse doit être entre 1 et 1023")

    def read_position(self, dxl_id):
        return self.pos[dxl_id]

    def write_position(self, dxl_id, pos):
        if not 0 <= pos <= 1023:
            raise ValueError(f"Position {pos} hors de 0..1023")
        self.pos[dxl_id] = pos

    def is_moving(self, dxl_id):
        return False

    def close(self):
        pass


def wait_until_stopped(bus, ids, timeout=5.0):
    """Attend que tous les moteurs aient atteint leur consigne."""
    start = time.time()
    time.sleep(0.02)
    while any(bus.is_moving(i) for i in ids):
        if time.time() - start > timeout:
            raise TimeoutError("Les moteurs n'atteignent pas la consigne : bras bloqué ?")
        time.sleep(0.01)
