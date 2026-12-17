# Semana 12, Sesión 2: ReservaU con patrón Composite: jerarquía de espacios tras la expansión

> Objetivo de la sesión: representar la jerarquía de campus, edificios y espacios de ReservaU (espacio simple y espacio compuesto) con el patrón Composite, tratándolos de forma uniforme al buscar disponibilidad.

**Lectura previa de esta sesión:** [Composite Pattern: A Better Way to Build Tree Structures (Medium)](https://medium.com/@prabhavithreddy/composite-pattern-a-better-way-to-build-tree-structures-86c3d31e3f42)

**Referencia de esta sesión:** [Composite (Refactoring.Guru)](https://refactoring.guru/design-patterns/composite)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-12-sesion-02
```

`reservas.py` es el mismo de la sesión pasada: cada espacio y cada equipo que se reserva tiene su propio `CalendarioDeCancha`. No se modifica.

El Ejercicio 3 importa `Recurso` y `Reservable` de `inventario_ejercicio2.py`, así que necesita completo el Ejercicio 2.

## Respuesta sobre la lectura

Según el artículo, ¿qué problema resuelve el patrón Composite? ¿Qué tienen en común, en su ejemplo, el objeto simple y el compuesto?

Composite resuelve cómo trabajar con estructuras en forma de árbol (partes que contienen otras partes) sin que el código cliente tenga que distinguir si está frente a un objeto individual o a un grupo de objetos: se tratan de forma uniforme. En el ejemplo, el objeto simple (la hoja) y el compuesto implementan la misma interfaz común (el componente), con las mismas operaciones; la hoja hace el trabajo ella misma y el compuesto delega la operación en cada uno de sus hijos y combina los resultados.

## Respuesta sobre la pregunta de la sesión pasada

Con las salas de estudio en los pisos de la biblioteca y los proyectores en las salas, ¿cómo recorrerías el campus para saber qué hay libre el martes de 18 a 19? ¿Qué pasa con ese recorrido si mañana agregan un nivel más?

Lo recorrería como un árbol, de arriba hacia abajo: campus → edificios (complejo deportivo, biblioteca) → pisos → salas → proyectores, preguntando en cada espacio simple si está libre de 18 a 19 y juntando los resultados. Si lo escribo con un ciclo por nivel que pregunta el tipo de cada cosa, al agregar un nivel nuevo el recorrido deja de verlo (no entra a ese nivel) hasta que lo modifique y agregue otro ciclo. Con una interfaz común en la que cada grupo le pregunta a sus hijos, el nuevo nivel se recorre solo.

## Ejercicio 1: la jerarquía de espacios del campus

Este ejercicio se resuelve en vivo, sobre `espacios_ejercicio1.py`. Córrelo una vez antes de que empiece: la Parte A funciona, y la Parte B termina con `NotImplementedError`.

```
python3 espacios_ejercicio1.py
```

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** en el campus de la Parte A, la cancha-1 y la sala-102 están reservadas de 18 a 19. Hay 3 canchas y 3 salas. ¿Qué devuelve `buscar_libres_preguntando` para esa franja, y por qué?

Devuelve `['cancha-2', 'cancha-3']`: solo las canchas libres, ninguna sala. La búsqueda recorre un solo nivel debajo de cada edificio y solo agrega lo que es `Espacio`; en la biblioteca lo que encuentra son objetos `Piso`, no `Espacio`, así que los ignora y nunca entra a ver sus salas (sala-101 y sala-201 están libres pero no aparecen). Se escribió antes de que la biblioteca tuviera pisos.

**Respuesta 2:** con la Parte B resuelta, `biblioteca.libres(18, 19)` y `campus.libres(18, 19)` se llaman igual. ¿Qué devuelve cada una? ¿Qué habría que cambiar en `GrupoDeRecursos` para que la búsqueda vea un "Ala norte" dentro de un "Piso 3"?

`biblioteca.libres(18, 19)` devuelve `['sala-101', 'sala-201']` y `campus.libres(18, 19)` devuelve `['cancha-2', 'cancha-3', 'sala-101', 'sala-201']`. No habría que cambiar nada en `GrupoDeRecursos`: "Ala norte" sería otro `GrupoDeRecursos` agregado con `agregar` dentro del grupo "Piso 3", y como cada grupo le pide `libres` a sus hijos sin preguntar de qué clase son, la búsqueda llega a cualquier profundidad.

**Respuesta 3:** ¿cuál es la capacidad total de la biblioteca, y en qué momento deja de llamarse `capacidad_total` hacia abajo?

18 (sala-101 con 4, sala-102 con 6 y sala-201 con 8). La llamada deja de bajar cuando llega a un `EspacioSimple` (una hoja), que devuelve su propia capacidad sin llamar a nadie más; ahí termina la recursión.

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

## Ejercicio 2: espacios y equipos en el mismo árbol

`inventario_ejercicio2.py` pone en un solo árbol las canchas, las salas, los balones y los proyectores. Su comentario describe las cuatro operaciones que tiene que responder cualquier nodo: `buscar`, `contar`, `encontrar` y `rutas`.

1. Completa los `TODO` 1 a 4, la hoja y el compuesto de cada uno.
2. Corre el archivo y las pruebas:
   ```
   python3 inventario_ejercicio2.py
   pytest test_inventario_ejercicio2.py
   ```
3. Responde: `reservar_en` encuentra el recurso por su nombre y lo reserva, sin saber si es una cancha o un proyector, ni en qué nivel está. ¿Qué tuviste que cambiar en `Grupo` o en `Reservable` para que `test_un_tipo_nuevo_no_cambia_ningun_metodo` pasara con los casilleros?

Nada. El tipo es solo un dato de cada `Reservable` (un texto), y `Grupo` no pregunta tipos ni clases: delega en sus hijos. Un casillero es un `Reservable` más con tipo `"casillero"` dentro de un `Grupo` nuevo, y todas las operaciones funcionan sin modificar ningún método.

4. Responde: `agregar` está en `Grupo` y no en `Recurso`. ¿Qué ganas y qué pierdes con eso? Piensa en qué pasa si alguien llama `agregar` sobre un proyector.

Gano seguridad: una hoja no puede tener hijos, así que llamar `agregar` sobre un proyector falla de inmediato (`AttributeError`) en vez de aceptar un hijo que nunca se recorrería, y la interfaz de las hojas queda limpia. Pierdo uniformidad: el código cliente ya no puede tratar a todos los nodos igual para armar el árbol; para agregar tiene que saber que está frente a un `Grupo`. Es el clásico compromiso del Composite entre transparencia y seguridad.

## Ejercicio 3: la cancha que se divide en dos

`cancha_divisible_ejercicio3.py` describe en su comentario `CanchaDivisible`: una cancha que se reserva completa o por mitades. Esta vez no hay código de partida: escribes la clase.

1. Escribe `CanchaDivisible`.
2. Corre las pruebas:
   ```
   pytest test_cancha_divisible_ejercicio3.py
   ```
3. Responde: ¿`CanchaDivisible` es una hoja o un compuesto? ¿Qué tiene de cada uno?

Es las dos cosas a la vez, aunque se usa como un nodo más del árbol. Tiene de **hoja** que se reserva completa como una unidad (`reservar`) y que tiene tipo propio ("cancha"), sin necesidad de un calendario propio. Tiene de **compuesto** que contiene otros reservables, sus dos mitades, y delega en ellas: su disponibilidad depende de la de sus hijas, y `buscar`, `encontrar` y `rutas` bajan hacia las mitades.

4. Responde: ¿por qué `reservar` verifica las dos mitades antes de reservar la primera? ¿Qué regla de la Semana 11 es esa?

Porque si reservara la primera mitad y la segunda fallara (ocupada o por el límite de horas), quedaría media reserva: la cancha a medio ocupar y un estado inconsistente. Verificando las dos antes, o se reservan las dos o ninguna. Es la regla del agregado de la Semana 11: cada operación deja el agregado cumpliendo sus invariantes, y una operación rechazada no cambia nada (todo o nada).

5. Responde: si alguien hace `biblioteca.agregar(campus)`, el campus queda adentro de uno de sus propios hijos. ¿Qué pasa la próxima vez que alguien llama `campus.buscar("sala", 18, 19)`? ¿Dónde pondrías la verificación para impedirlo, y qué tendría que saber hacer cada nodo?

Se crea un ciclo: `campus.buscar` baja a la biblioteca, que le pregunta al campus, que vuelve a la biblioteca... La recursión nunca llega a una hoja y termina con un `RecursionError` (se excede la profundidad máxima). Pondría la verificación en `Grupo.agregar`: antes de agregar un hijo, comprobar que ese hijo no es el propio grupo ni lo contiene. Para eso cada nodo tendría que saber responder `contiene(nodo)`: una hoja devuelve `True` solo si es ella misma, y un grupo si es él mismo o si alguno de sus hijos lo contiene.

### Checklist final

- [x] Ninguna búsqueda pregunta de qué clase es un nodo.
- [x] Agregar un nivel, o un tipo de recurso nuevo, no cambia ningún método.
- [x] Cualquier nodo del árbol responde las mismas operaciones, y la recursión termina en las hojas.
- [x] Reservar la cancha completa no deja nunca media reserva.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Real-time communication at scale with Elixir at Discord (Discord Engineering, elixir-lang.org)](https://elixir-lang.org/blog/2020/10/08/real-time-communication-at-scale-with-elixir-at-discord/)

La semana pasada, el calendario avisaba a una lista de espera que vivía en la misma memoria. Ahora imagina 300 estudiantes con la app abierta en el calendario de la cancha-1 el día de inscripciones: cuando alguien reserva, los 300 tienen que ver la franja ocupada sin refrescar. ¿Quién tendría que avisar a esos 300 teléfonos, y por qué Observer, como lo escribimos, no alcanza?

Un servidor de tiempo real que mantenga una conexión abierta con cada teléfono (por ejemplo WebSockets o Server-Sent Events) y les empuje el cambio: cuando el calendario de la cancha-1 publica "ocupada", ese servidor reenvía el mensaje a los 300 suscritos a ese canal. Observer, como lo escribimos, no alcanza porque los observadores viven en la misma memoria y el mismo proceso que el calendario, y se les avisa con una llamada de método síncrona; los teléfonos están en otras máquinas, conectados a distintos servidores detrás de un balanceador, y pueden desconectarse. Hace falta un canal por red, un pub/sub entre servidores y avisar de forma asíncrona para que un teléfono lento no frene la reserva.
