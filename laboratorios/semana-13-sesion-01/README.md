# Semana 13, Sesión 1: ReservaU en tiempo real: calendario de disponibilidad con WebSockets y pub/sub

> Objetivo de la sesión: diseñar la actualización en tiempo real del calendario de disponibilidad de ReservaU con WebSockets, y aplicar el patrón publicador-suscriptor para distribuir cambios de estado entre todos los usuarios que ven el mismo espacio.

**Lectura previa de esta sesión:** [Real-time communication at scale with Elixir at Discord (Discord Engineering, elixir-lang.org)](https://elixir-lang.org/blog/2020/10/08/real-time-communication-at-scale-with-elixir-at-discord/)

**Referencia de esta sesión:** [WebSocket API (MDN Web Docs)](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-13-sesion-01
```

`calendario_eventos.py` trae el calendario que avisa eventos de la Semana 12, ya resuelto, y `reservas.py`, su dominio. `conexiones.py` trae una conexión simulada: representa el WebSocket abierto entre el servidor y la app de un estudiante, como el HTTP simulado de la Semana 10. Ninguno de los tres se modifica.

Los tres ejercicios se encadenan: el Ejercicio 2 y el Ejercicio 3 importan `Canales` de `canales_ejercicio1.py`, así que necesitan completo el Ejercicio 1. Corre cada archivo de prueba por separado.

## Respuesta sobre la lectura

Según el artículo, ¿qué decisiones de diseño le permiten a Discord mantener millones de conexiones abiertas al mismo tiempo? Elige una y di si ReservaU la necesitaría.

El artículo cuenta que Discord usa Elixir sobre la máquina virtual de Erlang como núcleo de tiempo real (el gateway de WebSockets que reenvía los mensajes), separa el sistema en unos 20 servicios que escalan cada uno por su cuenta, conecta sus nodos en una malla parcial en vez de completa (con etcd para descubrir servicios), aplica contrapresión y descarte de carga para absorber picos (GenStage), usa estructuras de datos en Rust para las partes más exigentes y reemplazó Mnesia por primitivas propias (GenServer y ETS). Elijo la contrapresión y el descarte de carga: ReservaU sí la necesitaría el día de inscripciones, cuando miles de estudiantes reservan a la vez; si el servidor de avisos no puede seguir el ritmo, conviene encolar o descartar avisos viejos de un calendario (o pedir recargar) antes que caerse. En cambio, los millones de conexiones de Discord o Rust para estructuras críticas no le harían falta con unos miles de estudiantes.

## Respuesta sobre la pregunta de la sesión pasada

300 estudiantes miran el calendario de la cancha-1 en la app el día de inscripciones; cuando alguien reserva, los 300 tienen que ver la franja ocupada sin refrescar. ¿Quién tendría que avisar a esos 300 teléfonos, y por qué Observer, como lo escribimos, no alcanza?

Un servidor de conexiones que mantenga un WebSocket abierto con cada app y les empuje el aviso cuando el calendario cambia, usando publicador-suscriptor por tema (la cancha y la fecha que cada app está mirando). Observer, como lo escribimos, no alcanza porque los observadores viven en la misma memoria que el calendario y se les llama con un método; los teléfonos están en otras máquinas, repartidos entre varios servidores, y pueden desconectarse. Además el calendario no debería conocer ni recorrer 300 conexiones: necesita un intermediario por red.

## Ejercicio 1: el calendario en vivo de una cancha

Este ejercicio se resuelve en vivo, sobre `canales_ejercicio1.py`. Córrelo una vez antes de que empiece: termina con `NotImplementedError`.

```
python3 canales_ejercicio1.py
```

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** 300 apps miran la cancha-1 y 50 la cancha-2. Cuando ana reserva la cancha-1, ¿cuántos mensajes salen del servidor? Si en vez de eso cada app refrescara cada 5 segundos durante los 10 minutos de inscripciones, ¿cuántas consultas haría la cancha-1?

Salen 300 mensajes, uno por cada app que mira la cancha-1 (las 50 de la cancha-2 no reciben nada). Refrescando cada 5 segundos durante 10 minutos, cada app haría 600 / 5 = 120 consultas; las 300 apps de la cancha-1 harían 300 × 120 = 36.000 consultas, casi todas para recibir "no cambió nada".

**Respuesta 2:** estudiante-0 deja de mirar la cancha-1 y pasa a la cancha-2. Después beto reserva la cancha-2. ¿Cuántos mensajes salen? ¿Qué pasaría si la app de estudiante-0 hubiera olvidado desuscribirse de la cancha-1?

Salen 51 mensajes: los 50 visitantes de la cancha-2 más estudiante-0. Si hubiera olvidado desuscribirse de la cancha-1, seguiría recibiendo los avisos de la cancha-1 aunque ya no la mira (por ejemplo, "libre 18-19" al cancelar ana): su app podría mostrar cambios de un calendario equivocado, y el servidor gastaría envíos en avisos que nadie necesita.

**Respuesta 3:** el teléfono de estudiante-1 pierde la señal y su conexión se cierra. Después ana cancela. ¿Cuántos mensajes se entregan? ¿Cuántas conexiones siguen suscritas a la cancha-1, y qué problema trae eso con el tiempo?

Se entregan 298: de las 300 originales, estudiante-0 ya se fue a la cancha-2 y la conexión de estudiante-1 está cerrada. Pero siguen suscritas 299, porque la conexión cerrada nunca se quitó. Con el tiempo, cada teléfono que pierde la señal deja una conexión muerta en la lista: crece la memoria del servidor sin límite (una fuga) y cada aviso gasta intentos de envío en conexiones que ya no existen.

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

## Ejercicio 2: el calendario en vivo con varios servidores

`servidores_ejercicio2.py` reparte las conexiones entre varios servidores y los une con un bus (en producción, por ejemplo, Redis Pub/Sub). Su comentario describe qué hace cada pieza.

1. Completa los cuatro `TODO`.
2. Corre el archivo y las pruebas:
   ```
   python3 servidores_ejercicio2.py
   pytest test_servidores_ejercicio2.py
   ```
3. Responde: en el `main`, 1000 conexiones miran la cancha-1, repartidas en 4 servidores. ¿Cuántos envíos hace el bus para un aviso de la cancha-1? ¿Y para la cancha-3, que mira una sola persona? ¿Qué pasaría con esa cuenta si el bus enviara cada aviso a todos los servidores?

Para la cancha-1 hace 4 envíos (uno por servidor, porque los 4 tienen conexiones mirando ese tema). Para la cancha-3 hace 1 solo envío (el contador pasa de 4 a 5), al servidor-2, el único donde alguien la mira. Si el bus enviara cada aviso a todos los servidores, la cancha-3 costaría 4 envíos para entregar 1 mensaje, y en general cada aviso costaría tantos envíos como servidores haya, aunque nadie en ellos mire ese tema: con muchos temas y muchos servidores, la mayor parte del tráfico entre servidores sería inútil.

4. Responde: `BusEntreServidores.publicar` recorre una copia de la lista de servidores. Sin la copia, ¿qué falla en `test_un_servidor_que_pierde_todas_sus_conexiones_no_salta_al_siguiente`, y por qué?

Falla `assert bus.publicar(TEMA, "hola") == 1`: devuelve 0, y beto (en s2) no recibe el aviso. Al publicar, s1 descubre que su única conexión está cerrada, la quita y, como se quedó sin conexiones, se desuscribe del bus en medio del recorrido. Si el bucle recorre la misma lista que se está modificando, al borrar s1 la lista se corre una posición y el iterador salta el siguiente elemento: s2 nunca recibe el mensaje. Recorriendo una copia, borrar de la lista original no afecta el recorrido.

5. Responde: el servidor-2 se cae y sus 250 conexiones se cortan. Las apps se reconectan solas en segundos, a otros servidores. ¿Qué se pierden mientras tanto?

Se pierden todos los avisos que se publicaron entre que se cortó su conexión y se volvieron a suscribir en otro servidor (reservas y cancelaciones de esos segundos), porque los canales solo entregan a las conexiones suscritas en ese momento y no guardan nada. Sus calendarios quedan desactualizados sin que la app lo note, hasta el próximo cambio o hasta que el estudiante recargue.

## Ejercicio 3: reconectarse sin perder avisos

`reconexion_ejercicio3.py` describe en su comentario `CanalConHistorial`: un intermediario que numera los avisos de cada tema y guarda los últimos, para que una app que se reconecta reciba lo que se perdió. Esta vez no hay código de partida: escribes la clase.

1. Escribe `CanalConHistorial`.
2. Corre las pruebas:
   ```
   pytest test_reconexion_ejercicio3.py
   ```
3. Responde: ¿por qué la app manda el último número que vio, y no la hora a la que perdió la conexión?

Porque el número identifica exactamente qué mensajes recibió y cuáles no, en el orden del tema. La hora es imprecisa: el reloj del teléfono y el del servidor no están sincronizados, varios avisos pueden publicarse en el mismo instante y la app no sabe exactamente en qué momento dejó de recibir (un aviso pudo salir justo cuando se cortaba). Con el número no hay ambigüedad: se reenvía todo lo que tenga número mayor.

4. Responde: el historial guarda los últimos 50 avisos de cada tema. ¿Qué pasa si el historial fuera infinito? ¿Y si guardara uno solo? ¿Qué número elegirías para la cancha-1 el día de inscripciones, y con qué dato lo calcularías?

Con historial infinito la memoria crece sin límite (cada tema guarda todos sus avisos para siempre), y una app que vuelve después de mucho tiempo recibiría una avalancha de avisos cuando sería más barato recargar. Con uno solo, casi cualquier desconexión que se pierda más de un aviso terminaría en "recargar", que es más caro para el servidor. Lo calcularía con la tasa de avisos del tema en el pico y la duración típica de una desconexión: avisos por minuto × minutos de desconexión, con margen. Por ejemplo, si en el pico la cancha-1 tiene unos 10 avisos por minuto y la mayoría de cortes (un túnel, cambiar de red) dura hasta 2-3 minutos, necesito unos 30; elegiría 50 para tener margen, que sigue siendo poca memoria por tema.

5. Diseña, en un diagrama o en una lista de pasos, el camino completo de un aviso en ReservaU: desde que ana reserva en la API (Semana 10) hasta que el teléfono de beto muestra la franja ocupada. Nombra cada pieza (calendario, observador, bus, servidor de conexiones, WebSocket) y qué pasa si cada una falla.

1. **API (Semana 10):** ana envía `POST /v1/reservas`. *Si falla:* ana recibe un error o un tiempo de espera y reintenta (con idempotencia para no duplicar la reserva).
2. **Calendario (`CalendarioConEventos`):** verifica las reglas, registra la reserva y después avisa "ocupada" a sus observadores. *Si falla:* la reserva se rechaza y nadie es avisado (no hay avisos de cambios que no ocurrieron).
3. **Observador (`PublicadorDeDisponibilidad`):** traduce el evento a un mensaje `"ocupada 18-19"` y lo publica en el tema `cancha-1/2026-11-10`. *Si falla:* la reserva ya quedó hecha, pero el aviso no sale; los calendarios en vivo quedan desactualizados hasta el próximo aviso o recarga (convendría publicarlo con una cola duradera y reintentos).
4. **Intermediario con historial (`CanalConHistorial`):** numera el aviso y lo guarda en el historial del tema. *Si falla:* sin numeración ni historial, las apps que se reconecten no pueden recuperar lo que se perdieron.
5. **Bus entre servidores (Redis Pub/Sub):** lleva el aviso solo a los servidores que tienen alguien mirando el tema. *Si falla:* ningún servidor recibe el aviso; habría que replicarlo o, al volver, hacer que las apps pidan lo que se perdieron con su último número.
6. **Servidor de conexiones (`ServidorDeConexiones`):** reenvía el aviso a sus conexiones suscritas y limpia las cerradas. *Si falla:* sus conexiones se cortan; las apps se reconectan a otro servidor con `reconectar(tema, conexión, último_visto)` y reciben lo perdido o "recargar".
7. **WebSocket y app de beto:** el mensaje viaja por la conexión abierta y la app marca la franja como ocupada y guarda el número. *Si falla:* (sin señal) la app se reconecta con el último número que vio y recupera los avisos del historial.

### Checklist final

- [x] Quien publica no conoce a ninguna conexión: solo el tema.
- [x] Un aviso llega solo a quien mira ese espacio, y una sola vez.
- [x] Las conexiones cerradas no se quedan para siempre en el servidor.
- [x] El bus solo envía a los servidores que tienen alguien mirando el tema.
- [x] Una app que se reconecta recibe lo que se perdió, o sabe que tiene que recargar.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Mastering News Feed System Design: A Comprehensive Deep Dive (Medium)](https://medium.com/@rafinutshaw/mastering-news-feed-system-design-a-comprehensive-deep-dive-bae6f57289be)

ReservaU va a tener un feed de actividad: los próximos partidos de los equipos que sigues y los espacios más reservados. El equipo de fútbol de un curso lo siguen 10 personas; el partido de la final del campeonato lo sigue todo el campus, 8000 personas. Si cada vez que alguien publica algo se copia a la lista de cada seguidor, ¿cuántas escrituras cuesta cada uno de esos dos casos? ¿Se te ocurre otra forma?

El equipo del curso cuesta 10 escrituras por publicación (una en el feed de cada seguidor); la final del campeonato cuesta 8000 escrituras por cada publicación. Otra forma es no copiar al publicar, sino armar el feed al leer: cuando alguien abre su feed, se consultan las publicaciones recientes de lo que sigue y se mezclan (fan-out en lectura). Lo mejor es un híbrido: copiar (fan-out en escritura) para los que tienen pocos seguidores, y para las cuentas o eventos muy seguidos, como la final, no copiar y mezclarlos al momento de leer.
