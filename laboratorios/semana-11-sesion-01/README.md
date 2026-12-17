# Semana 11, Sesión 1: Arquitectura limpia (Clean Architecture) y arquitectura hexagonal

> Objetivo de la sesión: identificar las capas y la regla de dependencia de Clean Architecture y de la arquitectura hexagonal, y refactorizar un módulo con lógica de negocio acoplada al framework o a la base de datos.

**Lectura previa de esta sesión:** [Hexagonal Architecture (Alistair Cockburn)](https://alistair.cockburn.us/hexagonal-architecture)

**Referencia de esta sesión:** [Common web application architectures (Microsoft Learn)](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-11-sesion-01
```

Cada ejercicio tiene su propia carpeta, con un archivo por capa (`dominio.py`, `puertos.py`, `casos_de_uso.py`, `adaptadores.py`). Las pruebas de cada ejercicio se corren dentro de su carpeta. La base de datos de hoy es SQLite, que viene con Python (módulo `sqlite3`): el SQL ya está escrito, no hace falta instalar nada ni saber SQL para resolver los ejercicios.

## Respuesta sobre la lectura

Según Cockburn, ¿qué problema quiere resolver la arquitectura hexagonal? ¿Qué es un puerto y qué es un adaptador?

Quiere resolver que la lógica de negocio se mezcle con lo externo, sobre todo la interfaz de usuario y la base de datos: eso hace que la aplicación sea difícil de probar automáticamente, que no pueda correr sin interfaz (por ejemplo en lote o desde pruebas) y que el trabajo se bloquee cuando la base no está disponible. Su regla es que el código de adentro no se filtre hacia afuera ni al revés. Un **puerto** es un punto por donde la aplicación conversa con el exterior con un propósito definido, y su protocolo es una API expresada en términos de la aplicación. Un **adaptador** está afuera del puerto y traduce entre esa API y una tecnología concreta (una interfaz gráfica, HTTP, una base de datos, un arnés de pruebas); varios adaptadores pueden conectarse al mismo puerto.

## Respuesta sobre la pregunta de la sesión pasada

En `ApiVersionada`, la misma clase lee rutas, valida cuerpos, traduce formatos, decide si una hora está ocupada y habla con el repositorio. Si mañana cambias el repositorio en memoria por PostgreSQL, ¿cuántos métodos tienes que tocar? ¿Y si agregas una versión 3?

Para cambiar a PostgreSQL tendría que tocar los 5 métodos que usan el repositorio (`crear_reserva_v1`, `obtener_reserva_v1`, `crear_reserva_v2`, `obtener_reserva_v2` y `borrar_reserva`). Para una versión 3, tendría que modificar `manejar` y escribir nuevos métodos `crear_reserva_v3`/`obtener_reserva_v3` que duplican de nuevo la validación, la verificación de hora ocupada y el acceso al repositorio. Todo está mezclado en la misma clase.

## Ejercicio 1: ReservaU por capas

Este ejercicio se resuelve en vivo, en la carpeta `ejercicio1/`. `reservas_acopladas.py` es la API de reservas tal como está hoy: una clase que recibe HTTP, aplica las reglas y escribe en SQLite. Córrelo una vez:

```
cd ejercicio1
python3 reservas_acopladas.py
```

Los otros cuatro archivos son la misma aplicación separada en capas, con 3 `TODO`. Antes de que se muestre cada resultado, responde:

**Respuesta 1:** en `reservas_acopladas.py`, ¿qué líneas tendrías que cambiar si la universidad pasa de SQLite a PostgreSQL? ¿Y si las reservas empiezan a llegar por un chat en vez de HTTP? ¿Qué líneas no cambian en ninguno de los dos casos?

- **SQLite → PostgreSQL:** `import sqlite3` (línea 12), `sqlite3.connect` y el `CREATE TABLE` del constructor (23-28), las dos consultas `SELECT COUNT(*)` (41-44 y 47-50), el `INSERT` (53-56), el `commit()` (57) y el uso de `cursor.lastrowid` para el id (59).
- **HTTP → chat:** la importación de `Respuesta`/`Solicitud` (14), la verificación de método y ruta (31-32), la lectura del cuerpo y la validación de campos (33-36) y todos los `return Respuesta(código, {...})` (32, 36, 38, 40, 46, 52, 58-64), porque los códigos 400/404/409/422/201 son de HTTP.
- **No cambian en ninguno de los dos:** las constantes `CANCHAS`, `HORAS_DEL_DIA` y `MAXIMO_RESERVAS_POR_DIA` (16-18) y las condiciones de las reglas de negocio: cancha conocida (37), hora dentro del horario (39), hora ocupada (45) y límite diario (51). Esas reglas son el núcleo que se mueve a `dominio.py`.

**Respuesta 2:** cuando `ReservarCancha` funcione, ¿qué necesita la prueba `test_el_caso_de_uso_rechaza_sin_guardar` para correr: SQLite, HTTP, los dos, o ninguno?

Ninguno. Usa `ReservarCancha` con `RepositorioEnMemoria`: no abre ninguna base de datos ni construye solicitudes HTTP.

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

_(tu respuesta)_

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

## Ejercicio 2: Una segunda puerta de entrada y un puerto de salida

Carpeta `ejercicio2/`. Parte de ReservaU por capas, tal como quedó en el Ejercicio 1, con dos cambios pedidos por la universidad: los estudiantes quieren reservar por chat, y cada reserva confirmada tiene que avisarle al estudiante.

1. Completa los `TODO` 1 a 3: `ReservarCancha` recibe un `Notificador` y lo usa al confirmar; `NotificadorEnMemoria` guarda lo que se envía; `AdaptadorDeMensajeria` traduce un mensaje de texto en una llamada al caso de uso.
2. Corre las pruebas:
   ```
   cd ejercicio2
   pytest test_ejercicio2.py
   ```
3. Completa el `TODO 4` de `main_ejercicio2.py` y córrelo: `python3 main_ejercicio2.py`.
4. Responde: para agregar el chat, ¿qué archivos tocaste y cuáles no? ¿Cambió `ApiHttp`? ¿Por qué el caso de uso no sabe si la reserva llegó por HTTP o por chat?

Toqué `casos_de_uso.py` (para recibir y usar el `Notificador`), `adaptadores.py` (solo para agregar `NotificadorEnMemoria` y `AdaptadorDeMensajeria`) y `main_ejercicio2.py` (para armar las piezas). No toqué `dominio.py`, `puertos.py`, `RepositorioSqlite`, `RepositorioEnMemoria` ni `ApiHttp`: `ApiHttp` no cambió. El caso de uso no sabe por dónde llegó la reserva porque recibe datos ya traducidos a términos del negocio (`estudiante`, `cancha`, `fecha`, `hora`) y devuelve un resultado del negocio; cada adaptador de entrada (HTTP o chat) se encarga de traducir su formato a esa llamada y el resultado a su propia respuesta.

5. Responde: `casos_de_uso.py` llama a `self.notificador.notificar(...)` pero no importa `NotificadorEnMemoria` ni ningún otro adaptador. ¿Quién decide qué notificador recibe? ¿Qué cambiarías para enviar los avisos por correo de verdad?

Lo decide quien arma la aplicación, el punto de composición (`main_ejercicio2.py` o las pruebas), que crea el adaptador concreto y se lo inyecta a `ReservarCancha` por el constructor. Para enviar correos de verdad escribiría un adaptador nuevo, por ejemplo `NotificadorPorCorreo(Notificador)`, que implemente `notificar` llamando al proveedor de correo, y lo pasaría en `main` en lugar de `NotificadorEnMemoria`. El caso de uso, el dominio y los demás adaptadores no cambian.

## Ejercicio 3: La cancelación, de acoplada a hexagonal

Carpeta `ejercicio3/`. `cancelaciones_acopladas.py` cancela reservas leyendo y escribiendo en SQLite, mirando la hora del computador y enviando un correo, todo en un método. Su comentario describe las cuatro reglas. Córrelo: el resultado depende de la hora a la que lo corras.

Los puertos ya están definidos en `puertos.py` (`RepositorioDeReservas`, `Reloj`, `Notificador`), y `adaptadores.py` ya trae los dos adaptadores que hablan con el sistema real (`RelojDelSistema`, `NotificadorPorCorreo`). Te toca el resto.

1. Completa los `TODO` 1 a 6: la regla de clasificación en el dominio, el caso de uso `CancelarReserva`, el repositorio en SQLite (con el SQL que hoy está dentro de `cancelaciones_acopladas.py`), el repositorio en memoria, un reloj fijo y un notificador en memoria.
2. Corre las pruebas:
   ```
   cd ejercicio3
   pytest test_ejercicio3.py
   ```
3. Responde: con `cancelaciones_acopladas.py`, ¿cómo probarías que cancelar a las 17:00 una reserva de las 18:00 penaliza, sin esperar a que el reloj marque las 17:00? ¿Qué te permite hacerlo en tu versión?

Con `cancelaciones_acopladas.py` no hay forma limpia: la hora sale directamente de `time.localtime()` dentro de `cancelar`, así que habría que correr la prueba justo a las 17:00, cambiar el reloj del computador o parchear el módulo `time` (monkeypatch). En mi versión, la hora llega por el puerto `Reloj`, así que en la prueba inyecto `RelojFijo("2026-11-10", 17)` y el caso de uso cree que son las 17:00.

4. Responde: las pruebas de `test_el_repositorio_cumple_el_puerto` corren dos veces, una con cada repositorio. ¿Qué te garantiza que las dos pasen? ¿Qué no te garantiza sobre la base de datos de producción?

Que las dos pasen garantiza que ambos adaptadores cumplen el mismo contrato del puerto (mismos ids, búsqueda, borrado y conteo de penalizaciones), así que las pruebas del caso de uso con el repositorio en memoria son representativas del de SQLite. No garantiza nada sobre la base de producción: rendimiento con muchos datos, concurrencia y locks, transacciones, que el esquema y la configuración reales sean iguales, ni diferencias de otro motor (por ejemplo, si producción usa PostgreSQL y no SQLite en memoria). Para eso hacen falta pruebas de integración contra una base como la de producción.

5. Dibuja, en texto, el hexágono de la cancelación: qué hay en el centro, qué puertos tiene, qué adaptadores se conectan a cada uno (los de prueba y los reales), y hacia dónde apuntan los `import`.

```
   Adaptadores de prueba                         Adaptadores reales
   ---------------------                         ------------------
   RepositorioEnMemoria ─┐                    ┌─ RepositorioSqlite (sqlite3)
                         ▼                    ▼
              ┌───────────────────────────────────────┐
              │      puerto RepositorioDeReservas     │
              │                                       │
   RelojFijo ►│ puerto Reloj                          │◄ RelojDelSistema (time)
              │                                       │
              │   CancelarReserva (casos_de_uso.py)   │
              │     ┌─────────────────────────────┐   │
              │     │ dominio.py: Reserva,        │   │
              │     │ clasificar_cancelacion      │   │
              │     └─────────────────────────────┘   │
              │                                       │
  Notificador►│ puerto Notificador                    │◄ NotificadorPorCorreo
  EnMemoria   └───────────────────────────────────────┘   (correo_simulado)

 Quien conduce (entrada): las pruebas (test_ejercicio3.py) o un main,
 que arman CancelarReserva inyectándole un adaptador por cada puerto.

 Dirección de los import (siempre hacia el centro):
   adaptadores.py  ──► puertos.py, dominio.py (+ sqlite3, time, correo_simulado)
   casos_de_uso.py ──► dominio.py
   dominio.py      ──► (nada)
   test_ejercicio3 ──► adaptadores.py, casos_de_uso.py, dominio.py
```

### Checklist final

- [x] `dominio.py` no importa nada.
- [x] `casos_de_uso.py` solo importa `dominio`.
- [x] Todo el SQL vive en `adaptadores.py`.
- [x] Los tests de los tres ejercicios pasan.
- [x] `main_ejercicio2.py` imprime la reserva de ana por chat, el 409 de beto por HTTP y las dos notificaciones.

## Antes de la próxima sesión

**Lectura:** [Aggregates in Domain Driven Design (Medium)](https://medium.com/ingeniouslysimple/aggregates-in-domain-driven-design-5aab3ef9901d)

La regla "un estudiante no puede tener más de 2 reservas el mismo día" vive hoy en una función del dominio que recibe un número que le pasa el caso de uso. Si dos solicitudes de ana llegan al mismo tiempo, las dos pueden leer "1 reserva" y las dos confirmarse. ¿Qué objeto del dominio tendría que ser el dueño de esa regla para que nadie pueda saltársela?

Un agregado que represente las reservas de un estudiante en un día (por ejemplo, `AgendaDelEstudiante` o `DiaDelEstudiante`), con un método `reservar(...)` que verifique el límite de 2 antes de agregar una reserva. Toda reserva nueva tendría que pasar por ese agregado, que se carga y se guarda como una unidad (con su versión o con un lock), así dos solicitudes concurrentes no pueden confirmar las dos: la segunda vería el agregado modificado y fallaría.
