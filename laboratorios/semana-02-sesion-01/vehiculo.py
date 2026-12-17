# Vehiculo -> mueva -> mover()

# Auto -> mueve por carretera -> "Conduciendo por carretera"
# Bote -> mueve por mar -> "Navegando por agua"
# Avion -> mueve por cielo -> "Volando por el aire"

class ComportamientoMover:
    def mover(self):
        raise NotImplementedError


class ConducirPorCarretera(ComportamientoMover):
    def mover(self):
        return "Conduciendo por carretera"


class NavegarPorAgua(ComportamientoMover):
    def mover(self):
        return "Navegando por agua"


class VolarPorElAire(ComportamientoMover):
    def mover(self):
        return "Volando por el aire"


class Vehiculo:
    def __init__(self, comportamiento_mover):
        self.comportamiento_mover = comportamiento_mover

    def mover(self):
        return self.comportamiento_mover.mover()


class Auto(Vehiculo):
    def __init__(self):
        super().__init__(ConducirPorCarretera())


class Bote(Vehiculo):
    def __init__(self):
        super().__init__(NavegarPorAgua())


class Avion(Vehiculo):
    def __init__(self):
        super().__init__(VolarPorElAire())


if __name__ == "__main__":
    for vehiculo in (Auto(), Bote(), Avion()):
        print(vehiculo.mover())
