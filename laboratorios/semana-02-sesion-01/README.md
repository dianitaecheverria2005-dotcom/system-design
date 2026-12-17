# Semana 2, Sesión 1: Fundamentos de Diseño Orientado a Objetos

> Objetivo de la sesión: aplicar composición sobre herencia al refactorizar una jerarquía de clases rígida, distinguiendo cuándo cada principio de POO resuelve o crea problemas de diseño.

**Lectura previa de esta sesión:** [Why Composition over Inheritance (Medium)](https://medium.com/booleanbhushan/why-composition-over-inheritance-bbc845340dfe)

**Referencia de esta sesión:** [Object-Oriented Programming Concepts (Oracle Java Tutorials)](https://docs.oracle.com/javase/tutorial/java/concepts/index.html)

## Antes de empezar

Entra a esta carpeta y corre el archivo de partida:

```
cd laboratorios/semana-02-sesion-01
python patos_roto.py
```

Mira el resultado con atención, en especial la última línea. Con eso arrancamos la discusión de hoy.

## Respuesta sobre la lectura

Antes de que yo abra la discusión: en una frase, ¿cuál es el problema que el artículo le atribuye a extender una clase por herencia, más allá de "la herencia es mala"?

**Respuesta:** la herencia acopla fuertemente a la subclase con la implementación de su clase padre: la subclase recibe todo el comportamiento del padre aunque no le aplique, y cualquier cambio en el padre se propaga (y puede romper) a todas las subclases, por lo que la jerarquía se vuelve rígida y difícil de modificar.

## Ejercicio 1: refactorizar el vuelo con composición
Voy a resolver este ejercicio en vivo, sobre `patos_roto.py`. Antes de que muestre cada paso, anota tu respuesta.

**Respuesta 1:** si `PatoDeGoma` hereda `volar()` de `Pato` tal como está en `patos_roto.py`, ¿qué imprime `PatoDeGoma().volar()`? Corre el archivo si no estás seguro.

**Respuesta:** con la herencia original, `PatoDeGoma` hereda el `volar()` de `Pato`, así que imprime el mismo mensaje de vuelo que un pato real ("Volando con alas"): un pato de goma "vuela", lo cual es incorrecto.

**Respuesta 2:** para que un pato de goma no pueda "volar" de verdad, ¿moverías el método `volar()` a otro lugar? ¿A dónde, y por qué ahí?

**Respuesta:** sí. Lo sacaría de `Pato` a una clase separada de comportamiento (`ComportamientoVuelo`) con implementaciones como `VuelaConAlas` y `NoVuela`. Así cada tipo de pato decide qué comportamiento recibe, en lugar de heredar uno que no le corresponde, y el vuelo puede cambiar sin tocar la jerarquía de patos.

**Lo que construyo en vivo:** extraigo el comportamiento de vuelo a una clase separada (`ComportamientoVolar`, con una versión `VuelaConAlas` y una `NoVuela`), y `Pato` deja de heredar `volar()` para en cambio recibir un objeto de comportamiento en el constructor y delegarle la llamada. Después de esto, anota en tus propias palabras: ¿qué cambió entre "heredar un comportamiento" y "componer un comportamiento"?

**Respuesta:** al heredar, el comportamiento viene fijo desde la clase padre y todas las subclases lo reciben quieran o no. Al componer, el pato *tiene* un objeto de comportamiento que recibe en el constructor y le delega la llamada: el comportamiento se elige por objeto, se puede combinar y cambiar sin modificar `Pato`, y agregar un comportamiento nuevo es solo crear otra clase.

## Ejercicio 2: agregar un caso nuevo sin romper nada
Seguimos sobre el mismo código. Ahora aplico el mismo patrón al método `graznar()`, y agrego un tercer tipo de pato, `PatoSeñuelo`, que no vuela ni grazna de verdad.

**Respuesta 1:** antes de que lo agregue, ¿tienes que modificar `Pato`, `PatoSalvaje` o `PatoDeGoma` para que `PatoSeñuelo` exista? ¿Por qué sí o por qué no?

**Respuesta:** no. `Pato` ya recibe sus comportamientos por el constructor, así que basta con crear un comportamiento nuevo de graznido (por ejemplo `Silencioso`) y una clase `PatoSeñuelo` que le pase `NoVuela()` y `Silencioso()`. Las clases existentes quedan intactas: el diseño está abierto a extensión y cerrado a modificación.

**Respuesta 2:** ¿qué le pasaría a este mismo ejercicio si `Pato` siguiera usando herencia pura (sin composición) para el vuelo y el graznido, en vez del diseño que armamos en el Ejercicio 1?

**Respuesta:** tendríamos que sobrescribir `volar()` y `graznar()` en `PatoSeñuelo` (y en cada pato que no vuele o no grazne), duplicando código "vacío" en varias subclases. Cada nuevo tipo de pato obligaría a revisar qué hereda de `Pato` y a anular lo que no aplica, y un cambio en `Pato` podría romper a todos. La jerarquía crecería con combinaciones de clases en lugar de combinar objetos.

## Ejercicio 3: vehículos
Ahora te toca a ti aplicar el mismo patrón a un dominio distinto: `vehiculo_ejercicio3.py` tiene una jerarquía de vehículos con 5 TODOs. Los primeros cuatro siguen exactamente el patrón que viste en los patos. El quinto te pide diseñar tu propia clase de comportamiento desde cero.

1. Completa los TODOs 1 a 4 en `vehiculo_ejercicio3.py`.
2. Corre las pruebas:
   ```
   pytest test_vehiculo.py
   ```
3. Cuando los 3 tests pasen, resuelve el TODO 5: agrega `Avion`, que se mueve de una forma que ni `Auto` ni `Bote` usan. No hay test automático para este TODO porque el nombre de tu clase de comportamiento lo eliges tú; en la puesta en común comparamos soluciones.
4. Antes de dar por terminado el ejercicio, revisa: ¿tocaste una sola línea de `Vehiculo`, `Auto` o `Bote` para que `Avion` funcione? Si sí, tu diseño todavía depende de herencia en algún punto donde debería depender de composición.

**Respuesta:** no. Para `Avion` solo se agregó un comportamiento nuevo, `VolarPorElAire(ComportamientoMover)`, y la clase `Avion(Vehiculo)` que lo pasa a `super().__init__(...)`. `ComportamientoMover`, `ConducirPorCarretera`, `NavegarPorAgua`, `Vehiculo`, `Auto` y `Bote` no cambiaron.

## Antes de la próxima sesión

Pregunta: si tuvieras que levantar los requerimientos de un sistema nuevo hablando directamente con quien lo va a usar, ¿qué preguntarías primero: cómo se ve la pantalla, o qué problema tiene hoy sin el sistema?

**Respuesta:** primero qué problema tiene hoy sin el sistema. Entender el problema, quién lo sufre y cómo lo resuelve actualmente define los requerimientos reales; la pantalla es una solución que viene después y, si empiezo por ahí, corro el riesgo de diseñar algo bonito que no resuelve lo importante.
