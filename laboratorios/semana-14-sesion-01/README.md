# Semana 14, Sesión 1: Test-Driven Development: el ciclo red-green-refactor

> Objetivo de la sesión: aplicar el ciclo red-green-refactor para desarrollar una funcionalidad nueva del sistema propio, escribiendo la prueba antes que el código de producción.

**Lectura previa de esta sesión:** [Is the Red-Green-Refactor Cycle of Test-Driven Development Good? (News UK Technology, Medium)](https://medium.com/news-uk-technology/is-the-red-green-refactor-cycle-of-test-driven-development-good-9e2b1b52d721)

**Referencia de esta sesión:** [Test Driven Development (Martin Fowler, bliki)](https://martinfowler.com/bliki/TestDrivenDevelopment.html)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-14-sesion-01
```

`reservas.py` es el dominio de Reservas de la Semana 13 (no se modifica); lo usa el Ejercicio 3. Hoy los archivos empiezan casi vacíos a propósito: el código se escribe solo para hacer pasar una prueba que falló. Corre cada archivo de prueba por separado.

## Respuesta sobre la lectura

Según el artículo, ¿qué pasa en cada una de las tres fases del ciclo? ¿Qué critican quienes dicen que TDD es una pérdida de tiempo, y qué responde el artículo?

En **rojo** se escribe una prueba pequeña que describe el comportamiento que se quiere y se corre para verla fallar (por la razón esperada). En **verde** se escribe el código mínimo necesario para que esa prueba pase, sin adelantarse. En **refactor**, con todas las pruebas en verde, se limpia el código (nombres, duplicación, estructura) sin cambiar su comportamiento, y se vuelve a correr todo. Los críticos dicen que escribir pruebas antes es lento, que duplica el trabajo y que el código mínimo produce diseños ingenuos. El artículo responde que ese tiempo se recupera: las pruebas dan una red de seguridad para cambiar el código con confianza, detectan errores muy temprano (cuando son baratos de corregir), obligan a pensar en la interfaz y en los casos borde antes de implementar y sirven como documentación viva; el diseño mejora justamente en la fase de refactor.

## Respuesta sobre la pregunta de la sesión pasada

En los laboratorios recientes, las pruebas ya estaban escritas cuando abrías el archivo. ¿Cambió eso la forma en que escribiste el código? ¿Escribirías las pruebas antes en tu sistema propio?

Sí: con las pruebas ya escritas sabía exactamente qué tenía que cumplir el código (nombres, mensajes de error, orden de las verificaciones, casos borde) y sabía cuándo había terminado. También me empujó a escribir código fácil de probar, por ejemplo con reloj simulado o repositorios en memoria. En mi sistema propio sí escribiría las pruebas antes, al menos para las reglas de negocio y los casos borde.

## El debate

Antes de ver código: **¿escribir la prueba antes es disciplina o pérdida de tiempo?** Anota tu posición y tu mejor argumento. Al final de la sesión vuelves a esta pregunta.

**Posición:** disciplina. **Argumento:** escribir la prueba antes obliga a definir qué tiene que hacer el código antes de escribirlo, y deja una red de seguridad para cambiarlo después sin miedo; el tiempo que se "pierde" escribiéndola se recupera en errores que no llegan a producción.

## Ejercicio 1: las penalizaciones por cancelar tarde

Este ejercicio se resuelve en vivo, sobre `penalizaciones_ejercicio1.py` y `test_penalizaciones_ejercicio1.py`, que empiezan vacíos. La regla y la lista de pruebas están en el comentario de `penalizaciones_ejercicio1.py`.

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** la primera prueba es `assert puntos_por_cancelar(2000) == 0`, y todavía no existe ninguna función. ¿Con qué mensaje falla? ¿Cuál es el código más simple que la hace pasar?

Falla al importar, antes de ejecutar la prueba: `ImportError: cannot import name 'puntos_por_cancelar' from 'penalizaciones_ejercicio1'`. El código más simple que la hace pasar es una función que devuelve siempre 0: `def puntos_por_cancelar(minutos): return 0`.

**Respuesta 2:** después de la segunda prueba (`600` minutos da `1`), el código es un `if`. La prueba del borde (`1440` da `0`, `120` da `1`), ¿va a pasar sin cambiar nada? ¿Por qué importa saberlo antes de correrla?

Sí, va a pasar sin cambiar nada, porque el `if` ya usa `>= 1440` para 0 puntos y, para 600 minutos, el caso de 1 punto ya cubre 120 (si la condición es `>= 120`). Importa predecirlo antes de correrla porque una prueba que pasa sin cambiar el código no dirige ningún cambio: confirma que el borde quedó bien, pero si yo esperaba que fallara y pasa (o al revés), significa que no entiendo lo que hace mi código o que la prueba no está probando lo que creo.

**Respuesta 3:** con las ocho pruebas en verde, el código tiene tres `if` con números sueltos. ¿Qué cambiarías en la fase de refactor, y cómo sabes que no rompiste nada?

Reemplazaría los números sueltos por constantes con nombre (`MINUTOS_SIN_PENALIZACION = 1440`, `MINUTOS_PENALIZACION_LEVE = 120`, los puntos de cada caso y `PUNTOS_PARA_BLOQUEAR`), quitaría las condiciones redundantes (`minutos >= 120 and minutos < 1440` cuando ya se descartó lo de 1440) y simplificaría la suma de puntos del historial. Sé que no rompí nada porque vuelvo a correr las ocho pruebas después de cada cambio y siguen en verde.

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

## Ejercicio 2: el cupo semanal

`cupos_ejercicio2.py` describe en su comentario `CupoSemanal`: tres reservas por estudiante por semana, seis para los equipos oficiales. `test_cupos_ejercicio2.py` trae la primera prueba escrita y la lista de las siete, en orden. `semana_de` ya está resuelta.

1. Corre la primera prueba y mírala fallar. Escribe el código mínimo para que pase.
2. Por cada prueba siguiente de la lista: escríbela, córrela y mírala fallar, escribe el código mínimo, córrela en verde y refactoriza con todas en verde. Llena la bitácora:

| Prueba | ¿Con qué mensaje falló? | Qué cambiaste para que pase | Qué refactorizaste |
|---|---|---|---|
| 1 | `ImportError: cannot import name 'CupoSemanal'` | Crear la clase `CupoSemanal` con `puede_reservar` que devuelve `True` | Nada todavía |
| 2 | `AttributeError: 'CupoSemanal' object has no attribute 'registrar'` | Agregar `registrar(id_reserva, estudiante, fecha)` que guarda la reserva en un diccionario | Nada |
| 3 | `assert not True` (con 3 reservas seguía diciendo que podía) | `puede_reservar` cuenta las reservas del estudiante y compara con 3 | Sacar el 3 a la constante `CUPO_NORMAL` |
| 4 | `assert True` en la fecha del 23 no pasaba: contaba las reservas de todas las semanas | Guardar la semana de cada reserva con `semana_de` y contar solo las de la misma semana | Guardar `(estudiante, semana)` en vez de la fecha |
| 5 | `AttributeError: 'CupoSemanal' object has no attribute 'cancelar'` | Agregar `cancelar(id_reserva)` que la quita del diccionario | Validar el id con `ValueError("reserva desconocida")` |
| 6 | `AttributeError: 'CupoSemanal' object has no attribute 'registrar_equipo_oficial'` | Agregar el conjunto de equipos oficiales y usar cupo 6 para ellos | Constante `CUPO_OFICIAL` |
| 7 | `Failed: DID NOT RAISE <class 'ValueError'>` | `registrar` verifica `puede_reservar` y lanza `ValueError("cupo semanal agotado")` sin registrar | Reusar `puede_reservar` dentro de `registrar` para no duplicar la cuenta |

3. Cuando termines la lista, y no antes, corre las pruebas de aceptación:
   ```
   pytest test_aceptacion_cupos.py
   ```
4. Responde: ¿pasaron todas? Si alguna falló, ¿qué caso no estaba en tu lista? ¿Lo habrías escrito si hubieras empezado por el código?

Sí, pasaron las 8 pruebas de aceptación. No faltó ningún caso de la lista, porque las pruebas obligaron a cubrir semanas distintas, la cancelación, el cupo de equipos oficiales y que el registro rechazado no cambie el estado. Si hubiera empezado por el código, probablemente no habría probado el borde del domingo (2026-11-22 cuenta en la semana del lunes 16) ni que después del `ValueError` el estudiante sigue con 3 reservas.

5. Responde: alguna prueba de tu lista, ¿pasó apenas la escribiste, sin cambiar el código? ¿Qué hiciste con ella?

Sí: la prueba 2 (con 2 reservas todavía puede) pasó apenas agregué `registrar`, sin cambiar `puede_reservar`, porque todavía devolvía siempre `True`. La dejé, porque documenta un caso de la regla y protege el comportamiento cuando más adelante `puede_reservar` empezó a contar; pero no la conté como una prueba que dirigió un cambio, y escribí la siguiente (la de 3 reservas) para obligar al cambio real.

## Ejercicio 3: reservas recurrentes, en pareja

`recurrentes_ejercicio3.py` describe en su comentario `AgendaDeCancha` y `reservar_cada_semana`: reservar la misma franja durante varias semanas, saltando las ocupadas. No hay código ni pruebas de partida.

1. Antes de escribir código, escriban su lista de pruebas, en orden:

_(su lista)_

2. Desarrollen la funcionalidad en ping-pong: una persona escribe una prueba que falla, la otra escribe el código mínimo que la hace pasar y la siguiente prueba, cambiando de rol en cada prueba. Refactoricen con todas en verde.
3. Responde: ¿cuántas pruebas agregaron a la lista mientras trabajaban? ¿Cuál fue la primera que no se les había ocurrido?

_(tu respuesta)_

4. Responde: la regla de no usar `try`/`except` los obligó a preguntar antes de reservar (`esta_libre`, `horas_de`). ¿Qué prueba los llevó a eso?

_(tu respuesta)_

### Checklist final

- [x] Ninguna línea de código de producción se escribió sin una prueba que fallara antes.
- [x] Cada prueba falló por la razón esperada, no por un error de escritura.
- [x] El refactor se hizo con todas las pruebas en verde, y siguieron en verde.
- [x] Las pruebas de aceptación del Ejercicio 2 pasan.
- [x] Los nombres de las pruebas se leen como la especificación.

## Vuelta al debate

**Después de hoy, ¿disciplina o pérdida de tiempo? ¿En qué parte de tu sistema propio lo usarías, y en cuál no?**

Disciplina. Lo usaría en las reglas de negocio y en todo lo que tiene casos borde y números (límites, cupos, penalizaciones, cálculos de fechas), porque ahí es donde un error es fácil de cometer y caro de encontrar después. No lo usaría de forma estricta en partes exploratorias o muy visuales (prototipos de interfaz, scripts de un solo uso), donde todavía no sé qué quiero que haga y la prueba cambiaría todo el tiempo; ahí escribiría las pruebas después, cuando el comportamiento se estabilice.

## Antes de la próxima sesión

**Lectura:** [Just Say No to More End-to-End Tests (Google Testing Blog)](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html)

Las pruebas de hoy prueban una clase sola, en milisegundos. Imagina que ReservaU solo tuviera pruebas que abren el navegador, inician sesión, buscan una cancha y reservan: 300 pruebas de 40 segundos cada una, y unas cuantas que fallan una vez de cada diez sin que nada haya cambiado. ¿Qué le pasa al equipo que las mantiene?

300 pruebas de 40 segundos son 12.000 segundos, más de 3 horas y media por cada corrida: nadie las corre antes de cada cambio, la retroalimentación llega horas después y es difícil saber qué cambio rompió algo. Las pruebas inestables (que fallan una de cada diez veces sin razón) hacen que casi toda corrida tenga algún fallo falso; el equipo deja de confiar en ellas, se acostumbra a reintentar o ignorar los fallos y termina dejando pasar errores reales. Además, cuando una falla, no dice dónde está el problema (puede ser la interfaz, el inicio de sesión, la red o la base). El equipo se vuelve lento y frustrado; conviene tener muchas pruebas unitarias rápidas, menos de integración y muy pocas de punta a punta (la pirámide de pruebas).
