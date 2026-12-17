# Semana 12, Sesión 1: ReservaU con patrón Observer: lista de espera de un espacio

> Objetivo de la sesión: diseñar la notificación a una lista de espera cuando un espacio reservado se cancela, usando el patrón Observer, y argumentar sus límites frente a alternativas.

**Lectura previa de esta sesión:** [A Case Against the Observer Pattern (Medium)](https://medium.com/@JamieScanlon/a-case-against-the-observer-pattern-dc1cbd80a6a1)

**Referencia de esta sesión:** [Observer (Refactoring.Guru)](https://refactoring.guru/design-patterns/observer)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-12-sesion-01
```

`reservas.py` trae el dominio de Reservas de la sesión pasada, ya resuelto (`FranjaHoraria`, `Reserva`, `CalendarioDeCancha`), con dos consultas nuevas: `esta_libre` y `franja_de`. `notificaciones.py` y `reloj.py` traen un notificador en memoria y un reloj simulado. Ninguno de los tres se modifica.

Los tres ejercicios se encadenan: el Ejercicio 2 importa `ListaDeEspera` de `espera_ejercicio1.py`, y el Ejercicio 3 importa `ObservadorDeReservas` de `eventos_ejercicio2.py`. Cada uno necesita completo el anterior.

## Respuesta sobre la lectura

Según el artículo, ¿qué problemas trae el patrón Observer cuando un sistema crece? Elige uno y di si ReservaU lo tendría con una lista de espera.

El autor menciona que, al crecer, las cadenas de observadores forman árboles grandes de dependencias difíciles de depurar (para rastrear un valor incorrecto hay que recorrer muchos objetos); que los ciclos de vida de observadores y observados se complican (alguien se destruye mientras sigue suscrito); y que el patrón da demasiada libertad, lo que facilita errores. Elijo el de depuración: ReservaU lo tendría solo en parte. Con una lista de espera y pocos observadores (lista, caché, auditoría) la cadena es corta y fácil de seguir; pero si los observadores empiezan a disparar otros eventos (la lista reserva, eso avisa a la caché, que avisa a otro...) sería difícil saber por qué cambió algo y en qué orden.

## Respuesta sobre la pregunta de la sesión pasada

Cuando ana cancela su reserva de las 18:00, beto, que la estaba esperando, no se entera hasta que vuelve a abrir la app y consulta. Si la app consultara sola cada 30 segundos, ¿cuántas consultas haría un día de inscripciones con 2000 estudiantes esperando? ¿Quién debería avisarle a beto?

Con un aviso cada 30 segundos son 2880 consultas por estudiante en un día; con 2000 estudiantes serían 5.760.000 consultas, casi todas inútiles. (En la simulación de la Parte A, solo durante la ventana hasta que ana cancela, son 185 consultas por estudiante, es decir 370.000 para 2000 estudiantes.) Debería avisarle el calendario, que es quien sabe en el momento exacto que la franja se liberó, notificando a quienes se suscribieron (la lista de espera).

## Ejercicio 1: la lista de espera

Este ejercicio se resuelve en vivo, sobre `espera_ejercicio1.py`. Córrelo una vez antes de que empiece: la Parte A funciona, y la Parte B termina con un error porque todavía no existe `suscribir`.

```
python3 espera_ejercicio1.py
```

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** en la Parte A, ana cancela en el segundo 5500. ¿En qué segundo se entera beto si su app consulta cada 30 segundos, y cuántas consultas hizo? ¿Y cada 300 segundos?

Cada 30 s, beto se entera en el segundo 5520, después de 185 consultas. Cada 300 s se entera en el segundo 5700, después de 20 consultas: consulta menos, pero se entera 200 segundos más tarde.

**Respuesta 2:** en la Parte B se cancelan dos reservas: la de carla (9 a 10) y la de ana (18 a 19). beto y dani esperan la de 18 a 19. ¿Cuántas veces llama el calendario a `al_liberarse`, y cuántos mensajes se envían?

Lo llama 2 veces, una por cada cancelación (la de carla de 9 a 10 y la de ana de 18 a 19). Se envía 1 solo mensaje, a beto ("Se libero cancha-1 el 2026-11-10 de 18 a 19"): nadie esperaba la franja de 9 a 10, y de la fila de 18 a 19 solo se saca al primero; dani sigue esperando.

**Respuesta 3:** si antes de la lista de espera se suscribe otro observador cuyo `al_liberarse` lanza `ValueError`, ¿qué pasa al cancelar la reserva de ana? ¿Queda cancelada? ¿Se entera beto?

La excepción del primer observador se propaga hasta quien llamó a `cancelar`, que recibe un `ValueError`. La reserva sí queda cancelada (el calendario cambia su estado antes de avisar, y la franja queda libre), pero el bucle se corta en el observador que falló, así que la lista de espera nunca recibe el aviso y beto no se entera. Lo comprobé: después del error, `esta_libre(18, 19)` es `True` y no se envió ningún mensaje. Un observador defectuoso afecta a los demás.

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

## Ejercicio 2: dos eventos y tres observadores

`eventos_ejercicio2.py` trae `CalendarioConEventos`, que avisa dos eventos ("ocupada" y "liberada"), y tres observadores: la lista de espera del Ejercicio 1, una caché de disponibilidad (la de la Semana 9, invalidada por el calendario) y un registro de auditoría. Su comentario describe qué hace cada uno.

1. Completa los cinco `TODO`.
2. Corre el archivo y las pruebas:
   ```
   python3 eventos_ejercicio2.py
   pytest test_eventos_ejercicio2.py
   ```
3. Completa la tabla: qué observadores tiene que tener cada evento en ReservaU, y por qué. Agrega los que creas que faltan.

| Evento | Observadores | Por qué cada uno |
|---|---|---|
| "ocupada" | `CacheDeDisponibilidad`, `RegistroDeAuditoria`, `ListaDeEsperaConPlazo` (Ejercicio 3) | La caché tiene que borrar la disponibilidad guardada de esa cancha y fecha, porque ya no es cierta. La auditoría registra quién ocupó qué y cuándo. La lista con plazo cierra la oferta activa si alguien reservó directamente esa franja. |
| "liberada" | `ListaDeEspera` (o `ListaDeEsperaConPlazo`), `CacheDeDisponibilidad`, `RegistroDeAuditoria`, `NotificadorDeMantenimiento` (falta) | La lista de espera le avisa (u ofrece la franja) al primero que espera esa franja. La caché se invalida porque ahora hay una hora libre más. La auditoría deja registro de la cancelación. Faltaría un observador que avise al equipo de mantenimiento o de operaciones cuando se libera una cancha. |

4. Responde: en el `main`, ¿cuántas veces recorrió la caché el calendario? Si la caché se suscribiera solo a "liberada", ¿qué mostraría `cache.libres(calendario)` después de que beto reserva?

La recorrió 3 veces (`Veces que se recorrio el calendario: 3`): al principio, después de cancelar (porque "liberada" la invalidó) y después de que beto reserva (porque "ocupada" la invalidó). Si solo estuviera suscrita a "liberada", después de que beto reserva no se invalidaría y mostraría el dato viejo, con las 18 como libre: `[7, 8, ..., 17, 18, 19, 20]`, aunque la franja ya está ocupada.

5. Responde: `CalendarioConEventos` no importa `CacheDeDisponibilidad` ni `RegistroDeAuditoria`. Si mañana hay que mandar un mensaje al chat del equipo de mantenimiento cada vez que se libera una cancha, ¿qué archivos cambias?

No cambio `CalendarioConEventos` ni ningún observador existente. Escribo una clase nueva que implemente `ObservadorDeReservas` con `al_liberarse` (por ejemplo `AvisoAMantenimiento`, en `eventos_ejercicio2.py` o en un archivo propio) y la suscribo a "liberada" donde se arma la aplicación (el `main`). Solo cambian el archivo de la clase nueva y el lugar donde se hacen las suscripciones.

## Ejercicio 3: la lista de espera con plazo

`ofertas_ejercicio3.py` describe en su comentario `ListaDeEsperaConPlazo`: la franja liberada se ofrece al primero de la fila, que tiene un plazo para aceptarla; si no acepta, pasa al siguiente. Esta vez no hay código de partida: escribes la clase.

1. Escribe `ListaDeEsperaConPlazo`.
2. Corre las pruebas:
   ```
   pytest test_ofertas_ejercicio3.py
   ```
3. Responde: `aceptar` reserva la franja con `calendario.reservar`, y eso avisa "ocupada" a todos los suscritos, incluida la propia lista. ¿Qué tuviste que cuidar para que quien acepta no reciba "ya no está disponible"?

Cerrar la oferta (borrarla de `self.ofertas`) antes de llamar a `calendario.reservar`. Así, cuando el calendario avisa "ocupada" y llega `al_ocuparse` a la propia lista, ya no hay ninguna oferta activa para esa franja y no se le envía el mensaje a quien aceptó. Si la reserva falla, la oferta se restaura.

4. Responde: el plazo vence aunque nadie haga nada, pero el calendario no avisa cuando pasa el tiempo: alguien tiene que llamar `revisar_vencidas`. ¿Quién lo hace en la app en producción, y qué tiene de parecido con la Parte A del Ejercicio 1?

Un proceso programado que corre cada minuto (un cron o un trabajador en segundo plano). Se parece a la Parte A en que es consulta periódica (polling): pregunta cada cierto tiempo si algo cambió, aunque casi siempre no haya nada que hacer, y la reacción llega con un retraso de hasta un intervalo (hasta un minuto). La diferencia es que lo hace un solo proceso del servidor, no cada uno de los 2000 estudiantes.

5. Compara las tres formas de avisarle a beto. La cola de mensajes es la de la Semana 10: el calendario publica "reserva cancelada" y la lista de espera la consume en otro proceso.

| Criterio | Consultar cada 30 s | Observer (este laboratorio) | Cola de mensajes |
|---|---|---|---|
| Cuánto tarda beto en enterarse | Hasta 30 s (en promedio la mitad del intervalo); en la simulación, 20 s | Inmediato, en la misma llamada a `cancelar` | Casi inmediato: lo que tarde el consumidor en leer el mensaje de la cola |
| Trabajo que hace el sistema mientras nada cambia | Mucho: cada estudiante consulta cada 30 s aunque no cambie nada | Ninguno | Casi ninguno: el consumidor espera mensajes |
| Qué sabe el calendario de quien espera | Nada: los clientes le preguntan a él | Tiene la lista de observadores suscritos (solo su interfaz) | Nada: solo publica el evento en la cola |
| Qué pasa si quien recibe el aviso falla | Nada grave: la próxima consulta vuelve a intentar | La excepción llega a quien canceló, corta el aviso a los demás observadores y el aviso se pierde | El mensaje no se confirma y vuelve a la cola para reintentarse; no afecta al calendario |
| ¿Funciona si la lista de espera corre en otro servidor? | Sí, por HTTP, con el costo de todas las consultas | No tal cual: las llamadas son en memoria, dentro del mismo proceso | Sí: es justamente para comunicar procesos distintos |

### Checklist final

- [x] El calendario avisa después de cambiar su estado, nunca antes, y una operación rechazada no avisa a nadie.
- [x] El calendario no importa ninguna clase de observador: solo conoce su interfaz.
- [x] Cada observador está suscrito solo a los eventos que usa.
- [x] Una oferta vencida, aceptada o perdida por una reserva directa queda cerrada, y la fila sigue con el siguiente.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Composite Pattern: A Better Way to Build Tree Structures (Medium)](https://medium.com/@prabhavithreddy/composite-pattern-a-better-way-to-build-tree-structures-86c3d31e3f42)

La universidad pide agregar a ReservaU las salas de estudio de la biblioteca y el préstamo de proyectores. Las canchas están en el complejo deportivo; las salas, en los pisos de la biblioteca; los proyectores, en las salas. Si quieres saber qué hay libre el martes de 18 a 19 en todo el campus de Cumbayá, ¿cómo recorrerías esa estructura? ¿Qué pasa con tu recorrido si mañana agregan un nivel más, por ejemplo "piso" dentro de "edificio"?

Recorrería la estructura como un árbol: campus → complejo deportivo (canchas) y biblioteca → pisos → salas → proyectores, preguntando en cada hoja si está libre de 18 a 19 y juntando los resultados. Si lo hago con bucles anidados que conocen cada tipo de nivel (`for complejo... for piso... for sala...`), al agregar un nivel nuevo (piso dentro de edificio) tendría que modificar el recorrido y agregar otro bucle. Para que no dependa de la profundidad, cada nodo (grupo u hoja) debería tener la misma interfaz, por ejemplo `libres(inicio, fin)`, y cada grupo simplemente le pregunta a sus hijos (patrón Composite).
