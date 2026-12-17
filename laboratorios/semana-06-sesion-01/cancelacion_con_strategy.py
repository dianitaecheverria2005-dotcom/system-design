"""Refactor de cancelacion_sin_strategy.py con el patron Strategy: la
regla de cancelacion se inyecta como una politica intercambiable.

Corre esto para ver el resultado:

    python3 cancelacion_con_strategy.py
"""


class Estudiante:
    def __init__(self, nombre):
        self.nombre = nombre


class AdministradorDelComplejo:
    def __init__(self, nombre):
        self.nombre = nombre


class PoliticaDeCancelacion:
    def resolver(self, hora_inicio, hora_actual):
        raise NotImplementedError


class CancelacionConNoShow(PoliticaDeCancelacion):
    """Regla general: con menos de 2 horas de anticipacion es no-show."""

    def resolver(self, hora_inicio, hora_actual):
        if hora_inicio - hora_actual < 2:
            return "no_show"
        return "cancelada"


class CancelacionAdministrativa(PoliticaDeCancelacion):
    """El administrador cancela por mantenimiento: nunca es no-show."""

    def resolver(self, hora_inicio, hora_actual):
        return "cancelada"


def elegir_politica_de_cancelacion(solicitante):
    """Unico lugar con isinstance."""
    if isinstance(solicitante, AdministradorDelComplejo):
        return CancelacionAdministrativa()
    return CancelacionConNoShow()


class Reserva:
    def __init__(self, cancha, hora_inicio, solicitante, politica_cancelacion=None):
        self.cancha = cancha
        self.hora_inicio = hora_inicio
        self.solicitante = solicitante
        self.estado = "activa"
        if politica_cancelacion is None:
            politica_cancelacion = elegir_politica_de_cancelacion(solicitante)
        self.politica_cancelacion = politica_cancelacion

    def cancelar(self, hora_actual):
        self.estado = self.politica_cancelacion.resolver(self.hora_inicio, hora_actual)
        return self.estado


if __name__ == "__main__":
    reserva_1 = Reserva("Cancha 1", 18, Estudiante("Ana"))
    print("Ana cancela a las 17h (falta 1 hora):", reserva_1.cancelar(17))

    reserva_2 = Reserva("Cancha 2", 18, Estudiante("Beto"))
    print("Beto cancela a las 15h (faltan 3 horas):", reserva_2.cancelar(15))

    reserva_3 = Reserva("Cancha 3", 18, AdministradorDelComplejo("Recepcion"))
    print("Administrador cancela por mantenimiento:", reserva_3.cancelar(17))
