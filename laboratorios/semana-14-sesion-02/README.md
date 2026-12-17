# Semana 14, Sesión 2: Testing de software: unitario, integración y end-to-end

> Objetivo de la sesión: clasificar una prueba como unitaria, de integración o end-to-end, y justificar la proporción de cada tipo según la pirámide de testing para el sistema propio.

**Lectura previa de esta sesión:** [Just Say No to More End-to-End Tests (Google Testing Blog)](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html)

**Referencia de esta sesión:** [Testing in .NET (Microsoft Learn)](https://learn.microsoft.com/en-us/dotnet/core/testing/)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-14-sesion-02
```

Hoy ReservaU tiene sus capas completas, en pequeño:

- `dominio.py`: las reglas de la sesión pasada (el cupo semanal y los puntos por cancelar). No se modifica.
- `repositorio.py`: `RepositorioSQLite`, que guarda en una base SQLite de verdad (`sqlite3`, de la biblioteca estándar), y `RepositorioEnMemoria`, un doble de prueba con los mismos métodos.
- `servicio.py`: `ServicioDeReservas`, que aplica las reglas sobre el repositorio que se le pase.
- `api.py`: la API simulada, como en la Semana 10.
- `entorno_e2e.py`: `NavegadorSimulado`, que usa ReservaU completo como una persona desde el navegador. Como una prueba de punta a punta de verdad, cada acción tarda, y de vez en cuando falla por algo ajeno a ReservaU. No se modifica.
- `test_suite_heredada.py`: la suite que dejó el equipo anterior. No se modifica.

Corre cada archivo de prueba por separado, con `--durations=0` para ver cuánto tarda cada prueba.

## Respuesta sobre la lectura

Según el artículo, ¿qué le pasó al equipo del ejemplo en los días antes de su entrega? ¿Qué tres propiedades tiene que tener un buen ciclo de retroalimentación, y qué tipo de prueba las cumple mejor?

En el ejemplo, el equipo confió en pruebas de punta a punta que corrían de noche: en los días antes de la entrega se encontraban fallas cada mañana, tardaban horas en averiguar la causa (muchas eran de otros equipos o de la infraestructura, no del producto), las pruebas inestables daban falsas alarmas y, aunque arreglaban errores, aparecían otros; la entrega se atrasó. Un buen ciclo de retroalimentación tiene que ser **rápido**, **confiable** (sin fallos aleatorios) y tiene que **aislar la falla** (decir exactamente dónde está el error). Las pruebas unitarias son las que mejor cumplen las tres; por eso proponen una pirámide con muchas unitarias, menos de integración y pocas de punta a punta.

## Respuesta sobre la pregunta de la sesión pasada

Si ReservaU solo tuviera pruebas que abren el navegador, inician sesión y reservan, 300 pruebas de 40 segundos y algunas que fallan una vez de cada diez sin que nada cambie, ¿qué le pasa al equipo que las mantiene?

Correrlas tarda más de 3 horas (300 × 40 s), así que nadie las corre antes de cada cambio y los errores se descubren tarde. Las pruebas inestables hacen que casi siempre falle alguna sin motivo, el equipo deja de confiar en ellas y empieza a ignorar los fallos, incluidos los reales. Y cuando una falla, no dice dónde está el problema. El equipo se vuelve lento y frustrado, y pasa más tiempo manteniendo las pruebas que el producto.

## Ejercicio 1: la suite heredada

Este ejercicio se resuelve en vivo: primero sobre `test_suite_heredada.py`, después sobre `test_rapidas_ejercicio1.py`, que empieza vacío.

Antes de que se muestre cada resultado, responde:

**Respuesta 1:** clasifica las 12 pruebas de la suite heredada: ¿cuántas son unitarias, cuántas de integración y cuántas de punta a punta? ¿Qué forma tiene esa suite?

Son 2 unitarias (`test_la_semana_va_de_lunes_a_domingo` y `test_los_tramos_de_puntos`), 0 de integración y 10 de punta a punta (todas las que usan `NavegadorSimulado`). Es una pirámide invertida (un cono de helado): casi todo arriba, en las pruebas lentas, y casi nada en la base.

**Respuesta 2:** ¿cuánto crees que tarda la suite completa? Si la corres cinco veces sin cambiar nada, ¿cuántas veces pasa entera?

Tarda unos 11 segundos (cada acción del navegador tarda 0.2 s y cada inicio de sesión 0.4 s). La corrí cinco veces sin cambiar nada: pasó entera 4 veces y una vez falló una prueba con `ErrorDelEntorno: tiempo de espera agotado`, por una falla ajena a ReservaU.

**Respuesta 3:** con la suite repartida en la pirámide, introduzco un error en `contar_en_semana` (deja de filtrar por semana). ¿Qué prueba falla en la suite heredada, y qué dice su mensaje? ¿Y en la nueva?

En la suite heredada falla `test_otra_semana_tiene_cupo_nuevo` con `assert 409 == 201`: dice que la API rechazó una reserva, pero no dice por qué ni en qué capa está el error (podría ser el navegador, la API, el servicio o la base). En la nueva falla `test_sqlite_otra_semana_tiene_cupo_nuevo` con `assert 3 == 0` en `contar_en_semana` de la semana del 23, y en el contrato `test_contar_en_semana[sqlite]` (pasa con `[memoria]`): apunta directo a `RepositorioSQLite.contar_en_semana`, y falla en un segundo en vez de 11.

**Lo que midió la suite:**

| Suite | Pruebas | Unitarias | Integración | Punta a punta | Tiempo |
|---|---|---|---|---|---|
| Heredada | 12 | 2 | 0 | 10 | ~10.9 s (y 1 de 5 corridas falló por el entorno) |
| Nueva | 16 | 10 | 5 | 1 | ~1.05 s (1 s es la de punta a punta) |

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

## Ejercicio 2: el contrato del doble

`test_contrato_repositorio_ejercicio2.py` corre cada prueba dos veces: una con `RepositorioEnMemoria` y otra con `RepositorioSQLite` (la fixture `repositorio` tiene dos parámetros, y `tmp_path` le da a cada prueba una carpeta nueva para su base). La primera prueba ya está escrita.

1. Escribe las cuatro pruebas de los `TODO`.
2. Corre el archivo con `-v`: cada prueba aparece dos veces, `[memoria]` y `[sqlite]`.
   ```
   pytest test_contrato_repositorio_ejercicio2.py -v
   ```
3. Responde: ¿de qué tipo son estas pruebas cuando corren con `[sqlite]`? ¿Y con `[memoria]`?

Con `[sqlite]` son pruebas de integración: ejercitan el código junto con una base SQLite real en un archivo (`tmp_path`), incluido el SQL. Con `[memoria]` son pruebas unitarias del doble: no tocan base de datos ni disco y corren en milisegundos. La misma prueba verifica que los dos cumplan el mismo contrato.

4. Responde: las pruebas unitarias del servicio usan `RepositorioEnMemoria`. ¿Qué podría pasar si el doble se comportara distinto de SQLite en algo que estas pruebas no cubren?

Las pruebas unitarias del servicio pasarían con el doble pero el sistema real fallaría en producción: estarían probando un comportamiento que la base real no tiene. Es exactamente lo que pasó con `borrar`: en memoria borra solo esa reserva, pero `RepositorioSQLite` borraba todas las del estudiante; todas las pruebas unitarias de `cancelar` pasaban y el error estaba ahí. Por eso cada comportamiento del que depende el servicio debería tener una prueba de contrato que corra con los dos.

## Ejercicio 3: las pruebas de cancelar

`ServicioDeReservas.cancelar` borra la reserva y suma los puntos que corresponden. La suite heredada lo prueba de punta a punta, y pasa. Esta vez no hay pruebas de partida.

1. Escribe en `test_cancelar_ejercicio3.py` un conjunto balanceado de pruebas de `cancelar`: decide cuáles son unitarias (el servicio con el doble), cuáles de integración (con `RepositorioSQLite(":memory:")`) y si hace falta alguna de punta a punta.
2. Corre tus pruebas. Si alguna falla, encuentra el error en el código de ReservaU (no en tu prueba) y corrígelo.
3. Clasifica tus pruebas:

| Prueba | Tipo | Qué parte de ReservaU ejecuta de verdad | Cuánto tarda |
|---|---|---|---|
| `test_cancelar_elimina_reserva` | Unitaria | `ServicioDeReservas.cancelar` con `RepositorioEnMemoria` | < 5 ms |
| `test_cancelar_tarde_suma_dos_puntos` | Unitaria | `cancelar` y `puntos_por_cancelar` (tramo de menos de 2 horas), con el doble | < 5 ms |
| `test_cancelar_suma_un_punto` | Unitaria | `cancelar` y el tramo de 2 a 24 horas, con el doble | < 5 ms |
| `test_cancelar_con_tiempo_no_suma_puntos` | Unitaria | `cancelar` y el tramo de 24 horas o más, con el doble | < 5 ms |
| `test_cancelar_reserva_desconocida` | Unitaria | La validación de `cancelar` (`ValueError`) | < 5 ms |
| `test_cancelar_no_elimina_otras_reservas` | Unitaria | `cancelar` con dos reservas del mismo estudiante, con el doble | < 5 ms |
| `test_cancelar_sqlite_no_elimina_otras_reservas` | Integración | Servicio + `RepositorioSQLite(":memory:")`: `borrar`, `buscar` y `sumar_puntos` con SQL real | < 5 ms |
| `test_cancelar_sqlite_libera_un_solo_cupo` | Integración | Servicio + SQLite: `borrar` y `contar_en_semana` con SQL real | < 5 ms |
| (ninguna de punta a punta nueva) | Punta a punta | El recorrido completo ya lo cubre `test_reservar_cancelar_ver_puntos` del Ejercicio 1 | ~1 s |

4. Responde: ¿encontraste un error? ¿Qué tipo de prueba lo encontró? ¿Por qué no lo encontraron las pruebas unitarias ni la suite heredada?

Sí: `RepositorioSQLite.borrar` borraba todas las reservas del estudiante dueño de la reserva (`DELETE ... WHERE estudiante = (SELECT estudiante ... WHERE id = ?)`) en vez de solo esa. Lo corregí a `DELETE FROM reservas WHERE id = ?`. Lo encontraron las pruebas de integración con SQLite (`test_cancelar_sqlite_no_elimina_otras_reservas` y `test_cancelar_sqlite_libera_un_solo_cupo`). Las unitarias no, porque usan `RepositorioEnMemoria`, cuyo `borrar` sí funciona bien: el error vivía en el SQL, que el doble no ejecuta. La suite heredada tampoco, porque sus pruebas de cancelar tienen una sola reserva (borrar "todas" o "una" da lo mismo), y en `test_cancelar_libera_el_cupo` borrar las tres reservas también deja cupo, así que la prueba pasa por la razón equivocada.

5. Responde: para tu sistema propio, ¿en qué proporción repartirías las pruebas? Justifícalo con lo que mediste hoy, no con el 70/20/10.

Repartiría más o menos 60% unitarias, 35% integración y 5% punta a punta (por ejemplo, 12 unitarias, 7 de integración y 1 de punta a punta por cada 20). Lo justifico con lo de hoy: las unitarias y las de integración con SQLite en memoria tardan menos de 5 ms cada una, mientras que una sola de punta a punta tarda 1 s y una de cada cinco corridas de la suite heredada falló sin motivo; con 10 pruebas de punta a punta la suite tardaba 11 s y no ubicaba los errores. Pero le doy más peso que el 70/20/10 a la integración, porque el único error real que encontré hoy (`borrar` en SQLite) solo lo vieron las pruebas de integración y de contrato: los dobles en memoria no ejecutan el SQL. La de punta a punta la dejo para comprobar que todas las piezas están conectadas.

### Checklist final

- [x] Cada prueba tiene un nombre que dice qué comportamiento comprueba.
- [x] Ninguna prueba unitaria abre una base de datos ni el navegador.
- [x] Las pruebas de contrato pasan con los dos repositorios.
- [x] El error de `cancelar` está corregido, y una prueba lo atraparía si volviera.
- [x] La suite nueva tarda una fracción de la heredada y cubre lo mismo.

## Antes de la próxima sesión

**Lectura:** [Continuous Integration (Martin Fowler)](https://martinfowler.com/articles/continuousIntegration.html)

Hoy la suite rápida tarda alrededor de un segundo. Imagina un equipo de seis personas que trabajan cada una en su rama durante un mes, y que juntan todo el último día: tres días de conflictos de fusión, y pruebas que pasaban en cada rama y fallan juntas. ¿Qué cambiarías en la forma de trabajar, y qué tendría que pasar automáticamente cada vez que alguien sube un cambio?

Cambiaría a integración continua: ramas cortas (de horas o pocos días, no de un mes) que se integran a `main` al menos una vez al día, en cambios pequeños, para que los conflictos sean chicos y se resuelvan cuando todavía es fácil. Cada vez que alguien sube un cambio (push o pull request), un servidor de CI tendría que construir el proyecto en un ambiente limpio y correr automáticamente toda la suite rápida (unitarias e integración, que tarda alrededor de un segundo) y, si pasa, las de punta a punta; si algo falla, avisar de inmediato y no permitir la fusión hasta que esté en verde. Así las pruebas que fallan "juntas" se detectan el mismo día en que se introduce el problema.
