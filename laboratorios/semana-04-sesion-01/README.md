# Semana 4, Sesión 1: De Dominio y Casos de Uso a Clases de Diseño: Diagramas de Robustez

> Objetivo de la sesión: construir un diagrama de robustez (método ICONIX) que traduzca un caso de uso y el modelo de dominio en clases de frontera, control y entidad.

**Lectura previa de esta sesión:** [ICONIX Process Today (Medium)](https://delatbabel.medium.com/iconix-process-today-d6ce13d8f964)

**Referencia de esta sesión:** [ICONIX Process (Sparx Systems EA User Guide)](https://sparxsystems.com/enterprise_architect_user_guide/17.1/modeling_domains/iconix_process.html)

Esta sesión no tiene código. Seguimos con ReservaU: hoy traducimos un caso de uso ya escrito (Sesión 3.1) y el modelo de dominio ya validado (Sesión 3.2) a un diagrama de robustez, con clases de frontera, control y entidad.

## Notación

Usamos texto plano, no un dibujo, con este formato:

```
Robustez: <nombre del caso de uso>

Actor: <nombre del actor>
Frontera: <nombre de la clase de frontera>
Control: <nombre de la clase de control>
Entidades: <lista de entidades del modelo de dominio que participan>

Conexiones (flujo principal):
<Actor> (actor) → <Frontera> (frontera)
<Frontera> (frontera) → <Control> (control)
<Control> (control) → <Entidad> (entidad): <qué le pide o qué método invoca>
<Control> (control) → <Frontera> (frontera): <qué le confirma o qué le muestra>

Conexiones (flujos alternos):
<Control> (control) → <lo que corresponda>: <qué pasa en ese flujo alterno>
```

Cada conexión debe respetar una de estas 4 reglas: actor solo con frontera, frontera solo con actor o control, control con frontera/entidad/otro control, entidad solo con control. Ninguna conexión directa entre frontera y entidad, ni entre actor y control o entidad.

## Sobre la lectura previa

El artículo defiende partes del proceso ICONIX aunque cuestiona el valor del diagrama de robustez en sí. Según el autor, ¿qué sí sigue siendo útil del proceso completo, más allá de ese diagrama puntual?

Sobre todo el modelo de dominio: el autor lo sigue usando mucho porque comunica la estructura general del sistema, incluso a personas no técnicas, y porque modelar el dominio desde el inicio da estructura antes de construir (por ejemplo, antes de decidir qué microservicios hacen falta). También rescata el modelado estático para mejorar el diseño orientado a objetos, los diagramas de secuencia en casos puntuales (APIs externas con interacciones complejas y sensibles al tiempo, como los callbacks de una pasarela de pagos) y los modelos de clases como herramienta para que un desarrollador senior guíe a los junior. Su punto es que se pueden tomar estas partes en un contexto ágil sin adoptar todo el método.

## Ejercicio 1: robustez de "Reservar una cancha"
Antes de que yo lo resuelva: ¿qué frontera, qué control y qué entidades necesitas, como mínimo, para cubrir el flujo principal completo de "Reservar una cancha" (Versión 2, Sesión 3.1)?

- **Frontera:** `PantallaDeReserva`, donde el estudiante elige cancha, fecha y horario, y donde ve la confirmación o el rechazo.
- **Control:** `ControladorDeReserva`, que verifica la disponibilidad y registra la reserva.
- **Entidades:** `Estudiante` (quien reserva), `Cancha` (para saber si el horario está libre) y `Reserva` (la que se crea y con la que se comprueba el solapamiento).

## Ejercicio 2: robustez de "Cancelar una reserva"
Antes de que yo lo resuelva: la decisión de si una cancelación se registra como cancelación regular o como no-show, ¿en qué clase del diagrama debería vivir: en la frontera, en el control, o en la entidad `Reserva`?

En la entidad `Reserva`, dentro de `Reserva.cancelar(hora_actual)`. Es una regla de negocio de la reserva (depende de su hora de inicio), así que el control solo invoca `cancelar(hora_actual)` y la frontera solo muestra el resultado; si la decisión viviera en el control o en la frontera, el modelo de dominio quedaría anémico.

## Ejercicio 3: robustez de la reserva con prioridad

Construye el diagrama de robustez completo del caso de uso "Reservar con prioridad de equipo oficial", el que documentaste en la Sesión 3.1. Usa el modelo de dominio completo de la Sesión 3.2 (`Cancha`, `Reserva`, `Estudiante`, `EquipoOficial`).

```
Robustez: Reservar con prioridad de equipo oficial

Actor: Capitán de equipo oficial
Frontera: PantallaDeReserva
Control: ControladorDeReservaConPrioridad
Entidades: EquipoOficial, Cancha, Reserva, Estudiante

Conexiones (flujo principal):
1. Capitán (actor) → PantallaDeReserva (frontera): elige cancha, fecha y horario antes de las 6pm
2. PantallaDeReserva (frontera) → ControladorDeReservaConPrioridad (control): solicitarReserva(equipo, cancha, hora)
3. ControladorDeReservaConPrioridad (control) → EquipoOficial (entidad): tiene_prioridad(hora)
4. ControladorDeReservaConPrioridad (control) → Cancha (entidad): consulta si el horario está libre (reservas existentes de la cancha)
5. ControladorDeReservaConPrioridad (control) → Reserva (entidad): crea la reserva a nombre del equipo oficial
6. ControladorDeReservaConPrioridad (control) → PantallaDeReserva (frontera): confirma la reserva
7. PantallaDeReserva (frontera) → Capitán (actor): muestra la confirmación

Conexiones (al menos un flujo alterno):
3a. Conflicto con una reserva individual existente:
    ControladorDeReservaConPrioridad (control) → Reserva (entidad): se_solapa_con(nueva) sobre la reserva del Estudiante → True
    ControladorDeReservaConPrioridad (control) → EquipoOficial (entidad): tiene_prioridad(hora) → True
    ControladorDeReservaConPrioridad (control) → Reserva (entidad): cancela la reserva del Estudiante por prioridad (sin no-show)
    ControladorDeReservaConPrioridad (control) → Estudiante (entidad): obtiene sus datos para avisarle la cancelación
    ControladorDeReservaConPrioridad (control) → Reserva (entidad): crea la reserva del equipo oficial
    ControladorDeReservaConPrioridad (control) → PantallaDeReserva (frontera): confirma la reserva al capitán
3b. Conflicto entre dos equipos oficiales:
    ControladorDeReservaConPrioridad (control) → Reserva (entidad): se_solapa_con(nueva) sobre la reserva de otro EquipoOficial → True
    ControladorDeReservaConPrioridad (control) → PantallaDeReserva (frontera): rechaza la solicitud y muestra horarios cercanos
```

Necesitas cubrir al menos uno de los flujos alternos de tu caso de uso original (conflicto con una reserva individual existente, o conflicto entre dos equipos oficiales).

### Checklist final

- [x] Cada conexión respeta una de las 4 reglas: actor solo con frontera, frontera solo con actor o control, control con frontera/entidad/otro control, entidad solo con control.
- [x] Ninguna conexión directa entre frontera y entidad.
- [x] Las entidades del diagrama son las mismas de tu modelo de dominio de la Sesión 3.2, sin entidades nuevas.
- [x] La regla de negocio de prioridad se resuelve invocando `EquipoOficial.tiene_prioridad(hora)`, no reimplementándola dentro del control.
- [x] Al menos un flujo alterno de tu caso de uso original queda representado.

## Antes de la próxima sesión

Mira el diagrama de robustez que acabas de construir. Si tuvieras que mostrar, paso a paso, el orden exacto en que un mensaje viaja de una clase a otra, ¿qué información de tu diagrama de hoy ya no te alcanzaría para mostrarla?

El diagrama de robustez muestra *quién* se conecta con *quién*, pero no el orden temporal exacto de los mensajes, cuáles son llamadas y cuáles son respuestas, qué parámetros y valores de retorno viajan, ni en qué punto exacto se bifurca un flujo alterno. Para eso hace falta un diagrama de secuencia, con lifelines, mensajes numerados y recuadros `alt`.
