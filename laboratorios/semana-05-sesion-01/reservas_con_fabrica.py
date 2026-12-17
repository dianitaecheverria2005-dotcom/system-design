"""Version con Factory Method: la decision de que clase de reserva crear
vive en un solo lugar.

Corre esto para ver ambas funciones en accion:

    python3 reservas_con_fabrica.py
"""

from reservas_sin_fabrica import (
    EquipoOficial,
    Estudiante,
    ReservaConPrioridad,
    ReservaRegular,
)


class CreadorDeReserva:
    """Creador abstracto: cada subclase decide que reserva concreta crear."""

    def crear_reserva(self, cancha, fecha, hora_inicio, hora_fin, solicitante):
        raise NotImplementedError

    def registrar(self, origen, cancha, fecha, hora_inicio, hora_fin, solicitante):
        reserva = self.crear_reserva(cancha, fecha, hora_inicio, hora_fin, solicitante)
        print(origen + ":", reserva.confirmar())
        return reserva


class CreadorDeReservaRegular(CreadorDeReserva):
    def crear_reserva(self, cancha, fecha, hora_inicio, hora_fin, solicitante):
        return ReservaRegular(cancha, fecha, hora_inicio, hora_fin, solicitante)


class CreadorDeReservaConPrioridad(CreadorDeReserva):
    def crear_reserva(self, cancha, fecha, hora_inicio, hora_fin, solicitante):
        return ReservaConPrioridad(cancha, fecha, hora_inicio, hora_fin, solicitante)


def elegir_creador_de_reserva(solicitante):
    """Unico lugar con el isinstance que decide que clase de reserva crear."""
    if isinstance(solicitante, EquipoOficial):
        return CreadorDeReservaConPrioridad()
    return CreadorDeReservaRegular()


def registrar_reserva_desde_formulario_web(cancha, fecha, hora_inicio, hora_fin, solicitante):
    creador = elegir_creador_de_reserva(solicitante)
    return creador.registrar("Formulario web", cancha, fecha, hora_inicio, hora_fin, solicitante)


def registrar_reserva_desde_conserje(cancha, fecha, hora_inicio, hora_fin, solicitante):
    creador = elegir_creador_de_reserva(solicitante)
    return creador.registrar("Registro de conserje", cancha, fecha, hora_inicio, hora_fin, solicitante)


if __name__ == "__main__":
    registrar_reserva_desde_formulario_web("Cancha 1", "2026-10-01", "18:00", "19:00", Estudiante("Ana"))
    registrar_reserva_desde_conserje("Cancha 2", "2026-10-01", "17:00", "18:00", EquipoOficial("Voleibol A"))
