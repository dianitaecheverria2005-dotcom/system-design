# Semana 15, Sesión 2: Entrevistas técnicas de diseño de sistemas: framework de respuesta

> Objetivo de la sesión: aplicar un framework estructurado (aclarar requerimientos, estimar escala, diseño de alto nivel, profundizar, cuellos de botella) para resolver un problema de diseño de sistemas en 35 a 40 minutos, como en una entrevista real.

**Lectura previa de esta sesión:** [The System Design Interview Trap: Why Engineers Fail and How to Succeed (Medium)](https://medium.com/@fahimulhaq/the-system-design-interview-trap-why-engineers-fail-and-how-to-succeed-a3984b16c35c)

**Referencia de esta sesión:** [System Design Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)

## Antes de empezar

Hoy no hay código. Necesitas papel, o una pizarra en línea (Excalidraw, tldraw), y un cronómetro. En esta carpeta:

- `hoja_de_evaluacion.md`: lo que anota quien entrevista.
- `tarjetas/`: una tarjeta por problema, con lo que sabe quien entrevista. **Si te toca ser candidato, no abras la tarjeta de tu problema.** Una entrevista en la que ya conoces las respuestas no te entrena en lo que se evalúa: preguntar.

## El framework

| Paso | Minutos | Lo que sale de aquí |
|---|---|---|
| 1. Requerimientos | 5 | Hasta 3 funcionales ("el usuario puede..."), y 3 a 5 no funcionales con un número cada uno |
| 2. Estimación | 3 | Solo los números que cambian el diseño: peticiones por segundo en el pico, datos por año |
| 3. Entidades | 2 | Una lista de sustantivos, sin columnas |
| 4. API | 5 | Los endpoints de los requerimientos funcionales, con lo que reciben y devuelven |
| 5. Diseño de alto nivel | 10 a 15 | Cajas y flechas, recorriendo cada endpoint de la petición a la respuesta |
| 6. Profundizar | 10 | Los requerimientos no funcionales, los cuellos de botella y lo que pasa cuando algo falla |

## Respuesta sobre la lectura

Según el artículo, ¿por qué un ingeniero que sabe diseñar sistemas puede fallar la entrevista? Nombra dos de las trampas que describe.

Porque la entrevista no evalúa solo si el diseño es correcto, sino el criterio con que se llega a él: muchos candidatos que saben diseñar fallan porque malinterpretan qué se está evaluando. Dos trampas: (1) **depender de arquitecturas memorizadas**: repetir un diseño "de manual" en vez de partir de los requerimientos de ese problema (el enunciado es ambiguo a propósito para ver si preguntas); y (2) **diseñar nombrando tecnologías** (Kafka, DynamoDB, etc.) sin justificar por qué ni comparar alternativas. También menciona no saber corregir el rumbo cuando el entrevistador cambia una restricción.

## Respuesta sobre la pregunta de la sesión pasada

"Diseña ReservaU para un millón de estudiantes". ¿Qué es lo primero que dices, antes de dibujar nada?

Que antes de dibujar quiero aclarar los requerimientos: qué se reserva y quién reserva, qué reglas hay (cupos, prioridad, cancelaciones), cuántos estudiantes activos hay y cuándo es el pico, qué latencia se espera al reservar y qué tan estricta debe ser la consistencia (nunca una doble reserva). Con esos números hago la estimación y recién entonces propongo el diseño.

## Ejercicio 1: ReservaU para un millón de estudiantes

Este ejercicio se resuelve en vivo: soy el candidato, y alguien de la clase hace de entrevistador con [`tarjetas/reservau.md`](./tarjetas/reservau.md). El resto lleva el tiempo y llena la hoja de evaluación.

**Respuesta 1, al terminar el paso 1:** ¿qué preguntas hizo el candidato? ¿Cuál de las respuestas del entrevistador cambió más el diseño?

_(tu respuesta)_

**Respuesta 2, al terminar el paso 2:** antes de que se muestre la cuenta, ¿cuántas reservas por segundo esperas en el pico del lunes a las 7:00? ¿Hace falta partir la base de datos en varias?

Con los datos de la tarjeta: 1.000.000 × 40% × 2 = 800.000 reservas por semana. Un cuarto en los primeros 10 minutos del lunes: 200.000 reservas en 600 s ≈ **330 reservas por segundo** en el pico, y con 10 consultas de disponibilidad por cada reserva lograda, unas **3.300 consultas por segundo**. En volumen son unas 800.000 × 52 ≈ 42 millones de reservas al año; a unos 100-200 bytes cada una, menos de 10 GB por año.

No hace falta partir la base por volumen: unos pocos GB al año y 330 escrituras por segundo caben en una sola primaria bien dimensionada. Las 3.300 lecturas por segundo se resuelven con caché de disponibilidad (puede tardar unos segundos en actualizarse) y réplicas de lectura, no con sharding.

**Respuesta 3, al terminar el paso 6:** ¿cuál fue el cuello de botella principal? ¿Es el volumen de datos, el volumen de peticiones u otra cosa?

Otra cosa: la contención sobre las mismas franjas. Las 50 canchas de fútbol de 18:00 a 21:00 son unas 1000 franjas por semana, y a las 7:00:01 miles de personas intentan reservar exactamente las mismas filas; además, la oferta total (3000 espacios × 15 franjas × 7 días = 315.000 franjas por semana) es menor que la demanda de 800.000. El problema no es cuántos datos hay ni el total de peticiones, sino garantizar que nunca haya doble reserva en una franja muy disputada con latencia de menos de un segundo: hace falta una escritura atómica por franja (restricción única o lock por franja) y rechazar rápido a los que pierden, con la disponibilidad servida desde caché.

**Tu hoja de evaluación del candidato:** llena [`hoja_de_evaluacion.md`](./hoja_de_evaluacion.md) mientras miras, y anota aquí el paso que más tiempo se pasó de lo previsto.

_(tu respuesta)_

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

## Ejercicio 2: los primeros diez minutos

En pareja. El problema: **"Diseña el sistema de inscripción de materias de la universidad."** Quien entrevista usa [`tarjetas/inscripcion.md`](./tarjetas/inscripcion.md); quien es candidato no la abre. Diez minutos, solo los pasos 1 y 2: requerimientos y estimación. Después cambian de rol con el mismo problema, y quien ahora es candidato trata de hacerlo mejor que lo que acaba de ver.

**Como candidato: tus requerimientos funcionales y no funcionales, con su número:**

_(tu respuesta)_

**Como candidato: tu estimación del pico, con la cuenta:**

_(tu respuesta)_

**Como entrevistador: ¿qué dato de la tarjeta no preguntó tu compañero, y qué habría cambiado en su diseño?**

_(tu respuesta)_

## Ejercicio 3: el simulacro completo

En pareja, 40 minutos por persona, en clase si alcanza el tiempo o fuera de clase antes de la Semana 16. El problema: **"Diseña la venta de entradas para un concierto en el estadio."** Quien entrevista usa [`tarjetas/entradas.md`](./tarjetas/entradas.md) y la hoja de evaluación; quien es candidato recorre los seis pasos y dibuja. Después cambian de rol con un problema distinto que elija quien entrevista.

### Entregables, en esta carpeta de tu fork

- `simulacro/diagrama.png` (o `.pdf`): tu diseño de alto nivel tal como quedó al minuto 40, sin pasarlo en limpio.
- `simulacro/evaluacion.md`: la hoja de evaluación que llenó tu compañero sobre ti.

**¿En qué paso te pasaste de tiempo? ¿Qué hiciste para recuperarlo?**

_(tu respuesta)_

**¿Qué número de tu estimación decidió algo de tu diseño? ¿Qué decidió?**

_(tu respuesta)_

**¿Qué te preguntó el entrevistador que te hizo cambiar algo del diseño? ¿Qué cambiaste?**

_(tu respuesta)_

### Checklist final

- [ ] Preguntaste antes de dibujar, y escribiste los requerimientos antes de la estimación.
- [ ] Cada requerimiento no funcional tiene un número.
- [ ] La estimación decidió algo del diseño, y dijiste qué.
- [ ] Recorriste cada endpoint por el diagrama, de la petición a la respuesta.
- [ ] Profundizaste en al menos un cuello de botella y en una falla.
- [ ] Terminaste un diseño completo en 40 minutos, aunque fuera simple.

## Antes de la próxima sesión

**Sin lectura nueva.** En la Semana 16, Sesión 1 presentas el diseño de tu Proyecto Final como una entrevista, en 7 a 8 minutos, y el resto de la clase es el panel. Prepara tu presentación siguiendo los seis pasos de hoy, sobre tu ReservaU.

¿Qué requerimiento no funcional de tu ReservaU vas a cuantificar, y con qué número?

La latencia de reservar en el pico: el 99% de las reservas debe confirmarse (o rechazarse) en menos de 1 segundo con 330 reservas por segundo, sin ninguna doble reserva. También la frescura de la disponibilidad: la pantalla puede mostrar datos con hasta 5 segundos de atraso.
