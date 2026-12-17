# Semana 10, Sesión 1: Colas de mensajes, procesamiento asíncrono y stateful vs. stateless

> Objetivo de la sesión: desacoplar dos componentes de un sistema mediante una cola de mensajes, y justificar por qué un servicio stateless facilita el escalamiento horizontal frente a uno stateful.

**Lectura previa de esta sesión:** [What are Message Queues and When to Use Them? (AlgoMaster)](https://blog.algomaster.io/p/message-queues)

**Referencia de esta sesión:** [Amazon SQS Developer Guide (AWS)](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-setting-up.html)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-10-sesion-01
```

`cola.py` trae una cola de mensajes en memoria que trabaja como Amazon SQS: un mensaje recibido queda oculto hasta que alguien lo confirma, y `vencer_visibilidad()` devuelve a la cola los que nadie confirmó. `servicios.py` trae el repositorio de reservas y un servicio de correo que puedes tumbar con `correo.caido = True`. `infraestructura.py` trae un almacén compartido (como Redis) y el balanceador round robin de la Semana 8. Los tres archivos ya están completos: no los modifiques.

## Respuesta sobre la lectura

Según el artículo, ¿qué papel cumplen el productor, el consumidor y la cola? ¿Qué gana el productor al no esperar al consumidor?

El productor es quien genera el mensaje y lo publica en la cola; el consumidor lo lee de la cola y hace el trabajo; la cola guarda los mensajes en medio, de forma duradera, hasta que alguien los procese y confirme. Al no esperar al consumidor, el productor responde de inmediato (menos latencia), no se cae ni se bloquea si el consumidor está lento o caído, y los dos quedan desacoplados: pueden escalar, desplegarse y fallar por separado, y la cola absorbe los picos de carga.

## Respuesta sobre la pregunta de la sesión pasada

Al confirmar una reserva, ReservaU envía un correo. Si el servicio de correo se cae justo en ese momento, ¿qué pasa con la reserva y con el correo, tal como está escrito ReservaU hoy?

La reserva queda registrada en el repositorio, pero como el envío del correo es síncrono y falla, el servicio le responde "error" al estudiante. El correo se pierde: nadie lo vuelve a intentar. Y si el estudiante reintenta, la cancha ya aparece "ocupada" por su propia reserva.

## Ejercicio 1: Sacar el correo del camino de la reserva

Este ejercicio se resuelve en vivo, sobre `desacoplar_correo_ejercicio1.py`. Antes de que se muestre cada resultado, responde:

**Respuesta 1:** en la versión síncrona, con el correo caído, ¿qué le responde el servicio a ana? ¿Qué pasa cuando ana reintenta?

Le responde `error`, aunque la reserva sí quedó registrada en el repositorio (1 reserva, 0 correos enviados). Cuando ana reintenta, le responde `ocupada`: su propia reserva le bloquea el horario, y ella no sabe si reservó o no.

**Respuesta 2:** en la versión con cola, con el correo caído, ¿qué le responde el servicio a ana, y dónde queda el correo mientras el proveedor no vuelve?

Le responde `confirmada`. El correo queda como mensaje en la cola (`Mensajes esperando en la cola: 1`) hasta que el proveedor vuelve; entonces el trabajador lo procesa, lo envía y lo confirma, y la cola queda en 0.

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

_(tu respuesta)_

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B o C):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

## Ejercicio 2: Un trabajador que no pierde mensajes

Ahora te toca a ti. `trabajador_confiable_ejercicio2.py` trae la clase `TrabajadorConfiable`, que recibe la cola de correos, el servicio de correo, una segunda cola para los mensajes que fallaron demasiadas veces y el número máximo de intentos.

1. Completa `procesar_uno()`: recibe, envía, y confirma solo lo que ya se envió o lo que agotó sus intentos (este último, después de publicarlo en la cola de mensajes muertos).
2. Corre las pruebas:
   ```
   pytest test_trabajador_confiable_ejercicio2.py
   ```
3. Responde: ¿qué pasaría con el mensaje si confirmaras antes de enviar y el trabajador cayera entre las dos líneas? ¿Qué muestra `test_al_menos_una_vez_puede_entregar_dos_veces` sobre el orden que elegiste?

Si confirmara antes de enviar y el trabajador cayera entre las dos líneas, el mensaje ya estaría borrado de la cola pero el correo nunca se habría enviado: se perdería para siempre. Por eso confirmo después de enviar. La prueba muestra el costo de ese orden: si el trabajador envía y cae antes de confirmar, el mensaje vuelve a la cola al vencer la visibilidad y otro trabajador lo envía otra vez, así que el estudiante recibe el correo dos veces. Es entrega "al menos una vez": se prefiere duplicar a perder, y el consumidor tiene que tolerar duplicados.

## Ejercicio 3: Una reserva en tres pasos, en varios servidores

`reserva_en_pasos_ejercicio3.py` trae `ServidorConEstado`, que guarda el borrador de cada estudiante (cancha elegida, hora elegida) en su propia memoria entre un paso y el siguiente. La primera prueba muestra qué le pasa detrás del balanceador.

1. Completa `ServidorSinEstado`: el mismo comportamiento, con el borrador en el `AlmacenCompartido` bajo la clave `"borrador:" + estudiante`.
2. Corre las pruebas:
   ```
   pytest test_reserva_en_pasos_ejercicio3.py
   ```
3. Responde: con `ServidorSinEstado`, ¿qué tienes que hacer para pasar de 2 a 10 servidores en un día de inscripciones? ¿Y con `ServidorConEstado`?

Con `ServidorSinEstado` solo hay que levantar 8 servidores más y agregarlos al balanceador; cualquiera puede atender cualquier paso porque el borrador está en el almacén compartido. Con `ServidorConEstado` no basta: el borrador vive en la memoria de un servidor, así que habría que garantizar que cada estudiante vuelva siempre al mismo servidor (sesiones persistentes) y, al agregar o quitar servidores, los borradores en curso se pierden o quedan en el servidor equivocado.

4. Responde: el estado del borrador no desapareció, se mudó. ¿Dónde vive ahora, y qué de la Semana 9 tendrías que aplicarle para que no se vuelva el nuevo punto único de falla?

Vive en el `AlmacenCompartido` (un Redis), fuera de los servidores de aplicación. Para que no sea el nuevo punto único de falla le aplicaría replicación (una primaria con réplicas y failover automático) y, si crece mucho, sharding por la clave `borrador:<estudiante>`. Además, como son datos temporales, un tiempo de vida (TTL) para los borradores abandonados.

5. Responde: otra salida sería configurar el balanceador para que mande siempre al mismo estudiante al mismo servidor (sesión persistente). ¿Qué pierde ana si ese servidor se reinicia a mitad de su reserva?

Pierde su borrador: la cancha y la hora elegidas vivían en la memoria de ese servidor. Al volver, le aparecería "sin borrador" y tendría que empezar la reserva de nuevo (y mientras tanto otro estudiante podría quedarse con la hora). Además, las sesiones persistentes reparten peor la carga.

### Checklist final

- [x] `ServicioConCola.reservar` responde sin llamar al correo.
- [x] `TrabajadorConfiable` confirma un mensaje solo después de enviarlo, o después de pasarlo a la cola de mensajes muertos.
- [x] `ServidorSinEstado` no guarda ningún dato del estudiante en `self`.
- [x] `ServidorSinEstado.elegir_hora` vuelve a guardar el borrador después de cambiarlo.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Designing robust and predictable APIs with idempotency (Stripe Engineering)](https://stripe.com/blog/idempotency)

En el Ejercicio 2, un mismo correo puede llegar dos veces. Si en vez de un correo fuera el cobro de la garantía de la cancha, ¿qué pasaría? ¿Cómo podría el servicio de pagos reconocer que una solicitud ya la procesó?

Se cobraría dos veces la garantía al estudiante. Para evitarlo, cada solicitud de cobro debería llevar una clave de idempotencia única (por ejemplo, el id de la reserva o un UUID generado una sola vez por el cliente). El servicio de pagos guarda esa clave junto con el resultado del primer cobro; si llega otra solicitud con la misma clave, no cobra de nuevo, sino que devuelve el resultado guardado.
