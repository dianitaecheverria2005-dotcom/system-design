# Semana 2, Sesión 2: Elicitación de Requerimientos

> Objetivo de la sesión: aplicar al menos dos técnicas de elicitación (entrevista, taller) para levantar requerimientos de un sistema propuesto, y distinguir un requerimiento verificable de uno ambiguo.

**Lectura previa de esta sesión:** [Overcoming the Top 5 Challenges in Requirements Elicitation (Medium)](https://medium.com/@tom_80522/overcoming-the-top-5-challenges-in-requirements-elicitation-a03bf6ac6557)

**Referencia de esta sesión:** [Requirements Elicitation: A Survey of Techniques, Approaches, and Tools (Zowghi & Coulin)](https://eecs481.org/readings/requirements.pdf)

Esta sesión no tiene código. El laboratorio es este documento: lo llenas durante la clase y lo entregas como está al final.

## Respuesta sobre la lectura

De los 5 retos que menciona el artículo, ¿cuál te parece el más fácil de subestimar si nunca has levantado requerimientos antes? Una frase basta.

El más fácil de subestimar, en mi opinión, es la ambigüedad o falta de información: al principio del proyecto se puede creer que los objetivos del stakeholder están claros, pero al avanzar es muy fácil llegar a conclusiones erróneas o malinterpretar lo que realmente quería decir con algún requerimiento si no se usan herramientas de visualización y prototipado para confirmarlo.

## El caso de hoy: una entrevista mal conducida

```
Analista: Entonces, ¿usted quiere una app rápida y fácil de usar, verdad?
Cliente: Sí, algo así.
Analista: Perfecto, ¿le parece bien si usamos un login con Google?
Cliente: Eh, supongo que si es lo más común...
Analista: Genial. ¿Y el sistema debe soportar muchos usuarios al mismo tiempo?
Cliente: Sí, bastantes.
Analista: Entendido, entonces lo diseñamos para alta escala. ¿Algo más?
Cliente: Bueno, en realidad lo que más me preocupa es que mi equipo de soporte
pueda ver el historial de cada cliente rápido, porque ahora se demoran
mucho buscando en tres sistemas distintos...
Analista: Ah, sí, eso lo resolvemos con la base de datos. ¿Cerramos aquí?
Cliente: Ok...
```

## Ejercicio 1: qué salió mal
Antes de que yo revise cada intercambio: marca, línea por línea, cuáles preguntas del Analista te parecen problemáticas y por qué.

- **"Entonces, ¿usted quiere una app rápida y fácil de usar, verdad?"**: es una pregunta cerrada y sugestiva; ya trae la respuesta y solo pide un "sí". Además "rápida" y "fácil de usar" no se pueden verificar. Debió empezar con una pregunta abierta sobre el problema actual del cliente y luego precisar, por ejemplo: "¿qué tan rápida debe ser? ¿Le sirve que cada consulta tarde menos de 2 segundos?".
- **"¿Le parece bien si usamos un login con Google?"**: propone una solución técnica antes de entender la necesidad. El cliente acepta sin convicción ("supongo..."). Debió preguntar quiénes usan el sistema y cómo se identifican hoy, y en todo caso ofrecer opciones para validar que el cliente esté satisfecho y no cambie el requerimiento más adelante.
- **"¿Y el sistema debe soportar muchos usuarios al mismo tiempo?"**: otra pregunta cerrada; el cliente responde con algo vago ("bastantes") y el analista no profundiza ni pide un número.
- **"Entendido, entonces lo diseñamos para alta escala. ¿Algo más?"**: el analista toma una decisión de diseño a partir de un dato ambiguo y cierra la conversación con un "¿algo más?" que invita a terminar.
- **"Ah, sí, eso lo resolvemos con la base de datos. ¿Cerramos aquí?"**: es el error más grave. El cliente por fin cuenta su problema real (soporte tarda mucho porque busca el historial en tres sistemas distintos) y el analista lo descarta con una solución técnica genérica en vez de profundizar: cuánto se demoran hoy, qué datos del historial necesitan, qué son esos tres sistemas, cuánto debería tardar idealmente.

## Ejercicio 2: de ambiguo a verificable
Antes de que yo lo resuelva: toma el requerimiento "el sistema debe soportar muchos usuarios al mismo tiempo" (extraído de la transcripción) y anota qué información falta para que alguien pueda comprobar, después de construido el sistema, si ese requerimiento se cumplió o no.

El analista aceptó un requerimiento ambiguo cuando el cliente solo dijo "bastantes". Falta información para poder comprobarlo:

- **Cuántos usuarios simultáneos**: un número concreto (por ejemplo, 200 usuarios conectados a la vez), para luego hacer una prueba de carga con ese número y verificar si se cumplió.
- **Qué hacen esos usuarios**: qué operaciones realizan al mismo tiempo (consultar historial, crear registros, etc.).
- **Con qué tiempo de respuesta**: por ejemplo, que el 95% de las consultas responda en menos de 2 segundos con esa carga.
- **Cuándo ocurre el pico**: en qué momento del día o del mes entran más usuarios y por cuánto tiempo.
- **Qué debe pasar si se supera ese número**: si el sistema debe degradarse de forma controlada, encolar solicitudes o rechazarlas con un mensaje.

Reescritura verificable: "El sistema debe soportar 200 usuarios simultáneos consultando el historial de clientes, y el 95% de esas consultas debe responder en menos de 2 segundos".

## Ejercicio 3: elicitación simulada en parejas

Formen una pareja. Uno toma el rol de **Cliente**, el otro el de **Analista**. El sistema a levantar es un sistema de reservas de canchas deportivas para los polideportivos de la universidad.

Hay dos versiones del Cliente, Brief A y Brief B. Tu profesor les asigna a ti y a tu pareja cuál de las dos usar. Los dos briefs describen el mismo sistema y llevan a los mismos requerimientos, pero el cliente de cada uno tiene una personalidad distinta, así que la pareja de al lado no va a escuchar la misma conversación que ustedes.

**Si eres el Cliente:** lee, antes de empezar, solo el brief que tu profesor te asignó (Brief A o Brief B). No leas el otro. Revela esa información solo si tu Analista te la pregunta directamente, y respeta la personalidad del brief que te tocó. No te adelantes a contarla toda de una vez, esa es justo la parte del ejercicio.

**Si eres el Analista:** no leas ningún brief todavía. Conduce la entrevista aplicando lo que vimos en los Ejercicios 1 y 2: evita preguntas cerradas que ya sugieren la respuesta, profundiza cuando una respuesta sea vaga, y usa una segunda técnica además de la entrevista abierta (por ejemplo, una serie de preguntas de seguimiento tipo taller sobre un punto que quedó ambiguo) para llegar a un requerimiento verificable. Si tu Cliente responde con monosílabos, eso es parte del ejercicio: vas a necesitar preguntas más específicas, no solo abiertas.

### Brief A: cliente colaborador pero disperso (solo para quien tiene el rol de Cliente)

Eres el administrador de los polideportivos de la universidad. Tu petición inicial, lo único que dices sin que te pregunten, es: "necesito un sistema donde los estudiantes reserven canchas online, que sea fácil de usar."

Te gusta hablar, y sueles mezclar información importante con detalles que no vienen al caso (el clima, una anécdota del semestre pasado). Tu Analista tiene que separar lo relevante de lo que no lo es.

Información que solo revelas si te la preguntan directamente, no la ofrezcas por iniciativa propia:

- Actualmente usas una hoja de cálculo compartida, y cada semana hay al menos 2 reservas dobles para la misma cancha y hora.
- Los equipos oficiales de la universidad (baloncesto, vóley) necesitan poder reservar con prioridad automática antes de las 6pm, sin competir con reservas de estudiantes individuales.
- Las reservas se pueden cancelar hasta 2 horas antes; después de eso, quieres que quede registrado como "no-show", porque estás evaluando cobrar una multa en el futuro, aunque todavía no.
- No te importa el diseño visual. "Fácil de usar" en realidad significa que un estudiante de primer semestre lo entienda sin ayuda; no tienes una definición más precisa que esa hasta que te pregunten qué significa "fácil".

### Brief B: cliente lacónico (solo para quien tiene el rol de Cliente)

Eres la administradora de otro complejo deportivo de la universidad. Tu petición inicial, lo único que dices sin que te pregunten, es: "quiero un sistema de reservas de canchas."

Contestas en frases cortas y no ofreces contexto ni ejemplos por iniciativa propia. Si tu Analista te hace una pregunta abierta o vaga ("cuénteme más sobre eso"), respondes "sí" o "depende" y esperas a que pregunte algo más específico.

Información que solo revelas si te la preguntan de forma directa y puntual, ni ante una pregunta vaga ni por iniciativa propia:

- Usas una hoja de cálculo compartida. Cada semana hay reservas dobles, mínimo 2, para la misma cancha y horario.
- Los equipos oficiales (baloncesto, vóley) tienen prioridad para reservar antes de las 6pm, sobre cualquier estudiante individual.
- Cancelar con menos de 2 horas de anticipación cuenta como no-show, no como cancelación regular. Estás pensando en una multa a futuro, no todavía.
- "Fácil de usar" quiere decir que un estudiante de primer semestre lo entienda solo, sin que nadie le explique.

### Documentación de requerimientos

Completa esta tabla con lo que levantaste en la entrevista. Necesitas al menos 5 requerimientos, y al menos 2 deben pasar de ambiguos a verificables.

| # | Requerimiento tal como lo dijo el Cliente | ¿Verificable o ambiguo? | Si es ambiguo, reescritura verificable |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |

Técnicas de elicitación que usaste (marca las que aplicaste):

- [ ] Entrevista abierta
- [ ] Preguntas de seguimiento tipo taller sobre un punto ambiguo
- [ ] Otra: _____________

## Antes de la próxima sesión

Pregunta: si dos requerimientos parecen contradecirse (por ejemplo, "prioridad automática para equipos" vs "cualquier estudiante puede reservar libremente"), ¿de dónde sacas la regla para decidir cuál gana?

**Respuesta:** no la invento yo como analista: la regla sale del stakeholder que es dueño del negocio (en este caso el administrador de los polideportivos) y de sus objetivos. Hay que volver a preguntarle, mostrarle el conflicto con un ejemplo concreto ("un estudiante reservó a las 5pm y un equipo oficial pide la misma cancha, ¿quién se queda?") y documentar la regla de prioridad que él decida (por ejemplo, "antes de las 6pm gana el equipo oficial"), para que quede como requerimiento verificable y no como suposición.
