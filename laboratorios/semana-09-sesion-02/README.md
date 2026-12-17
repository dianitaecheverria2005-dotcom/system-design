# Semana 9, Sesión 2: Caché y CDN en sistemas a gran escala

> Objetivo de la sesión: seleccionar una estrategia de caché (cache-aside, write-through, entre otras) y explicar qué problema resuelve un CDN para contenido estático distribuido geográficamente.

**Lectura previa de esta sesión:** [Top caching strategies (ByteByteGo)](https://blog.bytebytego.com/p/top-caching-strategies)

**Referencia de esta sesión:** [HTTP caching (MDN Web Docs)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-09-sesion-02
```

`repositorio.py` simula la base de datos de ReservaU: cada operación tarda `latencia` segundos de verdad, y los contadores `consultas` y `escrituras` registran cuántas veces se llegó hasta ahí. `reloj.py` trae un `RelojSimulado` que solo avanza cuando la prueba se lo pide, para probar un tiempo de vida sin esperar de verdad. Los dos archivos ya están completos: no los modifiques.

## Respuesta sobre la lectura

Según el artículo, ¿en qué se diferencia una estrategia de caché de lectura de una de escritura? ¿Cuál de las de escritura confirma más rápido, y qué arriesga a cambio?

Las de lectura (cache-aside, read-through) deciden cómo se llena el caché cuando se lee un dato: se busca primero en el caché y, si no está, se trae de la base y se guarda. Las de escritura (write-through, write-around, write-back) deciden qué pasa con el caché y la base cuando se escribe. La que confirma más rápido es write-back (write-behind): escribe solo en el caché y responde, y pasa los cambios a la base más tarde y en lote. A cambio arriesga perder datos: si el caché se cae antes de vaciar, esas escrituras se pierden, y mientras tanto la base queda desactualizada.

## Respuesta sobre la pregunta de la sesión pasada

La disponibilidad de una cancha se consulta muchas más veces de las que alguien reserva. ¿Por qué ir a la base de datos cada vez? ¿Qué tendría que pasar para que guardar la respuesta sea un error?

No hace falta ir cada vez: la respuesta casi nunca cambia entre consultas, así que se puede servir desde un caché y ahorrar latencia y carga en la base. Guardarla sería un error si el dato cambia y el caché no se entera: por ejemplo, si alguien reserva y el caché sigue mostrando esa hora libre (dato viejo), sobre todo si esa respuesta se usa para decidir una escritura, porque llevaría a aceptar una doble reserva. También si el dato cambiara casi tan seguido como se lee: el caché no ahorraría nada.

## Ejercicio 1: Cache-aside sobre la disponibilidad

Este ejercicio se resuelve en vivo, sobre `cache_aside_ejercicio1.py`. Antes de que se muestre cada resultado, responde:

**Respuesta 1:** cada consulta al repositorio tarda 0.02 segundos. ¿Cuánto esperas que tarden 50 consultas iguales sin caché, y cuántas de esas 50 llegan al repositorio con cache-aside?

Sin caché, unos 50 × 0.02 = 1 segundo (al correrlo midió 1.012 s). Con cache-aside solo 1 de las 50 llega al repositorio (1 fallo y 49 aciertos), unos 0.02 s en total.

**Respuesta 2:** con la disponibilidad ya guardada en el caché, alguien registra una reserva a las 18 directamente en el repositorio. ¿Qué horas libres devuelve ahora el servicio con caché?

Sigue devolviendo todas las horas, incluida la de las 18: `[7, 8, ..., 17, 18, 19, 20]`, mientras que el repositorio ya dice que las 18 no están libres. El caché sirve un dato viejo porque nadie lo invalidó.

## Ejercicio 2: Invalidación y tiempo de vida

Ahora te toca a ti. `invalidacion_ttl_ejercicio2.py` trae la clase `ServicioConInvalidacionYTTL`, que recibe el repositorio, el reloj y el tiempo de vida en segundos.

1. Completa `disponibilidad(...)`: cache-aside, guardando cada entrada como una tupla `(libres, instante)` y tratando como fallo una entrada con `ttl` segundos o más.
2. Completa `reservar(...)`: verifica en el repositorio, registra, e invalida la entrada de esa cancha y esa fecha con `self.cache.pop((cancha, fecha), None)`.
3. Corre las pruebas:
   ```
   pytest test_invalidacion_ttl_ejercicio2.py
   ```
4. Responde: si ya invalidas en cada reserva, ¿para qué sirve además el tiempo de vida? Piensa en una reserva que se registra sin pasar por este servicio, como la del Ejercicio 1.

La invalidación solo funciona para las escrituras que pasan por este servicio. Si una reserva se registra por otro camino (otro servicio, un script, directo en el repositorio), el caché no se entera y seguiría mostrando el dato viejo para siempre. El tiempo de vida pone un límite a cuánto tiempo puede durar ese dato viejo: como máximo `ttl` segundos, después la entrada vence y se vuelve a consultar el repositorio. También sirve para que el caché no acumule entradas que ya nadie consulta.

## Ejercicio 3: Write-through y write-back

El ejercicio más exigente de los tres. `estrategias_escritura_ejercicio3.py` trae dos clases:

- `DisponibilidadWriteThrough`: al reservar, escribe en el repositorio y actualiza la entrada del caché en la misma operación, en vez de borrarla.
- `VisitasWriteBack`: cuenta cuántas veces se abre la página de cada cancha. Cada visita se suma solo en el caché, y `vaciar()` las pasa al repositorio, una escritura por cancha. `caer()` ya está completo: simula que el caché se reinicia antes de vaciar.

1. Completa los métodos marcados con `TODO` en las dos clases.
2. Corre las pruebas:
   ```
   pytest test_estrategias_escritura_ejercicio3.py
   ```
3. Responde: ¿por qué write-back sirve para el contador de visitas y no serviría nunca para las reservas? Usa lo que muestra `test_write_back_pierde_lo_que_no_alcanzo_a_vaciar`.

Porque write-back acepta perder lo que no alcanzó a vaciarse: en esa prueba se registran 30 visitas después del último `vaciar()`, el caché se cae y esas 30 desaparecen (`visitas("Cancha 1")` vuelve a 100). Para un contador de visitas perder unas pocas es aceptable y a cambio se ahorran muchas escrituras. Para una reserva no: el estudiante recibiría la confirmación, pero si el caché se cae la reserva no existiría en la base y otro podría reservar la misma cancha. Una reserva confirmada tiene que quedar persistida antes de responder.

4. Responde: la página de cada cancha muestra también una foto y el mapa del campus, iguales para todos los estudiantes y en todas las ciudades donde ReservaU tenga usuarios. ¿Qué componente se encarga de esos archivos, y por qué no el caché de hoy?

Un CDN (Content Delivery Network). Son archivos estáticos, iguales para todos, que se pueden copiar en servidores repartidos geográficamente y servir desde el más cercano a cada estudiante, con menos latencia y sin cargar a los servidores de ReservaU. El caché de hoy vive junto a nuestra aplicación, en un solo lugar, y guarda datos dinámicos de la base (disponibilidad); no acerca los archivos a usuarios en otras ciudades.

### Checklist final

- [x] `ServicioConInvalidacionYTTL.reservar` verifica la hora en el repositorio, nunca en el caché.
- [x] `reservar` invalida solo la entrada `(cancha, fecha)` afectada.
- [x] `DisponibilidadWriteThrough.reservar` deja el caché al día sin volver a consultar el repositorio.
- [x] `VisitasWriteBack.registrar_visita` no escribe en el repositorio.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [What are Message Queues and When to Use Them? (AlgoMaster)](https://blog.algomaster.io/p/message-queues)

Al confirmar una reserva, ReservaU envía un correo. Si el servicio de correo se cae justo en ese momento, ¿qué pasa con la reserva y con el correo, tal como está escrito ReservaU hoy?

Hoy el envío del correo es una llamada síncrona dentro del mismo flujo de reservar. Si el servicio de correo se cae, la llamada falla: según dónde ocurra, la excepción puede hacer que toda la operación de reservar falle (el estudiante ve un error aunque la reserva ya quedó registrada, o la reserva se revierte), y el correo se pierde porque nadie lo reintenta. Además, el estudiante tiene que esperar a que el correo responda para recibir su confirmación. Una cola de mensajes desacoplaría las dos cosas: la reserva se confirma y el correo se envía después, con reintentos.
