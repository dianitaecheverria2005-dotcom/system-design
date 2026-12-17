# Semana 10, Sesión 2: Diseño de APIs REST: contratos, versionado, idempotencia

> Objetivo de la sesión: diseñar un endpoint REST idempotente y una estrategia de versionado que no rompa a los clientes existentes de la API.

**Lectura previa de esta sesión:** [Designing robust and predictable APIs with idempotency (Stripe Engineering)](https://stripe.com/blog/idempotency)

**Referencia de esta sesión:** [API Design Guide (Google Cloud)](https://docs.cloud.google.com/apis/design)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-10-sesion-02
```

`http_simulado.py` trae una versión mínima de HTTP: `Solicitud`, `Respuesta`, un `Cliente` que reenvía la misma solicitud si no le llega respuesta, y una `RedInestable` que entrega cada solicitud a la API pero pierde las primeras respuestas en el camino de vuelta. `dominio.py` trae el repositorio de reservas y la pasarela que cobra la garantía de cada reserva. Los dos archivos ya están completos: no los modifiques.

## Respuesta sobre la lectura

Según el artículo, ¿qué problema resuelve una clave de idempotencia, y quién la genera: el cliente o el servidor? ¿Por qué el artículo dice que reintentar es inevitable en una red?

La clave de idempotencia permite reintentar con seguridad una operación que tiene efectos (como cobrar): si el servidor recibe otra vez una solicitud con la misma clave, reconoce que ya la procesó y devuelve el mismo resultado en vez de repetir el efecto. La genera el cliente (por ejemplo, un UUID aleatorio) y la manda en la cabecera `Idempotency-Key`. Reintentar es inevitable porque la red no es confiable: una conexión puede cortarse antes de llegar al servidor, mientras el servidor procesa o después de que respondió, y el cliente no tiene forma de saber en cuál de esos casos está; la única manera de asegurarse de que la operación se hizo es reintentar.

## Respuesta sobre la pregunta de la sesión pasada

Un mismo correo puede llegar dos veces cuando la cola entrega al menos una vez. Si en vez de un correo fuera el cobro de la garantía de la cancha, ¿qué pasaría? ¿Cómo podría el servicio de pagos reconocer que una solicitud ya la procesó?

Se le cobraría dos veces la garantía al estudiante. El servicio de pagos podría reconocerla con una clave de idempotencia: el cliente genera una clave única para ese cobro (por ejemplo, ligada a la reserva) y la envía con cada intento; el servicio guarda la clave con la respuesta del primer cobro y, si la clave ya existe, devuelve esa respuesta sin volver a cobrar.

## Ejercicio 1: El contrato de las reservas

Este ejercicio se resuelve en vivo, sobre `api_v1_ejercicio1.py`. Antes de que se muestre cada resultado, responde:

**Respuesta 1:** `POST /v1/reservas` con un cuerpo sin `fecha` ni `hora`. ¿Qué código de estado corresponde, y por qué no 404 ni 500?

`400 Bad Request` con `{"error": "faltan campos"}`. Es un error del cliente: la solicitud está mal formada según el contrato. No es 404 porque la ruta `/v1/reservas` sí existe, y no es 500 porque el servidor no falló; funcionó bien al rechazar un cuerpo inválido.

**Respuesta 2:** beto crea una reserva y la red pierde la respuesta. El cliente reenvía la misma solicitud. ¿Qué código recibe beto, y cuántas reservas hay en el repositorio?

La primera solicitud sí creó la reserva, pero la respuesta se perdió. Al reenviar la misma solicitud, la hora ya está ocupada (por su propia reserva), así que beto recibe `409 {"error": "hora ocupada"}` aunque su reserva existe. En el repositorio hay 2 reservas (la de ana y la de beto). Con el pago es peor: el POST no es idempotente y la pasarela cobra varias veces.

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

## Ejercicio 2: Un pago que no se cobra dos veces

Ahora te toca a ti. `pagos_idempotentes_ejercicio2.py` trae `ApiDePagos` con un solo endpoint, `POST /v1/pagos`.

1. Completa `crear_pago(...)` con la cabecera `Idempotency-Key`: sin clave, 400; clave repetida con el mismo cuerpo, la respuesta guardada; clave repetida con otro cuerpo, 422; clave nueva, el pago.
2. Corre las pruebas:
   ```
   pytest test_pagos_idempotentes_ejercicio2.py
   ```
3. Responde: en `test_con_la_red_perdiendo_tres_respuestas_cobra_una_sola_vez`, la API recibe la misma solicitud cuatro veces. ¿Por qué el cliente tiene que generar la clave una sola vez, antes del primer intento, y no una nueva en cada reintento?

Porque la clave es lo que identifica que los cuatro envíos son *la misma* operación. Si el cliente generara una clave nueva en cada reintento, para la API serían cuatro pagos distintos y cobraría cuatro veces. Con la misma clave, la API cobra en el primer intento, guarda la respuesta y en los otros tres devuelve esa misma respuesta (`cobro-1`) sin cobrar.

4. Responde: tu API guarda las respuestas en un diccionario de la instancia. ¿Qué pasa con la idempotencia si ReservaU corre tres instancias de la API detrás del balanceador, como en la sesión pasada? ¿Dónde tendrían que vivir las respuestas guardadas?

Se rompe: cada instancia tiene su propio diccionario, y como el balanceador puede mandar cada reintento a una instancia distinta, la que recibe el reintento no conoce la clave y vuelve a cobrar. Las respuestas guardadas tienen que vivir en un almacén compartido por todas las instancias (Redis o la base de datos), con una escritura atómica de la clave para que dos instancias no cobren al mismo tiempo, y con un tiempo de vida (por ejemplo 24 horas).

## Ejercicio 3: Una versión 2 que no rompe la versión 1

`versionado_ejercicio3.py` trae `ApiVersionada`, con la versión 1 completa. La versión 2 cambia la forma de la hora (`"inicio": "18:00"` y `"duracion_min"` al crear, `"inicio"` y `"fin"` al leer) y las dos versiones comparten las mismas reservas.

1. Completa `representar_v2`, `crear_reserva_v2`, `obtener_reserva_v2` y `borrar_reserva`.
2. Corre las pruebas:
   ```
   pytest test_versionado_ejercicio3.py
   ```
3. Responde: el equipo de la web propone otra salida, cambiar `"hora"` por `"inicio"` directamente en `/v1/` "porque es más claro". ¿Qué le pasa a la app del celular que nadie actualizó? ¿Qué cambio sí podrías hacerle a la respuesta de `/v1/` sin crear una versión nueva?

La app del celular dejaría de funcionar: sigue enviando y leyendo `"hora"` como entero, así que sus POST serían rechazados por faltar campos y al leer no encontraría `hora`. Sería un cambio incompatible para clientes que no se actualizan. Sin crear una versión nueva sí puedo hacer cambios compatibles hacia atrás: agregar campos nuevos a la respuesta de `/v1/` (por ejemplo, agregar `"inicio"` y `"fin"` además de `"hora"`), porque los clientes viejos ignoran los campos que no conocen; lo que no puedo es quitar, renombrar ni cambiar el tipo de un campo existente.

4. Responde: en `test_un_delete_reintentado_por_la_red_no_borra_otra_cosa`, el cliente recibe 404 aunque su primer DELETE sí borró la reserva. ¿Es idempotente tu DELETE? Justifica con lo que queda en el repositorio.

Sí. Idempotente significa que repetir la solicitud deja el servidor en el mismo estado que hacerla una sola vez, no que la respuesta sea la misma. El primer DELETE borró `r-1` (204); los reintentos encuentran que ya no existe y responden 404, pero no borran nada más: el repositorio queda solo con `["r-2"]`, exactamente igual que con un solo DELETE.

5. Escribe el contrato del recurso reservas de ReservaU en su versión 2: una fila por endpoint, con método, ruta, cuerpo que recibe, respuestas posibles (código y cuerpo) y si es idempotente.

| Método | Ruta | Cuerpo | Respuestas | ¿Idempotente? |
|---|---|---|---|---|
| POST | `/v2/reservas` | `{"estudiante", "cancha", "fecha", "inicio": "HH:00", "duracion_min": 60}` | 201 `{"id", "estudiante", "cancha", "fecha", "inicio", "fin"}`; 400 `{"error": "faltan campos"}`, `{"error": "duracion no permitida"}` o `{"error": "inicio invalido"}`; 404 `{"error": "cancha desconocida"}`; 409 `{"error": "hora ocupada"}` | No (un reintento crea otra reserva o recibe 409) |
| GET | `/v2/reservas/{id}` | ninguno | 200 `{"id", "estudiante", "cancha", "fecha", "inicio", "fin"}`; 404 `{"error": "reserva desconocida"}` | Sí (solo lee) |
| DELETE | `/v2/reservas/{id}` | ninguno | 204 sin cuerpo; 404 `{"error": "reserva desconocida"}` | Sí (el estado final es el mismo) |

### Checklist final

- [x] `crear_reserva` (v1) responde 400, 404, 409 o 201, en ese orden de verificación.
- [x] `crear_pago` no cobra nunca dos veces con la misma clave.
- [x] La respuesta guardada se devuelve tal cual, con el mismo id de cobro.
- [x] Ningún cambio de la versión 2 modifica `representar_v1` ni `crear_reserva_v1`.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Hexagonal Architecture (Alistair Cockburn)](https://alistair.cockburn.us/hexagonal-architecture)

En `ApiVersionada`, la misma clase lee rutas, valida cuerpos, traduce formatos, decide si una hora está ocupada y habla con el repositorio. Si mañana cambias el repositorio en memoria por PostgreSQL, ¿cuántos métodos tienes que tocar? ¿Y si agregas una versión 3?

Con el repositorio: todos los métodos que hablan con él (`crear_reserva_v1`, `obtener_reserva_v1`, `crear_reserva_v2`, `obtener_reserva_v2`, `borrar_reserva`), es decir, 5 métodos, porque la lógica HTTP, las reglas de negocio y el acceso a datos están mezclados en la misma clase. Con una versión 3 tendría que modificar `manejar` (el ruteo) y agregar otro `crear_reserva_v3`/`obtener_reserva_v3` duplicando de nuevo la validación de cancha, la verificación de hora ocupada y la creación. Separar el núcleo (casos de uso) de los adaptadores (HTTP y repositorio) evitaría esa duplicación.
