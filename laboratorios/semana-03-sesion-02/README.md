# Semana 3, Sesión 2: Validación de Requerimientos y Modelado del Dominio

> Objetivo de la sesión: validar los requerimientos documentados frente a un stakeholder simulado, y construir un modelo de dominio que represente las entidades, relaciones y reglas de negocio del sistema propio.

**Lectura previa de esta sesión:** [Anemic Domain Model vs. Rich Domain Model (Medium)](https://medium.com/@inzuael/anemic-domain-model-vs-rich-domain-model-78752b46098f)

**Referencia de esta sesión:** [What is Class Diagram? (Visual Paradigm)](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-class-diagram/)

Esta sesión no tiene código. Seguimos con el sistema de reservas de canchas deportivas: hoy construimos su modelo de dominio a partir de los casos de uso de la sesión anterior, usando la misma notación simplificada de la Semana 2 Sesión 1 (rectángulo con nombre, atributos y métodos; flecha "tiene un" para composición, "es un" para herencia).

## Sobre la lectura previa

Según el artículo, ¿qué se pierde exactamente cuando la lógica de una regla de negocio vive fuera de la clase a la que pertenece, en vez de dentro de ella?

Se pierde la encapsulación del comportamiento y la capacidad del objeto de garantizar que es válido por sí mismo. Es decir, cualquier código externo puede modificar el estado interno del modelo de dominio sin pasar por métodos que validen las reglas, y la misma regla termina duplicada (y a veces inconsistente) en varios servicios.

## Ejercicio 1: la misma regla, anémica y rica
Antes de que yo lo resuelva: la clase `Reserva` necesita saber si se solapa con otra reserva de la misma cancha. En un modelo anémico, ¿dónde viviría esa lógica si no dentro de `Reserva`?

En un servicio o clase aparte (por ejemplo un `ServicioDeReservas` o un helper de validación) que lee los atributos de `Reserva` uno por uno (cancha, inicio, fin) y compara las dos reservas desde afuera; `Reserva` quedaría solo con datos.

## Ejercicio 2: agregar la regla de prioridad
Antes de que yo lo resuelva: ¿qué necesita saber la clase `EquipoOficial` para poder decidir, ella misma, si tiene prioridad a una hora dada?

Necesita saber el horario límite de prioridad, es decir, hasta qué hora puede reservar con prioridad (antes de las 6pm), y la hora a la que se quiere hacer la reserva, que recibe como parámetro (`tiene_prioridad(hora)`), para ver si cumple la regla de reserva oficial.

## Ejercicio 3: modelo de dominio completo y validación
### Parte A: construir el modelo

Construye el modelo de dominio completo del sistema, con la notación de la Semana 2 Sesión 1. Como mínimo necesitas las entidades `Cancha`, `Reserva`, `Estudiante` y `EquipoOficial`, con sus relaciones. Encapsula estas dos reglas de negocio como métodos de la clase que corresponda, no como comentarios sueltos:

- Un equipo oficial tiene prioridad automática antes de las 6pm.
- Una reserva cancelada con menos de 2 horas de anticipación se registra como no-show, no como cancelación regular.

**Mi modelo de dominio:**

```
+---------------------------+        +---------------------------+
| Estudiante                |        | Cancha                    |
+---------------------------+        +---------------------------+
| id                        |        | id                        |
| nombre                    |        | nombre                    |
| correo                    |        | deporte                   |
+---------------------------+        +---------------------------+
| puede_reservar(): bool    |        | esta_libre(inicio, fin,   |
+---------------------------+        |   reservas): bool         |
       ^ es un                        +---------------------------+
       |                                         ^ tiene un
+---------------------------+                    |
| CapitanDeEquipo           |        +---------------------------+
+---------------------------+        | Reserva                   |
| equipo: EquipoOficial ----+--+     +---------------------------+
+---------------------------+  |     | cancha: Cancha            |
                               |     | solicitante: Estudiante   |
          tiene un             |     |   o EquipoOficial         |
                               v     | inicio, fin               |
+---------------------------+        | estado: Activa/Cancelada/ |
| EquipoOficial             |        |   NoShow/Completada       |
+---------------------------+        +---------------------------+
| nombre                    |        | se_solapa_con(otra): bool |
| deporte                   |        | cancelar(hora_actual)     |
| HORA_LIMITE_PRIORIDAD=18  |        | es_no_show(hora_actual):  |
+---------------------------+        |   bool                    |
| tiene_prioridad(hora):    |        | completar()               |
|   bool                    |        +---------------------------+
+---------------------------+
```

Relaciones:
- `Reserva` **tiene un** `Cancha` y **tiene un** solicitante (`Estudiante` o `EquipoOficial`).
- `CapitanDeEquipo` **es un** `Estudiante` y **tiene un** `EquipoOficial` al que representa.

Reglas de negocio encapsuladas:
- `EquipoOficial.tiene_prioridad(hora)`: retorna `True` si `hora < 18` (antes de las 6pm).
- `Reserva.cancelar(hora_actual)`: si faltan menos de 2 horas para `inicio`, cambia el estado a `NoShow`; si no, a `Cancelada`. Se apoya en `Reserva.es_no_show(hora_actual)`.
- `Reserva.se_solapa_con(otra)`: misma cancha y los intervalos `[inicio, fin)` se cruzan.

### Parte B: validar con tu pareja

Intercambia tu modelo con tu pareja. Quien recibe el modelo hace de administrador del gimnasio (el mismo rol de la Sesión 2) y le hace al autor al menos 2 preguntas de esta lista, además de cualquier otra que se le ocurra:

- ¿Qué pasa si dos equipos oficiales piden la misma cancha, el mismo horario, antes de las 6pm?
- ¿El modelo distingue quién hizo la reserva (un estudiante o un equipo oficial), o los trata igual en todos los casos?
- Si le agrego una cancha nueva mañana, ¿qué parte del modelo tengo que tocar?

Ajusta tu modelo con lo que salga de esas preguntas.

### Checklist final

- [x] Los actores de tus 3 casos de uso de la Sesión 1 (Estudiante, Capitán de equipo oficial) aparecen como entidades o roles en el modelo.
- [x] La regla de prioridad está encapsulada como método, no como comentario.
- [x] La regla de no-show está encapsulada como método.
- [x] Ninguna entidad quedó con atributos únicamente cuando en realidad debía encapsular una regla de negocio propia.

## Antes de la próxima sesión

Pregunta: en tu modelo de dominio, ¿qué clase concentra más reglas de negocio? Si tuvieras que dibujar cómo un caso de uso completo recorre esa clase paso a paso, ¿por dónde empezarías?

**Respuesta:** `Reserva` concentra más reglas (solapamiento, cancelación y no-show, estados). Empezaría por el actor que dispara el caso de uso (el estudiante o el capitán que pide reservar), seguiría el flujo principal paso a paso hasta el momento en que se crea o se cancela la `Reserva`, y ahí mostraría qué métodos se le invocan (`se_solapa_con`, `cancelar`) y a qué otras entidades consulta (`EquipoOficial.tiene_prioridad`).
