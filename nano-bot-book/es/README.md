<!-- translated-from: nano-bot-book/README.md sha256:d3bb66996270 -->
# Program the Swarm

*Aprende Python dando órdenes a un enjambre de robots diminutos dentro de un cuerpo vivo.*

En algún lugar dentro de un cuerpo, un tratamiento está fallando, y dos
enjambres de nanobots compiten por llevar la medicina que lo arreglaría.
El tuyo hace exactamente lo que dice tu código: recolectar medicina,
plantar agujas, esquivar al sistema inmunitario y ser más listo que el otro
equipo. Nada se mueve hasta que tú lo escribes.

**Program the Swarm** es un libro gratis que convierte ese juego en un curso
de Python. Cada capítulo enseña una idea y la pone a trabajar de inmediato:
un comando abre el ejemplo en su propio mapa pequeño, presionas **Run** y el
juego te dice si tu bot hizo el trabajo. Después tienes un error que cazar y
un reto que superar. Sin diapositivas ni exámenes: si el enjambre hace lo
que quisiste decir, lo aprendiste.

> **Sobre esta traducción.** Los capítulos 0 a 5 ya están en español, con
> sus ejemplos (en [`code/`](code/)). Los demás se abren en inglés mientras
> los traducimos. El juego también está en inglés por ahora; cuando el libro
> cita algo de la pantalla, te dice qué significa. Los nombres del juego
> (*Habitas Points*, *AZN*, *NanoAI*…) y los comandos de Python se quedan
> en inglés, igual que en la pantalla.

## Para quién es

- **¿Nunca has escrito código?** Empieza en el [capítulo 0](chapters/00-antes-de-empezar.md).
  El libro empieza desde cero y llega hasta una estrategia completa, un
  paso pequeño a la vez. Está escrito para lectores desde unos 10 años, y
  para adultos que creen que «no son buenos para la tecnología».
- **¿Ya programas?** Vas a pasar rápido por las partes 1 a 3 (o puedes
  saltártelas: el [apéndice B](../appendices/b-quick-reference.md), en
  inglés, tiene toda la API en unas pocas páginas). El verdadero acertijo
  empieza en el [capítulo 14](../chapters/14-the-other-team.md): un
  enjambre rival, niebla de guerra, AZN que se acaba, un límite de 50 ms
  por turno y un banco de pruebas para demostrar tus ideas en vez de
  esperar que funcionen. Toma la
  [estrategia inicial](../appendices/h-the-starter-strategy.md) y trata de
  ganarle en todos los mapas, o organiza un torneo con tus amigos
  ([apéndice G](../appendices/g-the-whole-game.md)).
- **¿Das clases o le enseñas a un niño?** El
  [apéndice E](../appendices/e-teachers-and-parents.md) tiene planes de
  sesión, los tropiezos más comunes, programación en parejas y un torneo
  para la clase.

## Qué hay adentro

- **20 capítulos** en cuatro partes, de una primera orden a una estrategia completa.
- **80 archivos de ejemplo** que corren en su propio mapa con un solo
  comando. Los tests del proyecto los ejecutan todos, así que siguen funcionando.
- **Una caza de errores y un reto en cada capítulo**, con las respuestas al final.
- Un resumen de Python, un glosario y una guía para escribir tu código en
  VS Code con autocompletado.

## Léelo

