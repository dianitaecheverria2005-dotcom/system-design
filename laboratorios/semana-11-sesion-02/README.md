# Semana 11, Sesión 2: Domain-Driven Design: bounded contexts, agregados y value objects

> Objetivo de la sesión: delimitar el bounded context del sistema propio y diseñar al menos un agregado con su raíz, sus entidades internas y sus value objects.

**Lectura previa de esta sesión:** [Aggregates in Domain Driven Design (Medium)](https://medium.com/ingeniouslysimple/aggregates-in-domain-driven-design-5aab3ef9901d)

**Referencia de esta sesión:** [Use tactical DDD to design microservices (Microsoft Learn, Azure Architecture Center)](https://learn.microsoft.com/en-us/azure/architecture/microservices/model/tactical-domain-driven-design)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-11-sesion-02
```

El Ejercicio 2 importa `FranjaHoraria` y `Reserva` de `franja_ejercicio1.py`, así que necesita ese archivo completo.

## Respuesta sobre la lectura

Según el artículo, ¿qué es un agregado? ¿Qué reglas protege el agregado `Car` del ejemplo, y por qué la regla de las 4 ruedas no se puede verificar desde una `Wheel`?

Un agregado es un grupo de objetos relacionados (entidades y value objects) que se tratan como una sola unidad para los cambios, con una entidad raíz que es la única puerta de entrada desde afuera; la raíz garantiza que las reglas (invariantes) del grupo se cumplan después de cada operación, y el agregado se carga y se guarda completo. El agregado `Car` protege reglas del conjunto, como que el auto tenga exactamente 4 ruedas y que las ruedas solo se agreguen, cambien o quiten a través del auto. Esa regla no se puede verificar desde una `Wheel` porque cada rueda solo se conoce a sí misma: no sabe cuántas otras ruedas tiene el auto; solo la raíz, que ve el conjunto completo, puede contarlas.

## Respuesta sobre la pregunta de la sesión pasada

La regla "un estudiante no puede tener más de 2 reservas el mismo día" vive hoy en una función que recibe un número que le pasa el caso de uso. Si dos solicitudes de ana llegan al mismo tiempo, las dos pueden leer "1 reserva" y confirmarse. ¿Qué objeto del dominio tendría que ser el dueño de esa regla para que nadie pueda saltársela?

Un agregado que contenga todas las reservas de un estudiante en un día (por ejemplo `AgendaDelEstudiante`), cuya raíz tenga el método para reservar y verifique el límite de 2 antes de agregar. Como el agregado se carga y se guarda como una unidad (con control de concurrencia, por ejemplo una versión), dos solicitudes simultáneas no pueden pasar las dos: la segunda vería que el agregado cambió y sería rechazada.

## Ejercicio 1: Una franja y una reserva

Este ejercicio se resuelve en vivo, sobre `franja_ejercicio1.py`. Córrelo una vez antes de que empiece:

```
python3 franja_ejercicio1.py
```

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** sin resolver, `franja_a == franja_b` imprime `False` aunque las dos franjas tienen la misma fecha y las mismas horas, y una franja de 20 a 18 tiene duración -2. ¿Qué esperas que cambie en esas dos líneas con `@dataclass(frozen=True)` y `__post_init__`?

Con `@dataclass(frozen=True)` el `__eq__` generado compara por valor (fecha, inicio y fin), así que `franja_a == franja_b` pasa a imprimir `True`. Con `__post_init__` la franja de 20 a 18 ya no se puede crear: lanza `ValueError("franja invalida")` al construirla, así que nunca llega a existir una duración de -2.

**Respuesta 2:** `reserva` y `la_misma_leida_otra_vez` tienen el mismo id y franjas distintas. Con el `__eq__` por id, ¿son iguales? ¿Por qué una reserva no se compara como una franja?

Sí, son iguales (`True`), porque tienen el mismo id. Una reserva es una entidad: tiene identidad propia y continuidad en el tiempo; aunque cambie de franja (la movieron) sigue siendo la misma reserva `r-1`. Una franja es un value object: no tiene identidad, solo importa su valor, así que dos franjas con los mismos datos son intercambiables.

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

## Ejercicio 2: El calendario de una cancha

`calendario_ejercicio2.py` trae `CalendarioDeCancha`, la raíz de un agregado que guarda todas las reservas de una cancha en un día. Su comentario describe las dos reglas que tiene que cumplir siempre.

1. Completa los cinco `TODO`.
2. Corre las pruebas:
   ```
   pytest test_calendario_ejercicio2.py
   ```
3. Responde: `reservas()` devuelve tuplas `(id, estudiante, franja)` y no los objetos `Reserva` de `self._reservas`. ¿Qué podría hacer alguien de afuera si recibiera los objetos `Reserva`? ¿Por qué con la franja no hay ese riesgo?

Con los objetos `Reserva` podría cambiarles la franja o el estudiante directamente (`reserva.franja = ...`), saltándose `mover()` y sus reglas: podría dejar dos reservas solapadas o a un estudiante con más de 2 horas sin que el calendario se entere. Con la franja no hay riesgo porque `FranjaHoraria` es un value object inmutable (`frozen=True`): no se puede modificar, y además la lista y las tuplas que devuelve `reservas()` son copias nuevas.

4. Responde: este agregado puede garantizar "máximo 2 horas por estudiante en esta cancha este día". ¿Puede garantizar "máximo 2 horas por estudiante entre todas las canchas"? ¿Qué agregado haría falta, y qué regla dejaría de poder garantizar ese otro agregado?

No: cada `CalendarioDeCancha` solo ve las reservas de su cancha, así que un estudiante podría tener 2 horas en cada cancha. Haría falta un agregado centrado en el estudiante, por ejemplo `AgendaDelEstudiante` (todas sus reservas de un día en todas las canchas). Pero ese agregado ya no podría garantizar que dos reservas de una cancha no se solapen, porque no ve las reservas de los demás estudiantes en esa cancha. Cada agregado solo puede garantizar reglas sobre los datos que contiene; la otra regla habría que cumplirla con consistencia eventual o con una verificación entre agregados.

## Ejercicio 3: La garantía, en el contexto de Pagos

`garantias_ejercicio3.py` describe en su comentario dos piezas del contexto de Pagos de ReservaU: el value object `Dinero` y el agregado `GarantiaDeReserva`. Esta vez no hay código de partida: escribes las dos clases.

1. Escribe `Dinero` y `GarantiaDeReserva`.
2. Corre las pruebas:
   ```
   pytest test_garantias_ejercicio3.py
   ```
3. Completa el mapa de contextos de ReservaU: una fila por bounded context, con qué significa "Estudiante" (o cómo se le llama) adentro, y qué agregado o agregados viven ahí. Agrega los contextos que creas que faltan.

| Bounded context | Qué significa "Estudiante" adentro | Agregados |
|---|---|---|
| Reservas | El **solicitante**: quien reserva y juega en la cancha; importa su id, su límite de horas y si es equipo oficial | `CalendarioDeCancha` |
| Pagos | El **titular**: la persona que paga la garantía con su tarjeta, no necesariamente la que juega | `GarantiaDeReserva` |
| Identidad | El **usuario**: una cuenta con credenciales, correo institucional y rol (estudiante, capitán, administrador) | `Usuario` (o `CuentaDeUsuario`) |
| Notificaciones | El **destinatario**: a quién y por qué canal (correo o SMS) se le envía un aviso | `PreferenciasDeNotificacion` |
| Sanciones | El **infractor**: el estudiante que acumula no-shows o cancelaciones tardías | `HistorialDePenalizaciones` |

4. Responde: `GarantiaDeReserva` guarda `id_reserva` como un texto, no la `Reserva`. ¿Qué pasaría si guardara el objeto: quién podría cambiar la reserva, y qué tendría que cargarse de la base de datos cada vez que se cobra una garantía?

Si guardara el objeto `Reserva`, el agregado de Pagos tendría una referencia directa a un objeto de otro agregado (y de otro contexto): cualquiera con la garantía podría cambiar la reserva (moverla o cancelarla) saltándose al `CalendarioDeCancha`, que es su raíz, y rompiendo sus reglas. Además, cada vez que se cobra una garantía habría que cargar de la base la reserva y, para que sea válida, todo su `CalendarioDeCancha` con las demás reservas de la cancha. Guardando solo `id_reserva`, cada agregado se carga y se modifica por separado.

5. Responde: cuando ana no se presenta, Reservas y Pagos tienen que enterarse. ¿Cambiarías la reserva y la garantía en la misma operación, o una después de la otra? ¿Qué pasa si la segunda falla?

Una después de la otra, no en la misma operación: cada agregado se modifica en su propia transacción. Reservas marca el no-show y publica un evento ("ana no se presentó a r-1"); Pagos lo recibe y cobra la garantía. Si la segunda falla, la reserva ya quedó como no-show pero la garantía sigue retenida: el sistema queda inconsistente por un tiempo. Por eso el evento tiene que quedar en una cola duradera y reintentarse (el cobro debe ser idempotente, con el id de la reserva como clave) hasta que se aplique, o pasar a una cola de mensajes muertos para revisión manual o una acción compensatoria.

### Checklist final

- [x] Ningún value object se puede modificar después de creado, y uno inválido no llega a existir.
- [x] Dos entidades son iguales solo si tienen el mismo id.
- [x] Ninguna operación rechazada del calendario ni de la garantía deja el objeto cambiado.
- [x] Nada de lo que devuelve `CalendarioDeCancha` permite cambiarlo sin pasar por sus métodos.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [A Case Against the Observer Pattern (Medium)](https://medium.com/@JamieScanlon/a-case-against-the-observer-pattern-dc1cbd80a6a1)

Cuando ana cancela su reserva de las 18:00, beto, que la estaba esperando, no se entera hasta que vuelve a abrir la app y consulta. Si la app consultara sola cada 30 segundos, ¿cuántas consultas haría un día de inscripciones con 2000 estudiantes esperando? ¿Quién debería avisarle a beto?

Una consulta cada 30 segundos son 2 por minuto, 120 por hora y 2880 por día por estudiante; con 2000 estudiantes serían 2000 × 2880 = 5.760.000 consultas en un día, casi todas para recibir "no cambió nada". Debería avisarle el propio sistema: cuando se cancela la reserva, el que conoce el cambio (el calendario o el servicio de reservas) publica un evento y se le notifica a beto (patrón Observer/publicador-suscriptor, por ejemplo con una notificación push o un WebSocket).
