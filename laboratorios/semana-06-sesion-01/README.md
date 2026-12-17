# Semana 6, Sesión 1: ReservaU con patrón Strategy: políticas de prioridad y cancelación

> Objetivo de la sesión: aplicar el patrón Strategy a ReservaU para intercambiar políticas de prioridad o de cancelación sin modificar el código cliente.

**Lectura previa de esta sesión:** [Strategy Pattern: Because Your Giant if Statement Is Crying for Help (Medium)](https://ingelbrechtrobin.medium.com/strategy-pattern-because-your-giant-if-statement-is-crying-for-help-48e979d9a399)

**Referencia de esta sesión:** [Strategy (Refactoring.Guru)](https://refactoring.guru/design-patterns/strategy)

## Antes de empezar

Entra a esta carpeta y corre el ejemplo de partida:

```
cd laboratorios/semana-06-sesion-01
python3 prioridad_sin_strategy.py
```

Mira las 4 líneas de salida: la política de prioridad de 3 tipos de solicitante, todas decididas dentro del mismo método. Con eso arrancamos la discusión de hoy.

## Respuesta sobre la lectura

Antes de que se abra la discusión: según el artículo, ¿qué gana el código cuando cada rama de un if enorme se convierte en su propia clase, más allá de "queda más corto"?

Cada comportamiento queda aislado y con una sola responsabilidad: se puede probar por separado, agregar una estrategia nueva es crear una clase sin tocar las existentes (abierto/cerrado), el contexto se vuelve independiente de los detalles de cada rama y la estrategia se puede intercambiar en tiempo de ejecución.

## Ejercicio 1: Strategy para la política de prioridad
Este ejercicio se resuelve en vivo, sobre `prioridad_sin_strategy.py`. Antes de que se muestre el refactor, responde:

**Respuesta 1:** con el diseño actual de `Reserva.es_prioritaria`, ¿qué línea de código hay que tocar si ReservaU agrega una cuarta política de prioridad?

Hay que modificar el método `Reserva.es_prioritaria`: agregar un nuevo `elif isinstance(self.solicitante, NuevoTipo):` con su regla dentro de la cadena `if/elif/else`, es decir, editar el mismo método donde ya viven las otras tres políticas.

**Respuesta 2:** después del refactor con Strategy, ¿qué archivo o función esperas que sea el único lugar con un `isinstance`?

La función que elige la estrategia según el solicitante (en mi versión de `prioridad_con_strategy.py`, `elegir_politica_de_prioridad(solicitante)`). `Reserva.es_prioritaria` ya no pregunta por el tipo: solo delega en `self.politica_prioridad`.

## Ejercicio 2: Strategy para la política de cancelación
Seguimos con `cancelacion_sin_strategy.py`, donde `Reserva.cancelar` mezcla la regla de las 2 horas con un caso especial para el administrador.

**Respuesta 1:** antes de ver el refactor, ¿por qué un administrador que cancela por mantenimiento no debería generar un no-show?

Porque el no-show existe para registrar (y a futuro multar) a quien reservó y no usó la cancha sin avisar con tiempo. Cuando el administrador cancela por mantenimiento, la cancelación es una decisión operativa del complejo, no una falta del usuario; marcarla como no-show ensuciaría las estadísticas y podría penalizar a alguien que no tuvo culpa.

**Respuesta 2:** ¿qué gana `Reserva.cancelar` cuando pasa de tener el if/else adentro a delegar en `self.politica_cancelacion.resolver(...)`?

Deja de conocer las reglas concretas y de preguntar por el tipo de solicitante: solo delega y guarda el estado resultante. Se puede agregar o cambiar una política (por ejemplo, otra para eventos institucionales) sin tocar `Reserva`, y cada política se prueba por separado.

## Ejercicio 3: Strategy para la política de recordatorio

Ahora te toca aplicar el mismo patrón a una decisión distinta: `recordatorio_ejercicio3.py` decide con cuántas horas de anticipación se envía el recordatorio de una reserva, con 4 TODOs.

1. Completa los TODOs 1 y 2: `RecordatorioEstudiante.horas_de_anticipacion()` retorna 1, `RecordatorioEquipoOficial.horas_de_anticipacion()` retorna 3.
2. Resuelve el TODO 3: `elegir_politica_de_recordatorio(solicitante)`, que retorna `RecordatorioEstudiante` para un `Estudiante` y `RecordatorioEquipoOficial` para un `EquipoOficial` (usa `isinstance`, igual que en los dos ejercicios anteriores).
3. Resuelve el TODO 4: `calcular_hora_de_envio(hora_inicio, solicitante)`, que retorna `hora_inicio` menos las horas de anticipación de la política correcta.
4. Corre las pruebas:
   ```
   pytest test_recordatorio_ejercicio3.py
   ```
5. Antes de dar por terminado el ejercicio, revisa: ¿tocaste una sola línea de `RecordatorioEstudiante` o `RecordatorioEquipoOficial` para que `calcular_hora_de_envio` funcione? Si sí, tu diseño todavía depende de un `isinstance` disperso en vez de Strategy.

**Respuesta:** no. `RecordatorioEstudiante` y `RecordatorioEquipoOficial` solo retornan sus horas; `calcular_hora_de_envio` obtiene la política con `elegir_politica_de_recordatorio`, que es el único lugar con `isinstance`.

### Checklist final

- [x] `RecordatorioEstudiante.horas_de_anticipacion()` retorna 1 y `RecordatorioEquipoOficial.horas_de_anticipacion()` retorna 3.
- [x] `elegir_politica_de_recordatorio` retorna la política correcta según el tipo de `solicitante`, sin un `isinstance` adicional en ninguna otra función del archivo.
- [x] `calcular_hora_de_envio` usa `elegir_politica_de_recordatorio`, no un `isinstance` propio.
- [x] Los 6 tests de `test_recordatorio_ejercicio3.py` pasan.

## Antes de la próxima sesión

Hoy `Reserva` decide su propia prioridad y su propia cancelación con una política intercambiable, pero para completar una reserva, el código cliente todavía tiene que hablar por separado con el verificador de disponibilidad, el calendario de la cancha y el notificador. ¿Qué le pasa a ese código cliente si mañana tiene que hablar directamente con esos 3 subsistemas, cada uno con su propia forma de llamarse?

Queda acoplado a los tres: tiene que conocer la interfaz de cada uno, el orden correcto de las llamadas y cómo manejar sus errores. Esa lógica se repite en cada cliente que quiera reservar, y cualquier cambio en uno de los subsistemas obliga a modificar todos esos clientes. Haría falta una interfaz única y simple delante de ellos (un Facade).
