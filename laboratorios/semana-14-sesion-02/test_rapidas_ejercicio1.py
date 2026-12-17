"""Ejercicio 1: la misma cobertura, en la base de la piramide. Empieza
vacio: se escribe en vivo.

Por cada prueba de punta a punta de test_suite_heredada.py que se pueda
bajar de nivel, una prueba unitaria del servicio (con RepositorioEnMemoria)
o una de integracion (con RepositorioSQLite o con la API), y una sola
prueba de punta a punta que recorra el camino completo.

    pytest test_rapidas_ejercicio1.py --durations=0
"""

import pytest

from api import ApiDeReservas
from dominio import puntos_por_cancelar, semana_de
from entorno_e2e import NavegadorSimulado
from repositorio import RepositorioEnMemoria, RepositorioSQLite
from servicio import ServicioDeReservas


# Fixtures

@pytest.fixture
def servicio():
    return ServicioDeReservas(repositorio=RepositorioEnMemoria())


@pytest.fixture
def api():
    repositorio_sql = RepositorioSQLite(":memory:")
    yield ApiDeReservas(servicio=ServicioDeReservas(repositorio=repositorio_sql))
    repositorio_sql.cerrar()


# Pruebas unitarias: reglas de dominio

def test_la_semana_va_de_lunes_a_domingo():
    assert semana_de("2026-11-16") == semana_de("2026-11-22")
    assert semana_de("2026-11-22") != semana_de("2026-11-23")


def test_los_tramos_de_puntos():
    assert puntos_por_cancelar(1440) == 0
    assert puntos_por_cancelar(120) == 1
    assert puntos_por_cancelar(119) == 2


# Pruebas unitarias: el servicio con el doble en memoria

def test_reservar_una_cancha(servicio):
    servicio.reservar("r1", "ana", "2026-11-17")

    assert servicio.repositorio.buscar("r1") == ("ana", "2026-11-17")


def test_la_cuarta_reserva_se_rechaza(servicio):
    servicio.reservar("r1", "pedro", "2026-11-26")
    servicio.reservar("r2", "pedro", "2026-11-27")
    servicio.reservar("r3", "pedro", "2026-11-28")

    # 2026-11-29 es el domingo de la misma semana (el 30 ya es otra semana).
    assert servicio.motivo_de_rechazo("pedro", "2026-11-29") == "cupo semanal agotado"
    with pytest.raises(ValueError, match="cupo semanal agotado"):
        servicio.reservar("r4", "pedro", "2026-11-29")


def test_otra_semana_tiene_cupo_nuevo(servicio):
    servicio.reservar("r1", "ana", "2026-11-20")
    servicio.reservar("r2", "ana", "2026-11-21")
    servicio.reservar("r3", "ana", "2026-11-22")

    assert servicio.motivo_de_rechazo("ana", "2026-11-23") is None


def test_el_cupo_es_de_cada_estudiante(servicio):
    servicio.reservar("r1", "ana", "2026-11-16")
    servicio.reservar("r2", "ana", "2026-11-17")
    servicio.reservar("r3", "ana", "2026-11-18")

    assert servicio.motivo_de_rechazo("beto", "2026-11-18") is None


def test_cancelar_tarde_suma_puntos(servicio):
    servicio.reservar("r1", "ana", "2026-11-17")
    servicio.cancelar("r1", 30)

    assert servicio.repositorio.puntos_de("ana") == 2


def test_cancelar_con_tiempo_no_suma_puntos(servicio):
    servicio.reservar("r1", "ana", "2026-11-17")
    servicio.cancelar("r1", 3000)

    assert servicio.repositorio.puntos_de("ana") == 0


def test_tres_puntos_bloquean(servicio):
    servicio.reservar("r1", "ana", "2026-11-17")
    servicio.cancelar("r1", 30)
    servicio.reservar("r2", "ana", "2026-11-18")
    servicio.cancelar("r2", 600)

    assert servicio.motivo_de_rechazo("ana", "2026-11-19") == "estudiante bloqueado"


def test_cancelar_libera_el_cupo(servicio):
    servicio.reservar("r1", "ana", "2026-11-16")
    servicio.reservar("r2", "ana", "2026-11-17")
    servicio.reservar("r3", "ana", "2026-11-18")
    servicio.cancelar("r3", 3000)

    assert servicio.motivo_de_rechazo("ana", "2026-11-19") is None


# Pruebas de integracion: la API sobre SQLite

def test_api_reservar_responde_201(api):
    respuesta = api.manejar({"metodo": "POST", "ruta": "/reservas",
                             "cuerpo": {"id": "r1", "estudiante": "ana", "fecha": "2026-11-17"}})

    assert respuesta["estado"] == 201


def test_api_cuarta_reserva_responde_409(api):
    for numero, fecha in enumerate(["2026-11-16", "2026-11-17", "2026-11-18"], start=1):
        api.manejar({"metodo": "POST", "ruta": "/reservas",
                     "cuerpo": {"id": "r" + str(numero), "estudiante": "ana", "fecha": fecha}})

    respuesta = api.manejar({"metodo": "POST", "ruta": "/reservas",
                             "cuerpo": {"id": "r4", "estudiante": "ana", "fecha": "2026-11-19"}})

    assert respuesta["estado"] == 409
    assert respuesta["cuerpo"]["error"] == "cupo semanal agotado"


def test_sqlite_otra_semana_tiene_cupo_nuevo():
    repositorio_sql = RepositorioSQLite(":memory:")
    servicio_sql = ServicioDeReservas(repositorio=repositorio_sql)
    servicio_sql.reservar("r1", "ana", "2026-11-20")
    servicio_sql.reservar("r2", "ana", "2026-11-21")
    servicio_sql.reservar("r3", "ana", "2026-11-22")

    assert repositorio_sql.contar_en_semana("ana", semana_de("2026-11-22")) == 3
    assert repositorio_sql.contar_en_semana("ana", semana_de("2026-11-23")) == 0
    assert servicio_sql.motivo_de_rechazo("ana", "2026-11-23") is None
    repositorio_sql.cerrar()


def test_api_cancelar_una_reserva_responde_200(api):
    api.manejar({"metodo": "POST", "ruta": "/reservas",
                 "cuerpo": {"id": "r1", "estudiante": "ana", "fecha": "2026-11-17"}})

    respuesta = api.manejar({"metodo": "DELETE", "ruta": "/reservas/r1",
                             "cuerpo": {"minutos_de_anticipacion": 3000}})

    assert respuesta["estado"] == 200


def test_api_cancelar_desconocida_404(api):
    respuesta = api.manejar({
        "metodo": "DELETE",
        "ruta": "/reservas/reserva-inexistente",
        "cuerpo": {"minutos_de_anticipacion": 90},
    })

    assert respuesta["estado"] == 404


# Punta a punta: un solo recorrido completo

def test_reservar_cancelar_ver_puntos():
    navegador = NavegadorSimulado()

    navegador.iniciar_sesion("pedro")

    assert navegador.reservar("r1", "2026-11-26")["estado"] == 201
    assert navegador.cancelar("r1", 30)["estado"] == 200
    assert navegador.ver_puntos() == 2
