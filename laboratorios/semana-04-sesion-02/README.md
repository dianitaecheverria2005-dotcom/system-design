# Semana 4, Sesión 2: Diagramas UML de Comportamiento: Secuencia, Actividad y Máquina de Estados

> Objetivo de la sesión: elegir el diagrama UML de comportamiento adecuado (secuencia, actividad o máquina de estados) según lo que se necesite comunicar de un caso de uso del sistema propio.

**Lectura previa de esta sesión:** [Undervaluation of UML Diagrams and an Introduction to Sequence Diagrams (Medium)](https://medium.com/@nandinigupta_productmgt/undervaluation-of-uml-diagrams-and-an-introduction-to-sequence-diagrams-with-functional-example-4259bf498e66)

**Referencia de esta sesión:** [Choosing the Right UML Diagram: State, Sequence, or Activity Diagrams (Visual Paradigm)](https://guides.visual-paradigm.com/choosing-the-right-uml-diagram-state-diagrams-sequence-diagrams-or-activity-diagrams/)

Esta sesión no tiene código. Seguimos con ReservaU: hoy tomamos las clases del diagrama de robustez de la sesión pasada y las miramos con tres diagramas distintos, cada uno pensado para responder una pregunta diferente.

## Notación

**Diagrama de secuencia** (texto plano):

```
Secuencia: <nombre del caso de uso>

Lifelines: <objeto> : <tipo (Actor/Frontera/Control/Entidad)>, ...

1. <objeto emisor> → <objeto receptor>: <mensaje>
2. <objeto receptor> -->> <objeto emisor>: <respuesta>
...

alt <condición del flujo alterno>
    N.a.1 <objeto> → <objeto>: <mensaje>
end
```

`→` es un mensaje síncrono (una llamada). `-->>` es una respuesta. `alt` encierra un flujo alterno.

**Diagrama de actividad** (texto plano):

```
Actividad: <nombre del proceso>

(●) inicio
[<acción>]
<¿condición?>
  --sí--> [<acción>] --> (◉) fin
  --no--> [<acción>] --> (◉) fin
```

**Máquina de estados** (texto plano):

```
Máquina de estados: <entidad>

(●) inicio → [<estado inicial>]
[<estado>] --<evento>() [<guarda>]--> [<estado>]
[<estado>] → (◉) fin
```

## Sobre la lectura previa

El artículo argumenta que los diagramas UML están subvalorados, y que un diagrama de secuencia sirve a audiencias distintas de quien programa. Según el artículo, ¿a qué otro rol, además de quien programa, le sirve un diagrama de secuencia, y para qué lo usa?

Al personal de negocio y a los analistas de negocio: el personal de negocio lo usa para mostrar cómo interactúan los objetos del negocio, y los analistas lo usan para refinar los casos de uso y convertirlos en requerimientos más formales.

## Ejercicio 1: secuencia de "Reservar una cancha"
Antes de que yo lo resuelva: en tu diagrama de robustez de la sesión pasada, ¿el control llama primero a `Cancha`/`Reserva`, o llama primero a la frontera para confirmar algo con el estudiante?

Primero a las entidades (`Cancha`/`Reserva`) para verificar la disponibilidad del horario. Solo cuando ya tiene el resultado (reserva registrada o rechazada) le responde a la frontera para que se lo muestre al estudiante.

## Ejercicio 2: actividad del mismo flujo
Antes de que yo lo resuelva: si tuvieras que explicarle este flujo a alguien que no conoce ninguna de tus clases, ¿usarías el diagrama de secuencia del Ejercicio 1 o preferirías otro tipo de diagrama? ¿Por qué?

Preferiría un diagrama de actividad. El de secuencia está organizado alrededor de las clases y los mensajes entre ellas, que esa persona no conoce; el de actividad muestra el flujo como pasos y decisiones ("¿el horario está libre? sí/no"), que se entiende sin saber nada del diseño interno.

## Ejercicio 3: secuencia y máquina de estados de "Cancelar una reserva"

### Parte A: diagrama de secuencia

Construye el diagrama de secuencia completo de "Cancelar una reserva" (Sesión 3.1), reutilizando las clases del diagrama de robustez que construiste en la Sesión 4.1 (Ejercicio 2). Incluye el flujo alterno de no-show.

```
Secuencia: Cancelar una reserva

Lifelines: Estudiante : Actor, PantallaDeCancelacion : Frontera,
           ControladorDeCancelacion : Control, Reserva : Entidad

1. Estudiante → PantallaDeCancelacion: cancelarReserva(id_reserva)
2. PantallaDeCancelacion → ControladorDeCancelacion: cancelar(id_reserva, hora_actual)
3. ControladorDeCancelacion → Reserva: cancelar(hora_actual)
4. Reserva -->> ControladorDeCancelacion: estado = Cancelada
5. ControladorDeCancelacion -->> PantallaDeCancelacion: cancelación regular registrada
6. PantallaDeCancelacion -->> Estudiante: "Tu reserva fue cancelada"

alt faltan menos de 2 horas para el inicio (no-show)
    3.a.1 ControladorDeCancelacion → Reserva: cancelar(hora_actual)
    3.a.2 Reserva -->> ControladorDeCancelacion: estado = NoShow
    3.a.3 ControladorDeCancelacion -->> PantallaDeCancelacion: cancelación registrada como no-show
    3.a.4 PantallaDeCancelacion -->> Estudiante: "Cancelaste con menos de 2 horas: queda registrado como no-show"
end
```

### Parte B: máquina de estados de `Reserva`

Construye la máquina de estados completa de `Reserva`, a partir de lo que ya sabes de `Reserva.cancelar(hora_actual)` (Sesión 3.2) y del atributo `estado` de la entidad.

```
Máquina de estados: Reserva

(●) inicio → [Activa]
[Activa] --cancelar() [faltan 2 horas o más para el inicio]--> [Cancelada]
[Activa] --cancelar() [faltan menos de 2 horas para el inicio]--> [NoShow]
[Activa] --completar() [llegó la hora de fin sin cancelación]--> [Completada]
[Cancelada] → (◉) fin
[NoShow] → (◉) fin
[Completada] → (◉) fin
```

Completa las guardas y los estados que faltan. Necesitas cubrir, como mínimo, los tres destinos posibles de una reserva activa: cancelación regular, no-show, y el caso en que la reserva simplemente se completa sin que nadie la cancele.

### Checklist final

- [x] El diagrama de secuencia usa las mismas clases del diagrama de robustez de la Sesión 4.1, sin clases nuevas.
- [x] El flujo alterno de no-show aparece en el diagrama de secuencia dentro de un recuadro `alt`.
- [x] La máquina de estados distingue `Cancelada` de `NoShow` con la misma guarda (faltan menos de 2 horas) que ya usa `Reserva.cancelar(hora_actual)`, sin inventar una condición nueva.
- [x] La máquina de estados incluye un estado para cuando la reserva se completa sin cancelación.

## Antes de la próxima sesión

En tu diagrama de robustez o de secuencia de esta semana, ¿qué parte del control tendrías que cambiar si mañana ReservaU agrega un tercer tipo de reserva, además de la regular y la de prioridad?

La parte del control que decide, con condicionales, qué reglas aplicar según el tipo de reserva (si es regular o de prioridad: verificar disponibilidad, invocar `tiene_prioridad`, desplazar o no a otra reserva). Con un tercer tipo habría que agregar otra rama a ese if/else dentro del control, y probablemente también a la cancelación. Eso indica que esa decisión debería salir del control a objetos intercambiables (una clase por tipo de reserva), para agregar tipos sin modificar el control.
