"""Ejercicio 3: balanceador de menos conexiones (least connections).

Corre las pruebas con:

    pytest test_menos_conexiones_ejercicio3.py

Las pruebas tambien usan tu BalanceadorRoundRobin del Ejercicio 2, para
comparar los dos algoritmos con el mismo trafico.
"""


class BalanceadorMenosConexiones:
    def __init__(self, servidores):
        self.servidores = servidores

    def enviar(self, duracion):
        # TODO: elige, entre los servidores sanos que todavia pueden
        # atender, el que tiene menos conexiones activas en este momento.
        # Si hay empate, gana el que aparece primero en la lista.
        # Enviale la solicitud y devuelve su nombre. Si ningun servidor
        # puede atenderla, devuelve None.
        mejor_servidor = None
        for servidor in self.servidores:
            if not servidor.health_check():
                continue
            if servidor.conexiones_activas() >= servidor.capacidad:
                continue
            if mejor_servidor is None or servidor.conexiones_activas() < mejor_servidor.conexiones_activas():
                mejor_servidor = servidor
        if mejor_servidor is None or not mejor_servidor.atender(duracion):
            return None
        return mejor_servidor.nombre
