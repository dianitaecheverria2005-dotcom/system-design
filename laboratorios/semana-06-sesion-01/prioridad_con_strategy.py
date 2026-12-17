"""Refactor de prioridad_sin_strategy.py con el patron Strategy: cada
politica de prioridad vive en su propia clase y Reserva solo delega.

Corre esto para ver el resultado:

    python3 prioridad_con_strategy.py
"""


class Estudiante:
    def __init__(self, nombre):
        self.nombre = nombre


class EquipoOficial:
    def __init__(self, nombre):
        self.nombre = nombre


class AdministradorDelComplejo:
    def __init__(self, nombre):
        self.nombre = nombre


class PoliticaDePrioridad:
    def es_prioritaria(self, hora_inicio, es_evento_institucional):
        raise NotImplementedError


class SinPrioridad(PoliticaDePrioridad):
    def es_prioritaria(self, hora_inicio, es_evento_institucional):
        return False


class PrioridadEquipoOficial(PoliticaDePrioridad):
    def es_prioritaria(self, hora_inicio, es_evento_institucional):
        return hora_inicio < 18


class PrioridadAdministrador(PoliticaDePrioridad):
    def es_prioritaria(self, hora_inicio, es_evento_institucional):
        return es_evento_institucional


def elegir_politica_de_prioridad(solicitante):
    """Unico lugar con isinstance: decide que estrategia usa cada solicitante."""
    if isinstance(solicitante, AdministradorDelComplejo):
        return PrioridadAdministrador()
    if isinstance(solicitante, EquipoOficial):
        return PrioridadEquipoOficial()
    return SinPrioridad()


class Reserva:
    def __init__(self, cancha, hora_inicio, solicitante, politica_prioridad=None):
        self.cancha = cancha
        self.hora_inicio = hora_inicio
        self.solicitante = solicitante
        if politica_prioridad is None:
            politica_prioridad = elegir_politica_de_prioridad(solicitante)
        self.politica_prioridad = politica_prioridad

    def es_prioritaria(self, es_evento_institucional):
        return self.politica_prioridad.es_prioritaria(self.hora_inicio, es_evento_institucional)


if __name__ == "__main__":
    reserva_1 = Reserva("Cancha 1", 17, EquipoOficial("Voleibol A"))
    reserva_2 = Reserva("Cancha 2", 20, EquipoOficial("Basquet B"))
    reserva_3 = Reserva("Cancha 3", 10, AdministradorDelComplejo("Recepcion"))
    reserva_4 = Reserva("Cancha 4", 10, Estudiante("Ana"))
    print("Voleibol A a las 17h:", reserva_1.es_prioritaria(False))
    print("Basquet B a las 20h:", reserva_2.es_prioritaria(False))
    print("Administrador, evento institucional:", reserva_3.es_prioritaria(True))
    print("Ana, estudiante regular:", reserva_4.es_prioritaria(False))