| | |
|---|---|
| **Parte 1 · Hola, enjambre** | |
| [0 · Antes de empezar](chapters/00-antes-de-empezar.md) | Qué es un programa, instalar nano-bot, la pantalla, cómo usar este libro |
| [1 · Tu primera orden](chapters/01-tu-primera-orden.md) | Objetos, métodos, posiciones, comentarios |
| [2 · Nombres para las cosas](chapters/02-nombres-para-las-cosas.md) | Variables, tipos, cuentas, f-strings |
| [3 · Otra vez, y otra vez, y otra vez](chapters/03-otra-vez.md) | El ciclo del juego, cómo se mueven los bots, `self` como memoria |
| [4 · Tomar decisiones](chapters/04-tomar-decisiones.md) | `if`, `elif`, `else`, `True` / `False` |
| **Parte 2 · Pensar con anticipación** | |
| [5 · Listas](chapters/05-listas.md) | Listas, índices, `len`, el error de pasarse por uno |
| [6 · Building things](../chapters/06-building-things.md) (en inglés) | Construir una aguja, el banco, `and` / `or` / `not`, pasos |
| [7 · Loops](../chapters/07-loops.md) (en inglés) | Ciclos `for`, `None`, el mejor hasta ahora |
| [8 · Make your own commands](../chapters/08-your-own-commands.md) (en inglés) | Funciones, parámetros, `return` |
| [9 · What am I doing?](../chapters/09-what-am-i-doing.md) (en inglés) | Estado, máquinas de estados, el recolector |
| **Parte 3 · Un equipo entero** | |
| [10 · Many bots at once](../chapters/10-many-bots.md) (en inglés) | Listas por comprensión, ids, diccionarios |
| [11 · Choosing from what's left](../chapters/11-choosing-whats-left.md) (en inglés) | Listas nuevas cada turno, `in`, decidirse |
| [12 · Watch out!](../chapters/12-watch-out.md) (en inglés) | Leer el mundo, el peligro primero, el vigía |
| [13 · Into the fog](../chapters/13-into-the-fog.md) (en inglés) | Buscar, `range`, armar una ruta con un ciclo |
| **Parte 4 · La partida de verdad** | |
| [14 · The other team](../chapters/14-the-other-team.md) (en inglés) | Enemigos, concentrar el fuego, prioridades |
| [15 · Your first full strategy](../chapters/15-your-first-full-strategy.md) (en inglés) | Planear, métodos, una pieza a la vez, perillas |
| [16 · Bugs are clues](../chapters/16-bugs-are-clues.md) (en inglés) | Depurar como detective, `print` |
| [17 · Is it better? Prove it.](../chapters/17-prove-it.md) (en inglés) | El banco de pruebas, cambiar una cosa, medir |
| [18 · The living body](../chapters/18-the-living-body.md) (en inglés) | El tiempo: dosis, recrecimiento, cuentas sobre el futuro, adaptarse |
| [19 · Where next?](../chapters/19-where-next.md) (en inglés) | Clases propias, leer el código de otros |
| **Al final** | |
| [A · Python cheat sheet](../appendices/a-python-cheat-sheet.md) (en inglés) | Todo el Python del libro, en unas pocas páginas |
| [B · Quick reference](../appendices/b-quick-reference.md) (en inglés) | Cada bot, cada orden y cada dato, en unas pocas páginas |
| [C · Words to know](../appendices/c-words-to-know.md) (en inglés) | Cada palabra nueva, de la A a la Z |
| [D · Answers](../appendices/d-answers.md) (en inglés) | Cazas de errores y retos. Las respuestas de los capítulos 0 a 5 en español están en [`code/answers/`](code/answers/) |
| [E · For teachers and parents](../appendices/e-teachers-and-parents.md) (en inglés) | Sesiones, tropiezos, parejas, un torneo en clase |
| [F · Writing code in VS Code](../appendices/f-vs-code.md) (en inglés) | Autocompletado, fragmentos, F5, puntos de interrupción |
| [G · The whole game](../appendices/g-the-whole-game.md) (en inglés) | Partidas, semillas, el banco de pruebas, organizar un torneo |
| [H · The starter strategy](../appendices/h-the-starter-strategy.md) (en inglés) | Un enjambre completo para copiar: cada bot, cada dato, las perillas que cambiar |


## Corre los ejemplos

Cada ejemplo en español es un archivo en [`code/`](code/). Desde la carpeta de nano-bot:

```bash
./run.sh --book nano-bot-book/es/code/ch01/primera_orden.py   # Linux, macOS
run --book nano-bot-book/es/code/ch01/primera_orden.py        # Windows
```

Se abre en su mapa de la Academy con los objetivos a la vista, tu código a
la izquierda y la caja de herramientas (*Toolbox*) a la derecha. Presiona
**Run** (Ctrl+Enter). Cambia el código ahí mismo y vuelve a correrlo. Los
ejemplos del libro nunca tocan tus propios archivos ni tu progreso en la
Academy.

En VS Code, abre un ejemplo y presiona **F5** → *Open this book example on
its playground* (mira el [apéndice F](../appendices/f-vs-code.md), en inglés).
