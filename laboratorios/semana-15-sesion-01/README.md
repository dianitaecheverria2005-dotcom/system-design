# Semana 15, Sesión 1: DevOps: integración y despliegue continuo (CI/CD)

> Objetivo de la sesión: diseñar un pipeline de CI/CD que ejecute las pruebas automáticamente en cada cambio, y explicar qué riesgo reduce integrar código con frecuencia frente a integrarlo una vez al mes.

**Lectura previa de esta sesión:** [Continuous Integration (Martin Fowler)](https://martinfowler.com/articles/continuousIntegration.html)

**Referencia de esta sesión:** [GitHub Actions documentation (GitHub)](https://docs.github.com/en/actions)

## Antes de empezar

Sincroniza tu fork y entra a esta carpeta:

```
cd laboratorios/semana-15-sesion-01
```

ReservaU es el de la sesión pasada, ya con el error de `borrar` corregido: `dominio.py`, `repositorio.py`, `servicio.py`, `api.py`, `entorno_e2e.py` y `test_reservau.py`, con las 13 pruebas de la pirámide. La de punta a punta está marcada con `@pytest.mark.e2e`, así que se puede correr sola o dejar fuera:

```
pytest -v
pytest -m "not e2e" -v
pytest -m e2e -v
```

Ninguno de estos archivos se modifica hoy. Lo nuevo son los workflows de GitHub Actions: `ejercicio1_ci.yml` y `ejercicio2_ci.yml`. GitHub solo lee los workflows de la carpeta `.github/workflows/` en la raíz del repositorio, así que cada ejercicio empieza copiando su archivo ahí.

En tu fork, GitHub Actions viene apagado. Actívalo una vez: en la página de tu fork, pestaña **Actions**, presiona "I understand my workflows, go ahead and enable them".

## Respuesta sobre la lectura

Según Fowler, ¿por qué integrar una vez al mes duele más que integrar todos los días? ¿Qué es un conflicto semántico, y por qué el control de versiones no lo detecta?

Porque el esfuerzo de integrar crece más rápido que la cantidad de código que se junta: el doble de cambios puede costar unas cuatro veces más integrarlos. Con integraciones espaciadas, las fusiones se vuelven impredecibles, aparecen errores sutiles que tardan días en encontrarse y los conflictos se descubren tarde, cuando ya hay mucho código encima que depende de ellos. Integrando todos los días, cada fusión es pequeña y los conflictos se ven y se arreglan mientras el código está fresco. Un conflicto semántico es un conflicto en lo que el código *hace*, no en el texto: por ejemplo, un compañero renombra o cambia el comportamiento de una función mientras yo la llamo desde código nuevo. El control de versiones solo detecta conflictos textuales (dos personas que cambian las mismas líneas), así que esa fusión "se ve" limpia aunque el programa quede roto; solo una buena suite de pruebas que corra al integrar lo detecta.

## Respuesta sobre la pregunta de la sesión pasada

Seis personas trabajan cada una en su rama durante un mes y juntan todo el último día. ¿Qué cambiarías en la forma de trabajar, y qué tendría que pasar automáticamente cada vez que alguien sube un cambio?

Integraría todos los días: ramas cortas y cambios pequeños que se fusionan a `main` al menos una vez al día, en lugar de un mes en cada rama. Y cada vez que alguien sube un cambio (push o pull request) un servidor de CI tendría que bajar el código en un ambiente limpio, instalar las dependencias y correr toda la suite de pruebas automáticamente, mostrando el resultado junto al commit, y bloquear la fusión si algo falla.

## Ejercicio 1: las pruebas en cada push

Este ejercicio se resuelve en vivo. Copia el archivo a `.github/workflows/` y resuélvelo ahí:

```
mkdir -p .github/workflows
cp laboratorios/semana-15-sesion-01/ejercicio1_ci.yml .github/workflows/
```

Desde la raíz del repositorio. El archivo ya es un workflow válido, con 3 `TODO`: cuándo corre, qué Python instala y qué comando corre las pruebas.

**Respuesta 1 (TODO 1):** el workflow de partida tiene `on: workflow_dispatch`. Si haces push así, ¿qué pasa en la pestaña Actions? ¿Quién corre las pruebas?

No pasa nada: con solo `workflow_dispatch` el workflow no se dispara con un push; aparece en la pestaña Actions con el botón "Run workflow", pero no se ejecuta solo. Nadie corre las pruebas automáticamente: solo se corren si alguien entra y lo lanza a mano (o cada persona en su máquina).

**Respuesta 2 (TODO 3):** el último paso de partida es `echo "Aqui van las pruebas"`. Si lo corres a mano desde la pestaña Actions, ¿de qué color queda el check? ¿Qué comprobó?

Queda en verde, porque `echo` siempre termina con código 0. Pero no comprobó nada de ReservaU: solo que GitHub pudo bajar el código, instalar las dependencias e imprimir un texto. Es un verde falso.

**Respuesta 3:** con el workflow resuelto, hago push de un cambio que pone `CUPO_SEMANAL = 2` en `dominio.py`. Antes de mirar: ¿qué prueba falla, y qué dice GitHub junto al commit?

Fallan las pruebas que dependen del cupo de 3: `test_la_cuarta_reserva_de_la_semana_se_rechaza`, `test_otra_semana_tiene_cupo_nuevo`, `test_el_cupo_es_de_cada_estudiante` y `test_cancelar_libera_el_cupo` (lo comprobé localmente: 4 fallan con `ValueError: cupo semanal agotado`, porque la tercera reserva ya se rechaza). Junto al commit GitHub muestra una X roja: el check "ReservaU, ejercicio 1 / pruebas" falló ("Process completed with exit code 1").

**Pega el enlace a una ejecución en verde y a una en rojo de tu fork:**

- En verde: https://github.com/dianitaecheverria2005-dotcom/system-design/actions/runs/47141324070
- En rojo: _(pendiente: hacer push de un commit con `CUPO_SEMANAL = 2` y pegar aquí el enlace de esa ejecución)_

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

_(tu voto)_

**Tu razonamiento:**

_(tu respuesta)_

## Ejercicio 2: el pipeline en dos etapas

Solo o en pareja. Copia el archivo como en el Ejercicio 1:

```
cp laboratorios/semana-15-sesion-01/ejercicio2_ci.yml .github/workflows/
```

Tiene la etapa `rapidas` y 3 `TODO`: cuándo corre, qué pruebas corre `rapidas`, y una segunda etapa, `punta_a_punta`, que solo corre si `rapidas` terminó bien. Antes de hacer push, revisa tu archivo:

```
python laboratorios/semana-15-sesion-01/comprobar_ci.py .github/workflows/ejercicio2_ci.yml
```

Cuando los tres `TODO` digan `OK`, haz push y mira el grafo del workflow en la pestaña Actions.

**Respuesta 1:** ¿cuánto tardó cada etapa? Si `rapidas` falla, ¿cuánto esperas para saberlo, comparado con el Ejercicio 1?

En la ejecución https://github.com/dianitaecheverria2005-dotcom/system-design/actions/runs/47143533015 cada etapa tardó unos 20 s (`rapidas` 20 s y `punta_a_punta` 20 s, 45 s en total, porque la segunda espera a que termine la primera). Si `rapidas` falla, lo sé en esos ~20 s y la etapa de punta a punta ni siquiera arranca. En el Ejercicio 1 todo corre en un solo trabajo, así que el tiempo es parecido (la mayor parte es preparar la máquina e instalar Python); la ventaja aparece cuando las pruebas de punta a punta son lentas: con dos etapas el fallo de una prueba rápida se ve sin esperar a las lentas, y no se gastan minutos en ellas.

**Respuesta 2:** cuando el Ejercicio 2 queda en verde, borra `.github/workflows/ejercicio1_ci.yml` y haz push. ¿Por qué tener los dos workflows activos haría correr las mismas pruebas dos veces?

Porque los dos se disparan con el mismo evento (push o pull request que toque `laboratorios/semana-15-sesion-01/**`) y los dos corren la misma suite de ReservaU: el Ejercicio 1 todas las pruebas juntas y el Ejercicio 2 las mismas, separadas en dos etapas. Cada push produciría dos ejecuciones con las mismas pruebas, gastando minutos de CI y mostrando dos checks por commit. Por eso borré `.github/workflows/ejercicio1_ci.yml` y quedó solo el del Ejercicio 2.

**Si terminas antes:** la prueba de punta a punta falla una vez de cada cien acciones por algo ajeno a ReservaU. Si falla en `main` por esa razón, ¿qué debería hacer el equipo: volver a correrla, quitarla del pipeline o arreglarla? ¿Qué le pasa a un equipo que se acostumbra a volver a correr hasta que quede verde?

Lo inmediato puede ser volver a correrla para desbloquear `main`, pero lo correcto es arreglarla: la prueba no debería depender de algo ajeno a ReservaU (aislar el entorno, simular la red o el servicio vecino, usar esperas con reintentos controlados), o bajarla de nivel a una prueba de integración si no es necesaria de punta a punta. Quitarla del pipeline sin reemplazo deja ese recorrido sin cubrir. Un equipo que se acostumbra a volver a correr hasta que quede verde deja de confiar en el pipeline: trata cualquier rojo como "seguro es la prueba inestable", y un día un error real pasa a producción escondido entre las falsas alarmas; además, pierde tiempo esperando reintentos.

## Ejercicio 3: CI/CD de tu ReservaU

Trabajas sobre el ReservaU de tu Proyecto Final, en la carpeta de tu fork donde lo tienes. Esta vez no hay archivo de partida.

### Entregable 1: `.github/workflows/reservau.yml`

Un workflow que, en cada push y en cada pull request que toque tu ReservaU, corra sus pruebas en al menos dos etapas (las rápidas primero), y una etapa de entrega que, solo en un push a `main` y solo si las pruebas pasaron, construya la imagen de Docker de ReservaU, la pruebe con `docker run` y la publique en GitHub Container Registry (`ghcr.io/<tu-usuario>/reservau`), etiquetada con el commit. Para publicar, la etapa necesita `permissions: packages: write` y la acción `docker/login-action` con `secrets.GITHUB_TOKEN`.

### Entregable 2: el `Dockerfile` de tu ReservaU

En la carpeta de tu ReservaU. Al correr la imagen sin argumentos, ejecuta algo que termina con código 0 si ReservaU funciona y distinto de 0 si no: tu `simulacion.py` del PSet 1, o una versión nueva.

**Pega el enlace a la ejecución donde corrieron las tres etapas, y el de la imagen publicada (pestaña Packages de tu perfil):**

_(los enlaces)_

**¿Qué hace tu pipeline con un pull request, y qué hace con un push a `main`? ¿Por qué no publica la imagen desde un pull request?**

_(tu respuesta)_

**Tu pipeline, ¿es entrega continua o despliegue continuo? ¿Qué le faltaría para ser el otro?**

_(tu respuesta)_

### Checklist final

- [ ] Las pruebas de tu ReservaU corren solas en cada push y en cada pull request.
- [ ] Las pruebas rápidas corren primero; las lentas, solo si las rápidas pasaron.
- [ ] La imagen se publica solo desde `main` y solo si todas las pruebas pasaron.
- [ ] La imagen se prueba con `docker run` antes de publicarse.
- [ ] Un commit que rompe una prueba deja una X roja y no publica nada.

## Antes de la próxima sesión

**Lectura:** [The System Design Interview Trap: Why Engineers Fail and How to Succeed (Medium)](https://medium.com/@fahimulhaq/the-system-design-interview-trap-why-engineers-fail-and-how-to-succeed-a3984b16c35c)

En una entrevista te dicen: "diseña ReservaU para un millón de estudiantes". Tienes 40 minutos. ¿Qué es lo primero que dices, antes de dibujar nada?

Lo primero es preguntar y acotar el problema: aclarar los requerimientos funcionales (qué se reserva, quiénes reservan, cancelaciones, lista de espera, prioridades de equipos oficiales) y los no funcionales (cuántos usuarios activos al día y en el pico de inscripciones, cuántas reservas por segundo, latencia aceptable, consistencia: que no haya doble reserva, disponibilidad). Con esos números hago una estimación rápida de carga y almacenamiento, y recién ahí propongo un diseño de alto nivel.
