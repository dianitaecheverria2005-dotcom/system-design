"""Refactor de cliente_sin_facade.py con el patron Facade: los dos
puntos de entrada hablan con una sola interfaz, FacadeDeReservas, en
vez de coordinar ellos mismos los 3 subsistemas.

Corre esto para ver el resultado:

    python3 cliente_con_facade.py
"""

from disponibilidad import Reserva, VerificadorDeDisponibilidad, Estudiante, EquipoOficial
from calendario import CalendarioDeCancha
from notificacion import elegir_creador_de_notificador


class FacadeDeReservas:
    """Unica puerta de entrada al flujo de reservar: disponibilidad,
    calendario y notificacion quedan detras de reservar(...)."""

    def __init__(self):
        self.calendario = CalendarioDeCancha()
        self.verificador = VerificadorDeDisponibilidad(self.calendario)

    def reservar(self, cancha, fecha, hora_inicio, hora_fin, solicitante):
        if not self.verificador.esta_disponible(cancha, fecha, hora_inicio, hora_fin):
            return None, "cancha no disponible."
        reserva = Reserva(cancha, fecha, hora_inicio, hora_fin, solicitante)
        self.calendario.registrar(reserva)
        notificador = elegir_creador_de_notificador(solicitante).crear_notificador()
        return reserva, notificador.enviar("tu reserva fue confirmada")


facade = FacadeDeReservas()


def registrar_reserva_desde_formulario_web(cancha, fecha, hora_inicio, hora_fin, solicitante):
    reserva, mensaje = facade.reservar(cancha, fecha, hora_inicio, hora_fin, solicitante)
    print("Formulario web:", mensaje)
    return reserva


def registrar_reserva_desde_conserje(cancha, fecha, hora_inicio, hora_fin, solicitante):
    reserva, mensaje = facade.reservar(cancha, fecha, hora_inicio, hora_fin, solicitante)
    print("Registro de conserje:", mensaje)
    return reserva


if __name__ == "__main__":
    registrar_reserva_desde_formulario_web("Cancha 1", "2026-10-01", 18, 19, Estudiante("Ana"))
    registrar_reserva_desde_conserje("Cancha 1", "2026-10-01", 18, 19, EquipoOficial("Voleibol A"))
