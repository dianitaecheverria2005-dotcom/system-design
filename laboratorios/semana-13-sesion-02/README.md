# Semana 13, Sesión 2: El feed de actividad de ReservaU: fan-out y ranking

> Objetivo de la sesión: elegir entre fan-out on write y fan-out on read para construir el feed de actividad de ReservaU (próximos partidos de equipos oficiales, espacios más reservados), justificando la decisión según el ratio de lectura/escritura y el tamaño de la audiencia.

**Lectura previa de esta sesión:** [Mastering News Feed System Design: A Comprehensive Deep Dive (Medium)](https://medium.com/@rafinutshaw/mastering-news-feed-system-design-a-comprehensive-deep-dive-bae6f57289be)

**Referencia de esta sesión:** [Design Twitter timeline/feed (system-design-primer, GitHub)](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/twitter/README.md)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-13-sesion-02
```

`actividad.py` trae las piezas comunes: `Publicacion`, un `Almacen` que cuenta escrituras y lecturas (para comparar estrategias), y `mas_recientes`. No se modifica.

El Ejercicio 2 importa las dos clases de `feed_ejercicio1.py`, así que necesita completo el Ejercicio 1. Corre cada archivo de prueba por separado.

## Respuesta sobre la lectura

Según el artículo, ¿qué es fan-out on write y qué es fan-out on read? ¿Qué problema tiene cada uno, y qué proponen para las cuentas con muchísimos seguidores?

Fan-out on write (push) arma el feed al publicar: copia la publicación a la lista del feed de cada seguidor, así leer es muy rápido (una sola lectura). Su problema es la amplificación de escrituras: una cuenta con millones de seguidores genera millones de escrituras por publicación, lentas y muchas inútiles (para usuarios que ni abren la app). Fan-out on read (pull) guarda la publicación una vez y arma el feed al leer, consultando a cada autor que se sigue; publicar es barato, pero leer es lento y costoso (muchas consultas y mezcla en cada apertura). Para las cuentas con muchísimos seguidores proponen un híbrido: push para las cuentas normales y pull solo para las celebridades, cuyas publicaciones se mezclan al momento de leer.

## Respuesta sobre la pregunta de la sesión pasada

El equipo de fútbol de un curso lo siguen 10 personas; la final del campeonato, 8000. Si cada publicación se copia a la lista de cada seguidor, ¿cuántas escrituras cuesta cada caso? ¿Se te ocurre otra forma?

El equipo del curso cuesta 10 escrituras por publicación y la final 8000 escrituras por publicación. Otra forma es guardar la publicación una sola vez, en la lista del autor, y armar el feed al leerlo (fan-out on read), o combinar: copiar para los autores con pocos seguidores y leer al momento los muy seguidos.

## Ejercicio 1: el feed, de dos formas

Este ejercicio se resuelve en vivo, sobre `feed_ejercicio1.py`. Córrelo una vez antes de que empiece: termina con `NotImplementedError`.

```
python3 feed_ejercicio1.py
```

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** con fan-out on write, ¿cuántas escrituras cuesta la publicación del equipo de arquitectura (10 seguidores)? ¿Y la de la final (8000)? ¿Cuántas lecturas cuesta que ana, que sigue a 300 equipos, abra su feed?

La del equipo de arquitectura cuesta 10 escrituras y la de la final 8000 (8010 acumuladas). Que ana abra su feed cuesta 1 sola lectura (su lista `feed:ana`).

**Respuesta 2:** las mismas tres preguntas con fan-out on read.

La del equipo de arquitectura cuesta 1 escritura y la de la final también 1 (2 acumuladas). Pero que ana abra su feed cuesta 300 lecturas, una por cada equipo que sigue.

**Respuesta 3:** con fan-out on write, beto empieza a seguir a un equipo hoy. ¿Ve en su feed lo que ese equipo publicó ayer? ¿Y con fan-out on read?

Con fan-out on write no: lo de ayer se copió solo a los feeds de quienes lo seguían en ese momento; beto solo verá lo que el equipo publique de hoy en adelante (a menos que se haga un relleno al seguir). Con fan-out on read sí: al abrir su feed se lee la lista del autor completa, incluidas las publicaciones de ayer.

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

## Ejercicio 2: el feed híbrido

`hibrido_ejercicio2.py` trae `FeedHibrido`: los autores con más de `umbral` seguidores se leen al abrir el feed, y los demás se copian al publicar. Su comentario describe la regla.

1. Completa los tres `TODO`.
2. Corre el archivo y las pruebas (el archivo tarda unos segundos: simula un día completo):
   ```
   python3 hibrido_ejercicio2.py
   pytest test_hibrido_ejercicio2.py
   ```
3. Completa la tabla con lo que imprime el `main` para un día de inscripciones:

| Estrategia | Escrituras en el día | Lecturas en el día |
|---|---|---|
| Fan-out on write | 760.000 | 80.000 |
| Fan-out on read | 1.205 | 2.480.000 |
| Híbrido | 720.005 | 160.000 |

4. Responde: en ese día, ¿cuántas veces se lee cada feed por cada publicación? Con ese ratio de lectura a escritura, ¿qué estrategia elegirías para ReservaU, y por qué no es la que hace menos escrituras?

En el día se publican 1205 veces (1200 entrenamientos y 5 avisos de la final) y los feeds se abren 80.000 veces: unas 66 aperturas de feed por cada publicación. Con tanta más lectura que escritura conviene que leer sea barato. Elegiría el híbrido: cada apertura cuesta solo 2 lecturas (su feed y la final) en vez de 31 con fan-out on read, y evita las 8000 escrituras de golpe por cada aviso de la final (40.000 escrituras menos que fan-out on write). La que hace menos escrituras es fan-out on read (1205), pero las paga con 2.480.000 lecturas, la operación que más se repite y la que el estudiante espera al abrir la app; minimizar escrituras no es el objetivo cuando cada publicación se lee 66 veces.

5. Responde: el `umbral` es 1000. Un equipo con 999 seguidores consigue uno más. ¿Qué pasa con sus publicaciones viejas y con las nuevas? ¿Qué umbral elegirías, y con qué dato?

Al pasar a 1001 seguidores se vuelve masivo: sus publicaciones nuevas ya no se copian, se guardan una vez en `autor:<equipo>` y se leen al abrir el feed. Las viejas se quedan donde estaban, copiadas en los feeds de sus 999 seguidores anteriores; el seguidor número 1000 no las ve (nunca se le copiaron y no están en la lista del autor). Y si el equipo bajara de nuevo de 1000, sus publicaciones de la etapa masiva dejarían de leerse y desaparecerían de los feeds; además, cerca del umbral podría cambiar de estrategia una y otra vez. Elegiría el umbral con la distribución de seguidores por autor y con cuántas escrituras por publicación se pueden hacer sin que publicar se vuelva lento: que casi todos los equipos (en la simulación, unos 600 seguidores cada uno) queden por debajo y solo los eventos de todo el campus queden por encima, por ejemplo entre 1000 y 2000, con un margen (histéresis) para no cambiar de estrategia por un seguidor más o menos.

## Ejercicio 3: el orden del feed

`ranking_ejercicio3.py` describe en su comentario `OrdenadorDeFeed`: un puntaje que combina interacciones, si el equipo es tuyo y cuánto tiempo pasó, una regla para no mostrar tres seguidas del mismo autor, y los espacios más reservados de la semana. Esta vez no hay código de partida: escribes la clase.

1. Escribe `OrdenadorDeFeed`.
2. Corre las pruebas:
   ```
   pytest test_ranking_ejercicio3.py
   ```
3. Responde: el puntaje se calcula al leer el feed, no al publicar. ¿Por qué no se puede guardar una sola vez con la publicación? ¿Qué parte de él sí se podría guardar?

Porque depende de cosas que cambian después de publicar y de quién lo lee: de `ahora` (el puntaje baja con cada hora que pasa), del estudiante (multiplica por 3 si el equipo es suyo, distinto para cada lector) y de las interacciones, que siguen creciendo. Lo que sí se podría guardar con la publicación es la parte que no depende del lector ni del reloj: el conteo de interacciones (o directamente `interacciones + 1`), actualizado cada vez que alguien confirma o comenta, y el momento de publicación.

4. Responde: un equipo descubre que si sus jugadores confirman y desconfirman asistencia muchas veces, su publicación sube en el feed de todo el campus. ¿Qué cambiarías en el puntaje?

Contaría personas distintas y no eventos: `interacciones` sería el número de estudiantes que tienen la asistencia confirmada (o que comentaron) en ese momento, así confirmar y desconfirmar cien veces sigue valiendo 1, y desconfirmar resta. Además podría limitar cuánto pesa (por ejemplo, usar un logaritmo de las interacciones) y no contar las de los propios jugadores del equipo en el feed de quienes no son del equipo.

5. Diseña el feed de ReservaU: qué estrategia de fan-out usa cada tipo de autor (equipos de un curso, equipos oficiales, la final del campeonato, los espacios), dónde se calcula el ranking, y qué número de la tabla del Ejercicio 2 justifica cada decisión.

- **Equipos de un curso** (decenas de seguidores, publican seguido): fan-out on write. Copiar cuesta pocas escrituras (10 para el equipo de arquitectura) y deja la lectura en 1; con 66 aperturas por publicación, leer barato es lo que más importa.
- **Equipos oficiales** (cientos de seguidores, como los de la simulación con unos 600): también fan-out on write mientras estén bajo el umbral; el híbrido, que los copia, mantiene las lecturas en 160.000 en lugar de 2.480.000 con fan-out on read.
- **La final del campeonato** (8000 seguidores): fan-out on read (autor masivo). Copiarla cuesta 8000 escrituras por aviso, mientras que con el híbrido cuesta 1 escritura y solo una lectura más por apertura; es justo la diferencia de 760.000 a 720.005 escrituras.
- **Los espacios** ("se liberó la cancha-1", espacios más reservados): los sigue mucha gente y cambian seguido, así que también se leen al abrir el feed (fan-out on read) o se calcula `espacios_mas_reservados` una vez cada cierto tiempo y se guarda en caché, en vez de copiarlo a 8000 feeds.
- **El ranking** se calcula al leer (`OrdenadorDeFeed.ordenar` sobre las publicaciones ya juntadas), porque depende de quién lee y de la hora; las interacciones se guardan con cada publicación y se actualizan al confirmar.

### Checklist final

- [x] Cada estrategia cuenta sus escrituras y lecturas como dice su comentario.
- [x] El feed híbrido copia solo a los autores que no son masivos, y junta los masivos al leer.
- [x] El orden del feed se puede explicar en una oración.
- [x] Ninguna operación cambia la lista que recibe.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Is the Red-Green-Refactor Cycle of Test-Driven Development Good? (News UK Technology, Medium)](https://medium.com/news-uk-technology/is-the-red-green-refactor-cycle-of-test-driven-development-good-9e2b1b52d721)

En los laboratorios de las últimas semanas, las pruebas ya estaban escritas cuando abrías el archivo, y tu trabajo era hacerlas pasar. ¿Cambió eso la forma en que escribiste el código? ¿Escribirías las pruebas antes en tu sistema propio, o te parece una pérdida de tiempo?

Sí cambió: con las pruebas escritas sabía exactamente qué tenía que cumplir el código (nombres, mensajes de error, orden de las verificaciones, casos borde como empates o listas vacías) antes de escribir una línea, y avanzaba de prueba en prueba sabiendo cuándo terminaba. También me obligó a escribir código fácil de probar (con reloj simulado, repositorios en memoria). En mi sistema propio sí escribiría las pruebas antes, al menos para las reglas de negocio importantes y los casos borde: no me parece una pérdida de tiempo porque evita errores que después cuestan más, y las pruebas sirven como documentación de lo que el sistema debe hacer. Para partes muy exploratorias (por ejemplo la interfaz) las escribiría después.
