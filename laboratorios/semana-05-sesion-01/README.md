# Semana 5, Sesión 1: Patrones de Diseño: Propósito, Categorías, Singleton y Factory Method

> Objetivo de la sesión: clasificar un patrón de diseño según su categoría (creacional, estructural, de comportamiento), y justificar cuándo Singleton o Factory Method resuelven un problema de creación de objetos sin introducir acoplamiento innecesario.

**Lectura previa de esta sesión:** [Singleton: The Anti-pattern! (Medium)](https://medium.com/@razu.dev/singleton-the-anti-pattern-18fb2bd102c2)

**Referencia de esta sesión:** [Singleton y Factory Method (Refactoring.Guru)](https://refactoring.guru/design-patterns/singleton)

## Antes de empezar

Entra a esta carpeta y corre las pruebas del archivo de partida:

```
cd laboratorios/semana-05-sesion-01
pytest test_configuracion_rota.py -v
```

Mira el resultado de cada prueba y el orden en que corrieron. Con eso arrancamos la discusión de hoy.

## Respuesta sobre la lectura

Antes de que se abra la discusión: en una frase, ¿qué problema genera una variable global disfrazada de Singleton específicamente en las pruebas automatizadas?

El estado compartido sobrevive de una prueba a otra, así que las pruebas dejan de ser independientes: el resultado de una depende del orden en que corrieron y de lo que otra prueba dejó modificado, y además es difícil reemplazar ese objeto por un doble de prueba.

## Ejercicio 1: Singleton disciplinado
Este ejercicio se resuelve en vivo, sobre `configuracion_rota.py`. Antes de que se muestre la solución, responde:

**Respuesta 1:** la primera prueba de `test_configuracion_rota.py` pasa; la segunda falla, aunque no menciona `modo_mantenimiento` en ningún momento. ¿Por qué?

Porque las dos pruebas comparten la misma instancia de `GestorDeConfiguracion`. La primera llama a `obtener_instancia()`, crea la instancia y pone `modo_mantenimiento = True`. La segunda vuelve a llamar a `obtener_instancia()`, que ya no crea nada nuevo sino que retorna la misma instancia con `modo_mantenimiento` todavía en `True`; por eso `reserva_permitida` retorna `False` y falla. El estado "se filtra" de una prueba a la otra por el orden de ejecución.

**Respuesta 2:** ¿agregar un método `GestorDeConfiguracion.reiniciar()` elimina el Singleton, o lo mantiene y solo agrega un punto de control?

Lo mantiene. En el código de producción sigue existiendo una sola instancia compartida que se obtiene con `obtener_instancia()`; `reiniciar()` solo agrega un punto de control explícito para volver a un estado limpio (por ejemplo, al inicio de cada prueba).

**Lo que se construye en vivo:** un método `reiniciar()` que borra `GestorDeConfiguracion._instancia`, llamado como primera línea de cada prueba. Después de esto, anota en tus propias palabras: ¿qué cambió entre "Singleton sin control" y "Singleton disciplinado"?

Sin control, la instancia vive para siempre y cualquier cambio que alguien le haga contamina a todos los que la usan después, incluidas otras pruebas. Disciplinado, el Singleton sigue garantizando una sola instancia, pero su ciclo de vida se controla explícitamente con `reiniciar()`: cada prueba arranca desde una configuración limpia y conocida, y ya no depende del orden en que se ejecutan.

## Ejercicio 2: Factory Method sobre la creación de reservas
Seguimos con `reservas_sin_fabrica.py`, donde dos funciones repiten el mismo `if isinstance(solicitante, EquipoOficial)` para decidir qué tipo de reserva crear.

**Respuesta 1:** antes de ver el refactor, ¿qué pasaría si ReservaU agrega un tercer tipo de reserva con el diseño actual de `reservas_sin_fabrica.py`?

Habría que agregar un nuevo `elif isinstance(...)` en cada función que crea reservas (`registrar_reserva_desde_formulario_web` y `registrar_reserva_desde_conserje`, y en cualquier otra que se agregue). La misma decisión está duplicada, así que es fácil olvidar actualizar una de ellas y que cada canal cree tipos de reserva distintos para el mismo solicitante.

**Respuesta 2:** ¿en qué archivo de `reservas_con_fabrica.py` esperas que viva la única decisión sobre qué clase crear?

En una sola función/creador dentro de `reservas_con_fabrica.py` (en mi versión, `elegir_creador_de_reserva(solicitante)`), que es el único lugar con el `isinstance`. Las funciones de registro solo le piden el creador y llaman a `crear_reserva(...)`, sin saber qué clase concreta se instancia.

## Ejercicio 3: Factory Method para notificaciones

Ahora te toca aplicar el mismo patrón a un problema distinto: `notificaciones_ejercicio3.py` decide cómo avisar de una reserva, con 5 TODOs. Los primeros cuatro siguen exactamente el patrón que viste en las reservas. El quinto te pide escribir tú la función que elige el creador correcto.

1. Completa los TODOs 1 a 4 en `notificaciones_ejercicio3.py`.
2. Corre las pruebas:
   ```
   pytest test_notificaciones_ejercicio3.py
   ```
3. Cuando los tests de `NotificadorCorreo`, `NotificadorSMS` y los dos creadores pasen, resuelve el TODO 5: `elegir_creador_de_notificador(solicitante)`, que retorna `CreadorDeNotificadorCorreo` para un `Estudiante` y `CreadorDeNotificadorSMS` para un `EquipoOficial`.
4. Antes de dar por terminado el ejercicio, revisa: ¿tocaste una sola línea de `NotificadorCorreo`, `NotificadorSMS`, `CreadorDeNotificadorCorreo` o `CreadorDeNotificadorSMS` para que `elegir_creador_de_notificador` funcione? Si sí, tu diseño todavía depende de un `if` disperso en vez de Factory Method.

**Respuesta:** no. `NotificadorCorreo`, `NotificadorSMS`, `CreadorDeNotificadorCorreo` y `CreadorDeNotificadorSMS` no cambiaron para resolver el TODO 5; el único `isinstance` del archivo está dentro de `elegir_creador_de_notificador`.

### Checklist final

- [x] `NotificadorCorreo.enviar` y `NotificadorSMS.enviar` retornan el string exacto que pide el comentario TODO.
- [x] `CreadorDeNotificadorCorreo.crear_notificador` y `CreadorDeNotificadorSMS.crear_notificador` retornan una instancia del notificador correcto.
- [x] `elegir_creador_de_notificador` retorna el creador correcto según el tipo de `solicitante`, sin un `isinstance` adicional en ninguna otra clase del archivo.
- [x] Los 6 tests de `test_notificaciones_ejercicio3.py` pasan.

## Antes de la próxima sesión

Imagina un constructor de `ReservaCompleja` con 8 parámetros, la mayoría opcionales (recurrencia, equipo prestado, notas, confirmación manual). Factory Method resuelve qué clase crear. ¿Qué problema distinto aparece cuando lo difícil no es elegir la clase, sino simplemente llamar al constructor sin equivocarse de parámetro?

El problema del "constructor telescópico": con 8 parámetros posicionales, muchos opcionales, es fácil pasarlos en el orden equivocado (por ejemplo, intercambiar las notas con el equipo prestado) sin que nada falle, y la llamada se vuelve ilegible y llena de `None`. Ya no es un problema de *qué* clase crear sino de *cómo* armar paso a paso un objeto complejo; eso lo resuelve un patrón como Builder.
