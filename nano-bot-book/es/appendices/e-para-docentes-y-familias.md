# Apéndice E · Para docentes y familias
<!-- nav -->
[← D · Respuestas](d-respuestas.md) · [Índice](../README.md) · [F · Programar en VS Code →](f-vs-code.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/e-teachers-and-parents.md sha256:55a5c24330cb -->

Este apéndice es para el adulto que acompaña. No necesitas saber programar
para usar este libro con alguien que aprende. Necesitas tener curiosidad
junto con esa persona, y aguantarte las ganas de dar las respuestas
demasiado rápido.

## Qué es el libro

Veinte capítulos que enseñan Python desde cero, más o menos una idea por
capítulo. Cada idea se usa de inmediato en un mapa pequeño de la Academy de
nano-bot, donde el código de quien aprende controla un enjambre de robots
diminutos. Cada capítulo termina con una **caza de errores** (un archivo
con exactamente un error) y un **reto**, con las respuestas en el
apéndice D.

| Parte | Capítulos | Lo que se sabe hacer al final |
|---|---|---|
| 1 · Hola, enjambre | 0–4 | Dar órdenes, usar variables y cuentas, entender que el código se ejecuta en cada turno, tomar decisiones con `if` |
| 2 · Pensar con anticipación | 5–9 | Usar listas y ciclos, escribir funciones, recordar el estado entre turnos |
| 3 · Un equipo entero | 10–13 | Manejar muchos bots con diccionarios, reaccionar a un mundo que cambia, buscar |
| 4 · La partida de verdad | 14–19 | Escribir, depurar, medir y mejorar una estrategia completa; escribir una clase |

**Edades.** Escrito para más o menos 10 años en adelante. A los más
chicos les va muy bien con un adulto leyendo al lado; los adolescentes
mayores y los adultos pueden ir más rápido. El libro nunca habla con
condescendencia, así que también es para adultos que empiezan.

## Prepararse

- **Una computadora por estudiante, o por pareja.** Las parejas funcionan
  muy bien (ver más abajo). nano-bot funciona en Windows, macOS y Linux; el
  capítulo 0 tiene los pasos de instalación. Pruébalo tú el día anterior.
- **Cada ejemplo se abre con un solo comando**, escrito arriba de su
  archivo y en el capítulo:
  `./run.sh --book nano-bot-book/es/code/ch01/primera_orden.py` (en
  Windows, `run --book nano-bot-book/es/code/ch01/primera_orden.py`). Se
  abre en su mapa con las metas a la vista. Los ejemplos del libro nunca
  cambian los archivos ni el progreso de la Academy de quien aprende, así
  que no se puede «romper» nada.
- **VS Code es opcional.** El juego tiene su propio editor. El apéndice F
  prepara VS Code para quienes ya son mayores y quieren autocompletado.

## Una sesión

La mayoría de los capítulos caben en una sesión de 45 a 60 minutos. Los
capítulos 9, 15, 16 y 17 son más grandes: planifica dos sesiones para cada
uno.

1. **La historia (2 min).** Lean juntos el comienzo. ¿Cuál es la misión?
2. **La idea (10 min).** Lean la idea principal. Pide que la explique con
   sus propias palabras, a ti, a un juguete o a un hermano.
3. **Ejecutar, después predecir (20 min).** Ejecuten el ejemplo. En cada
   *Pruébalo*, **pide una predicción antes de apretar Run**. Escríbela.
   Este es el hábito más útil de todo el libro.
4. **Caza de errores (10 min).** Deja que le cueste un poco. La pista del
   informe del error casi siempre apunta directo al problema.
5. **Reto (el resto, o de tarea).** No pasa nada si no lo termina.
6. **Repaso (3 min).** Lean en voz alta *Lo que aprendiste*. ¿Qué te
   sorprendió?

## Qué observar

**Buenas señales** (celébralas en voz alta):

- Predice antes de ejecutar, y dice «ah, me equivoqué porque…».
- Lee el informe del error antes de cambiar nada.
- Cambia **una** cosa a la vez.
- Agrega un `say` o un `print` para averiguar qué está pasando.
- Explica una idea con sus propias palabras, no con las del libro.

**Dónde se suele trabar**, y qué ayuda:

| Dónde | Qué pasa | Qué ayuda |
|---|---|---|
| Cap. 1 | `move_to(16, 3)` en vez de `move_to((16, 3))` | «Una posición es **una** cosa: un par con sus propios paréntesis.» |
| Cap. 3 | Esperar que el código se ejecute una vez, de arriba abajo | Avanzar de a un turno con **→** y ver cómo el mismo código se ejecuta otra vez. |
| Cap. 4 | `=` (guardar) y `==` (preguntar) | Leerlos en voz alta: «pasa a valer» y «¿es igual a?» |
| Cap. 5 | Las listas empiezan en 0 | Contar los elementos con los dedos empezando desde 0. |
| Cap. 7 | Un `return` o una decisión dentro del ciclo sin querer | Señalar la sangría: «¿Esta línea está dentro del ciclo, o después?» |
| Cap. 9 | ¿Para qué recordar un estado? | Actuarlo: una persona es el recolector, a mitad de camino, con 10 de AZN. ¿Para dónde va ahora? |
| Cap. 10 | Los diccionarios | Un diccionario de verdad: buscar una palabra y encontrar su significado. |
| Cap. 16 | Cambiar cosas al azar | «¿Qué esperabas? ¿Qué pasó? ¿Qué pista te diría por qué?» |
| Cap. 17 | «Ganó, así que es mejor» | «¿Una vez? ¿Contra quién? Preguntémosle al banco de pruebas.» |

**No** le arregles el código. Haz una pregunta en su lugar: *«¿Qué dice el
informe del error?»*, *«¿Qué creías que iba a hacer esa línea?»*, *«¿Puedes
hacer que el bot diga lo que está pensando?»*

## Trabajar en parejas

Programar en pareja es como trabajan muchos programadores profesionales.
Una persona **maneja** (las manos en el teclado), la otra **navega** (lee el
libro, ve los errores de escritura, pregunta «¿por qué?»). Cambien en cada
caza de errores, o cada 15 minutos. Reduce la frustración a la mitad y
duplica la conversación, que es donde ocurre el aprendizaje.

## Ver el progreso

- **Estrellas.** Cada ejemplo y cada misión muestra sus estrellas. Las
  pruebas que vienen con el libro revisan que cada ejemplo gane
  exactamente las estrellas que promete el capítulo, así que si la copia
  de alguien gana menos, algo cambió.
- **Las cazas de errores** muestran si alguien sabe leer un error. Pide que
  explique el arreglo, no solo que lo haga.
- **Los retos** muestran si puede usar una idea por su cuenta.
- **El capítulo 15** es un buen proyecto de cierre: una estrategia completa
  que gana una partida de verdad.

## Un torneo en clase

El mejor final para un curso es un torneo. Cada estudiante (o pareja) pone
su archivo de estrategia en la carpeta `strategies/`, y el juego hace
jugar a todos contra todos. El apéndice G explica cómo, en el juego y para
una clase. Algunos consejos:

- Den un plazo con una semana de anticipación, y un día de «banco de
  práctica» antes (capítulo 17), para que todos puedan probar primero
  contra los ejemplos.
- Muestren la final en un proyector, y vean juntos dos o tres partidas.
  Pidan a quienes ganen que expliquen una idea de su código.
- Celebren más que al ganador: la idea más ingeniosa, la mejor remontada,
  el código mejor explicado, las burbujas más chistosas.

## Preguntas para conversar

- Capítulo 3: *Tu código se ejecuta una y otra vez. ¿Dónde más funcionan
  las cosas por turnos?* (Juegos de mesa, semáforos, los latidos del
  corazón.)
- Capítulo 9: *¿Qué otras cosas recuerdan lo que estaban haciendo?* (Una
  lavadora, un enemigo de videojuego, tú a mitad de una frase.)
- Capítulo 12: *¿Por qué un recolector no puede ver la célula que está a
  punto de golpearlo? ¿Qué hacen los equipos de verdad con eso?*
- Capítulo 17: *¿Cuándo creíste algo después de verlo una sola vez? ¿Cómo
  podrías ponerlo a prueba de verdad?*
- Capítulo 18: *¿Qué cosa de tu vida vuelve a crecer de a poco si la
  gastas?*
- Capítulo 19: *¿Qué construirías después, si pudieras construir
  cualquier cosa?*

---

<!-- nav -->
[← D · Respuestas](d-respuestas.md) · [Índice](../README.md) · [F · Programar en VS Code →](f-vs-code.md)
<!-- /nav -->
