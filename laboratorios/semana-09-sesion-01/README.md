# Semana 9, Sesión 1: Bases de datos a escala: replicación y particionamiento (sharding)

> Objetivo de la sesión: elegir una estrategia de sharding y de replicación para una base de datos que ya no cabe ni responde en un solo nodo, justificando la clave de partición elegida.

**Lectura previa de esta sesión:** [Database Sharding (PlanetScale)](https://planetscale.com/blog/database-sharding)

**Referencia de esta sesión:** [Sharding (MongoDB Manual)](https://www.mongodb.com/docs/manual/sharding/)

## Antes de empezar

Entra a esta carpeta:

```
cd laboratorios/semana-09-sesion-01
```

`datos_reservas.py` trae 1000 reservas de ReservaU, siempre las mismas, repartidas entre 4 campus y 300 estudiantes, y la función `hash_estable(texto)`. `base_replicada.py` simula una base con una primaria y una réplica, con replicación asincrónica. Los dos archivos ya están completos: no los modifiques.

## Respuesta sobre la lectura

Según el artículo, ¿qué es un shard, y qué decide la clave de partición? ¿Qué le pasa a un sistema cuando la mayoría de las filas terminan en el mismo shard?

Un shard es una partición de los datos: un subconjunto de las filas de una tabla que vive en su propio servidor de base de datos, de modo que la tabla completa queda repartida entre varios nodos. La clave de partición (shard key) es la columna o columnas cuyo valor decide en qué shard vive cada fila. Si la mayoría de las filas caen en el mismo shard, se forma un *hotspot*: ese nodo recibe casi toda la carga y el almacenamiento, se satura mientras los demás quedan ociosos, y el sistema pierde el beneficio del sharding.

## Respuesta sobre el caso de apertura

La tabla de reservas de ReservaU creció de 10 mil a 500 millones de filas, con tres servidores de aplicación contra la misma base. ¿Qué se rompe primero, y por qué ya no alcanza con un servidor de base de datos más grande?

Se rompe primero la base de datos única: con 500 millones de filas las consultas e índices se vuelven lentos, las escrituras de los tres servidores compiten por la misma máquina (CPU, disco, locks) y el almacenamiento crece sin parar. Un servidor más grande solo posterga el problema: tiene un techo físico y de costo, y sigue siendo un punto único de falla. Hace falta repartir la carga entre varios nodos: réplicas para lecturas y shards para datos y escrituras.

## Ejercicio 1: Un shard por campus

Este ejercicio se resuelve en vivo, sobre `sharding_por_campus_ejercicio1.py`. Antes de que se muestre el resultado, responde:

**Respuesta 1:** el Campus Norte tiene 10 de las 17 canchas. ¿Cuántas de las 1000 reservas esperas que caigan en el shard del Campus Norte?

Unas 600 (aproximadamente 10/17 ≈ 59%, alrededor de 590). Al correrlo, el conteo es `[600, 200, 150, 50]`: el shard del Campus Norte tiene 600 de las 1000 reservas.

**Respuesta 2:** con un shard por campus, ¿cuántos shards hay que consultar para mostrar la disponibilidad de una cancha del Campus Sur? ¿Y para mostrarle a una estudiante todas sus reservas, si reservó en dos campus distintos?

Para la disponibilidad de una cancha del Campus Sur basta con un shard (el del Campus Sur), porque la clave de partición es el campus. Para las reservas de una estudiante que reservó en dos campus hay que consultar todos los shards (4), porque no sé de antemano en qué campus reservó; como mínimo dos, pero el sistema no tiene cómo saber cuáles sin preguntar a todos.

## Ejercicio 2: Sharding por hash del estudiante

Ahora te toca a ti. `cluster_por_hash_ejercicio2.py` trae la clase `ClusterPorHash`, con la lista de shards ya creada en `__init__`, y sus métodos sin terminar.

1. Completa `shard_de`, `insertar` y `tamanos`.
2. Completa `reservas_de_estudiante` (consulta dirigida) y `reservas_de_cancha`. Las dos devuelven una tupla con las reservas encontradas y la cantidad de shards que tuviste que revisar.
3. Completa `fraccion_que_cambia_de_shard(claves, shards_antes, shards_despues)`.
4. Corre las pruebas:
   ```
   pytest test_cluster_por_hash_ejercicio2.py
   ```
5. Responde: ¿qué fracción de los estudiantes cambia de shard al pasar de 4 a 5 shards? ¿Qué tendría que hacer ReservaU con sus reservas en ese momento?

Cambia de shard el 78,7% de los estudiantes (`0.7866...`, 236 de 300). ReservaU tendría que hacer un *resharding*: migrar físicamente las reservas de esos estudiantes a su nuevo shard, manteniendo el servicio funcionando mientras tanto (copiar, escribir en ambos lados durante la migración y luego cambiar el ruteo). Por eso con hash y módulo agregar un shard es muy costoso; el hashing consistente reduce lo que se mueve a aproximadamente 1/5.

6. Responde: compara el reparto por campus del Ejercicio 1 con el reparto por hash del estudiante. Propón la clave de partición que usarías para las reservas de ReservaU y justifícala con dos criterios: qué tan parejo reparte, y cuál de sus consultas frecuentes queda dirigida y cuál queda en scatter-gather. La consulta más frecuente de ReservaU es la disponibilidad de una cancha en una fecha.

- **Por campus:** reparte muy disparejo (`[600, 200, 150, 50]`: el Campus Norte concentra el 60% y es un hotspot). La disponibilidad de una cancha queda dirigida (un solo shard), pero "mis reservas" de un estudiante queda en scatter-gather.
- **Por hash del estudiante:** reparte parejo (`[239, 261, 246, 254]`), y "mis reservas" queda dirigida, pero la disponibilidad de una cancha queda en scatter-gather (hay que consultar los 4 shards).

Propongo como clave de partición el **hash de (campus + cancha)**. Reparte bastante mejor que el campus solo (las 17 canchas se distribuyen entre los shards en lugar de que un campus entero caiga en uno) y deja dirigida la consulta más frecuente, la disponibilidad de una cancha en una fecha, porque todas las reservas de esa cancha viven en el mismo shard. Además, la verificación de doble reserva ocurre dentro de un solo shard. La consulta "mis reservas" queda en scatter-gather, pero es mucho menos frecuente (y se puede apoyar en un índice secundario por estudiante o en una caché). Si una cancha llegara a ser muy popular, el reparto podría afinarse agregando la fecha a la clave.

## Ejercicio 3: Primaria o réplica, lectura por lectura

El ejercicio más exigente de los tres. `servicio_replicado_ejercicio3.py` trae la clase `ServicioDeReservasReplicado`, que trabaja sobre una `BaseReplicada`. `reservar(...)` ya está completo y escribe siempre en la primaria. Cada lectura tiene que pasar por `self.base.leer_de_primaria()` o `self.base.leer_de_replica()`: las pruebas cuentan dónde leíste.

1. Completa `cancha_disponible(...)`, `mis_reservas(...)` y `ocupacion_del_campus(...)`. Para cada uno, decide de qué nodo leer. `mis_reservas(...)` tiene que cumplir la garantía de leer lo que uno mismo escribió, usando `self.base.tiene_escrituras_pendientes_de(...)`.
2. Corre las pruebas:
   ```
   pytest test_servicio_replicado_ejercicio3.py
   ```
3. Responde: si `cancha_disponible(...)` leyera de la réplica, ¿qué prueba falla, y qué le pasaría a dos estudiantes que reservan la misma cancha con dos segundos de diferencia?

Falla `test_no_acepta_dos_reservas_del_mismo_horario_antes_de_replicar` (y también `test_sin_escrituras_pendientes_mis_reservas_lee_de_la_replica`, porque cambia el conteo de lecturas en la réplica). Si la replicación todavía no llegó, la réplica no tiene la primera reserva: el segundo estudiante vería la cancha libre y el sistema aceptaría las dos reservas del mismo horario, una doble reserva. Por eso esa decisión debe leer de la primaria.

### Checklist final

- [x] `ClusterPorHash.reservas_de_estudiante` revisa un solo shard.
- [x] `ClusterPorHash.reservas_de_cancha` revisa todos los shards y no pierde ninguna reserva.
- [x] `cancha_disponible` nunca decide con un dato que pueda estar desactualizado.
- [x] `mis_reservas` lee de la réplica salvo cuando el propio estudiante tiene escrituras pendientes de replicar.
- [x] Los tests de los tres ejercicios pasan.

## Antes de la próxima sesión

**Lectura:** [Top caching strategies (ByteByteGo)](https://blog.bytebytego.com/p/top-caching-strategies)

En ReservaU, la disponibilidad de una cancha se consulta muchas más veces de las que alguien reserva. ¿Por qué ir a la base de datos en cada consulta, si la respuesta casi nunca cambia entre una y otra?

No tiene sentido: cada consulta repetida gasta tiempo de red y carga en la base para obtener la misma respuesta. Conviene guardar la disponibilidad en una caché en memoria (por ejemplo Redis), responder desde ahí la mayoría de las veces y solo ir a la base cuando el dato no está o se invalidó (por ejemplo, al crear o cancelar una reserva de esa cancha, o al vencer un TTL).
