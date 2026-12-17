# Semana 6, Sesión 2: ReservaU con patrón Facade: unificar disponibilidad, calendario y notificación

> Objetivo de la sesión: aplicar el patrón Facade para exponer una interfaz simple sobre los subsistemas de disponibilidad, registro en calendario y notificación de ReservaU.

**Lectura previa de esta sesión:** [The Facade Design Pattern: Simplifying Complex Subsystems Through Unified Interfaces (Medium)](https://tobiaslang.medium.com/the-facade-design-pattern-simplifying-complex-subsystems-through-unified-interfaces-a569d0589ac3)

**Referencia de esta sesión:** [Facade (Refactoring.Guru)](https://refactoring.guru/design-patterns/facade)

## Antes de empezar

Entra a esta carpeta y corre el ejemplo de partida:

```
cd laboratorios/semana-06-sesion-02
python3 cliente_sin_facade.py
```

Mira las dos líneas de salida: la primera reserva se confirma, la segunda (misma cancha, mismo horario) se rechaza por disponibilidad. Con eso arrancamos la discusión de hoy.

## Respuesta sobre la lectura

Antes de que se abra la discusión: según el artículo, después de que existe una Facade, ¿el código cliente pierde la posibilidad de hablar directo con un subsistema, o solo deja de ser obligatorio para el caso común?

No lo pierde: la Facade no oculta ni bloquea los subsistemas, solo ofrece una interfaz simplificada para el caso común. Si un cliente necesita algo más fino, todavía puede hablar directamente con el subsistema.

## Respuesta sobre la pregunta de apertura

**Respuesta:** si `registrar_reserva_desde_formulario_web` y `registrar_reserva_desde_conserje` repiten la misma secuencia de 3 llamadas a los subsistemas, ¿qué problema aparece cuando ReservaU necesita agregar un cuarto paso obligatorio al flujo?

Hay que agregar ese paso en cada función que repite la secuencia (las dos de hoy y cualquier otro punto de entrada futuro). Es fácil olvidar uno y que un canal registre reservas sin el paso obligatorio, y la lógica del flujo queda duplicada y acoplada a los tres subsistemas en varios lugares.

## Ejercicio 1: Construir la Facade
Este ejercicio se resuelve en vivo, sobre `cliente_sin_facade.py`. Antes de que se muestre la solución, responde:

**Respuesta 1:** ¿qué subsistemas necesita conocer `FacadeDeReservas` para poder ofrecer un método `reservar(...)` completo?

Los tres subsistemas: `VerificadorDeDisponibilidad` (para saber si el horario está libre), `CalendarioDeCancha` (para registrar la `Reserva`) y el de notificación (`elegir_creador_de_notificador`, para avisar al solicitante por correo o SMS).

**Respuesta 2:** con la Facade ya construida, ¿en cuántos lugares del código hay que agregar un cuarto paso obligatorio (por ejemplo, un log de auditoría)?

En uno solo: dentro de `FacadeDeReservas.reservar(...)`. Todos los puntos de entrada lo heredan automáticamente.

## Ejercicio 2: Ambos puntos de entrada usando la Facade
Seguimos con los mismos dos puntos de entrada de `cliente_sin_facade.py` (formulario web, registro de conserje), ahora usando `FacadeDeReservas`.

**Respuesta 1:** antes de ver el refactor, ¿qué clases o funciones esperas que ya no aparezcan mencionadas dentro de `registrar_reserva_desde_formulario_web` ni de `registrar_reserva_desde_conserje`?

`VerificadorDeDisponibilidad`/`verificador.esta_disponible`, `Reserva`, `CalendarioDeCancha`/`calendario.registrar` y `elegir_creador_de_notificador`/`crear_notificador`. Las dos funciones solo llaman a `facade.reservar(...)` y muestran el resultado.

**Respuesta 2:** ¿Facade elimina la lógica de verificar disponibilidad, registrar en el calendario y notificar, o solo cambia dónde vive esa lógica?

Solo cambia dónde vive: la verificación, el registro y la notificación siguen existiendo en los subsistemas y se coordinan dentro de la Facade. Lo que desaparece es la duplicación de esa coordinación en cada cliente.

## Ejercicio 3: Extender la Facade con cancelar

Ahora te toca extender `FacadeDeReservas`: `facade_ejercicio3.py` ya trae `reservar(...)` completo y las clases de política de cancelación de la Semana 6, Sesión 1 (`CancelacionEstandar`, `CancelacionSinPenalidad`, `elegir_politica_de_cancelacion`). Falta un método.

1. Completa el método `cancelar(self, reserva, hora_actual)` de `FacadeDeReservas`: usa `elegir_politica_de_cancelacion(reserva.solicitante)` para obtener la política correcta, guarda el resultado de `politica.resolver(reserva.hora_inicio, hora_actual)` en `reserva.estado`, y notifica ese resultado con `elegir_creador_de_notificador(reserva.solicitante)` usando el mensaje exacto `"tu reserva fue registrada como "` concatenado con `reserva.estado`. El método retorna ese mismo mensaje.
2. Corre las pruebas:
   ```
   pytest test_facade_ejercicio3.py
   ```
3. Antes de dar por terminado el ejercicio, revisa: ¿tu método `cancelar` llama a `elegir_politica_de_cancelacion` y a `elegir_creador_de_notificador`, o reimplementa esa lógica con su propio `isinstance`? Si la reimplementa, no estás reutilizando el Strategy de la sesión pasada.

**Respuesta:** llama a las dos funciones. `cancelar` no tiene ningún `isinstance` propio: obtiene la política con `elegir_politica_de_cancelacion(reserva.solicitante)` y el notificador con `elegir_creador_de_notificador(reserva.solicitante)`.

### Checklist final

- [x] `cancelar` usa `elegir_politica_de_cancelacion(reserva.solicitante)`, sin repetir la lógica de la política con un `isinstance` propio.
- [x] `reserva.estado` queda actualizado con el resultado de `politica.resolver(...)` antes de construir el mensaje de notificación.
- [x] El mensaje de notificación es exactamente `"tu reserva fue registrada como "` concatenado con `reserva.estado`.
- [x] Después de cancelar, `verificador.esta_disponible(...)` vuelve a retornar `True` para ese mismo horario.
- [x] Los 5 tests de `test_facade_ejercicio3.py` pasan.

## Antes de la próxima sesión

Dos estudiantes intentan reservar la misma cancha, el mismo horario, casi al mismo instante. `VerificadorDeDisponibilidad.esta_disponible(...)` responde que sí a ambos antes de que ninguna de las dos reservas se haya registrado todavía. ¿Qué tendría que pasar distinto para que solo una de las dos reservas termine confirmada?

La verificación y el registro tienen que ocurrir como una sola operación atómica: mientras una solicitud verifica y registra, la otra no puede intercalarse. Por ejemplo, tomando un lock sobre esa cancha y horario (control pesimista) o registrando con una versión del calendario y rechazando la escritura si la versión cambió entre la lectura y el registro (control optimista). Así la segunda solicitud vuelve a verificar, ve la reserva ya registrada y es rechazada.
