# Semana 3, Sesión 1: Casos de Uso

> Objetivo de la sesión: documentar un caso de uso completo (actor, precondiciones, flujo principal, flujos alternos) a partir de los requerimientos elicitados, evitando los errores más comunes de redacción.

**Lectura previa de esta sesión:** [7 Mistakes Even the Best Make When Writing Use Cases (Bridging the Gap)](https://www.bridging-the-gap.com/7-use-case-writing-mistakes/)

**Referencia de esta sesión:** [What is Use Case Diagram? (Visual Paradigm)](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-use-case-diagram/)

Esta sesión no tiene código. Seguimos con el sistema de reservas de canchas deportivas que empezamos a levantar en la Sesión 2: hoy documentamos sus casos de uso a partir de esos requerimientos.

## Sobre la lectura previa

De los 7 errores que menciona el artículo, ¿cuál te parece el más difícil de detectar en tu propio caso de uso, no en el de otra persona?

Incluir detalles de interfaz de usuario dentro del flujo. Cuando uno escribe su propio caso de uso ya tiene en la cabeza cómo se va a ver la pantalla, entonces frases como "hace clic en Reservar" parecen naturales y no se notan como un error, aunque describen la interfaz y no la lógica del negocio.

## El caso de hoy: dos versiones del mismo caso de uso

**Versión 1:**

```
Caso de uso: Reservar una cancha

Actor: Usuario

Flujo:
1. El usuario abre la app y ve la pantalla principal con el menú hamburguesa
   arriba a la izquierda.
2. Hace clic en el botón verde "Reservar".
3. El sistema muestra un calendario desplegable con las canchas disponibles
   en color azul.
4. El usuario selecciona una fecha y hora, y presiona el botón "Confirmar"
   que aparece en la esquina inferior derecha.
5. El sistema guarda la reserva en la base de datos y muestra un mensaje
   de éxito en un recuadro verde.
```

**Versión 2:**

```
Caso de uso: Reservar una cancha

Actor: Estudiante

Precondiciones: el estudiante tiene una cuenta activa y ha iniciado sesión.

Flujo principal:
1. El estudiante selecciona una cancha, una fecha y un horario disponible.
2. El sistema verifica que el horario elegido está disponible para esa cancha.
3. El sistema registra la reserva a nombre del estudiante.
4. El sistema confirma la reserva al estudiante.

Flujos alternos:
3a. El horario ya está reservado por otro estudiante: el sistema rechaza la
solicitud y le muestra al estudiante los horarios disponibles más cercanos.
3b. El estudiante intenta reservar la misma cancha y el mismo horario dos
veces en el mismo día: el sistema rechaza la segunda solicitud.
```

¿Qué está mal en la Versión 1, más allá de los colores de los botones?

El caso de uso describe detalles de la interfaz (menú hamburguesa, botones, colores, posiciones), lo que puede generar confusión, ya que en un caso de uso no se deben incluir detalles de interfaz ni técnicos (como "la base de datos"), sino la lógica del negocio. Además, no especifica el rol del actor: "Usuario" es muy vago y no dice nada de quién es ni de lo que puede hacer en el sistema. Por último, no declara las precondiciones (el estado inicial del sistema) ni los flujos alternos que podrían ocurrir, y el sistema nunca verifica que el horario esté disponible.

## Ejercicio 1: identificar los errores y reescribir
Antes de que yo revise cada línea de la Versión 1: lista, paso por paso, qué le sobra o le falta comparada con la Versión 2.

- **Actor:** "Usuario" es genérico; falta nombrar el rol real (Estudiante).
- **Precondiciones:** faltan; la Versión 2 aclara que el estudiante tiene una cuenta activa y ha iniciado sesión.
- **Paso 1:** le sobra todo ("abre la app", "pantalla principal", "menú hamburguesa arriba a la izquierda"); es interfaz, no una acción del negocio.
- **Paso 2:** le sobra "clic en el botón verde 'Reservar'"; es un detalle de interfaz.
- **Paso 3:** le sobra "calendario desplegable" y "color azul"; además le falta que el sistema *verifique* la disponibilidad del horario elegido (paso 2 de la Versión 2).
- **Paso 4:** le sobra "botón 'Confirmar' en la esquina inferior derecha"; lo que importa es que el estudiante selecciona cancha, fecha y horario (paso 1 de la Versión 2).
- **Paso 5:** le sobra "guarda en la base de datos" (detalle técnico) y "recuadro verde" (interfaz); en su lugar va "registra la reserva a nombre del estudiante" y "confirma la reserva al estudiante".
- **Flujos alternos:** le faltan por completo; no dice qué pasa si el horario ya está reservado (3a) ni si se intenta reservar dos veces lo mismo (3b).

## Ejercicio 2: un caso de uso nuevo
Antes de que yo lo escriba: ¿qué debería pasar si un estudiante intenta cancelar una reserva faltando menos de 2 horas para el inicio? Escribe tu propia hipótesis de flujo alterno.

Caso de uso "Cancelar una reserva", flujo alterno:

3a. El estudiante intenta cancelar la reserva faltando menos de 2 horas para el inicio: el sistema no la registra como cancelación regular, sino como "no-show"; libera la cancha para que otros puedan reservarla y le informa al estudiante que la cancelación quedó registrada como no-show.

## Ejercicio 3: caso de uso de prioridad
En la Sesión 2 levantamos un requerimiento que todavía no se ha convertido en caso de uso: los equipos oficiales de la universidad pueden reservar con prioridad automática antes de las 6pm.

Documenta el caso de uso completo "Reservar con prioridad de equipo oficial", con esta plantilla:

```
Caso de uso: Reservar con prioridad de equipo oficial

Actor: Capitán de equipo oficial

Precondiciones: el capitán tiene una cuenta activa que el sistema identifica como perteneciente a un equipo oficial de la universidad, y ha iniciado sesión.

Flujo principal:
1. El capitán selecciona una cancha, una fecha y un horario que empieza antes de las 6pm.
2. El sistema verifica que el solicitante pertenece a un equipo oficial y que el horario empieza antes de las 6pm, por lo que la reserva tiene prioridad.
3. El sistema verifica que el horario está disponible para esa cancha.
4. El sistema registra la reserva a nombre del equipo oficial.
5. El sistema confirma la reserva al capitán.

Flujos alternos:
3a. Un estudiante individual ya había reservado ese horario antes de las 6pm:
el sistema da prioridad al equipo oficial, cancela la reserva del estudiante
sin registrarla como no-show, le notifica la cancelación con los horarios
disponibles más cercanos, y continúa en el paso 4.
3b. Otro equipo oficial ya reservó ese horario: la prioridad no aplica entre
equipos oficiales; el sistema rechaza la solicitud y le muestra al capitán los
horarios disponibles más cercanos.
2a. El horario elegido empieza a las 6pm o después: la reserva no tiene
prioridad; el sistema la procesa como una reserva normal (caso de uso
"Reservar una cancha").
```

Necesitas al menos 2 flujos alternos. Uno de ellos debe cubrir qué pasa si un estudiante individual ya había reservado ese horario antes de las 6pm, y ahora un equipo oficial pide el mismo horario con prioridad.

Antes de dar por terminado el caso de uso, revisa: ¿algún paso de tu flujo principal describe un color, una posición de botón, o cualquier otro detalle de interfaz? Si sí, bórralo y describe solo la lógica de negocio.

**Respuesta:** no; el flujo solo describe acciones del capitán y verificaciones del sistema, sin colores, botones ni pantallas.

## Antes de la próxima sesión

Pregunta: en el caso de uso que acabas de escribir, ¿qué entidades (sustantivos, no acciones) tuviste que nombrar para poder describir el flujo? Esa lista es el punto de partida de la próxima sesión.

**Respuesta:** Capitán (miembro de un equipo oficial), Equipo oficial, Estudiante, Cancha, Reserva, Horario (fecha y hora de inicio) y Notificación.
