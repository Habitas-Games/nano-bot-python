# Capítulo 0 · Antes de empezar
<!-- nav -->
[Índice](../README.md) · [1 · Tu primera orden →](01-tu-primera-orden.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/00-before-you-start.md sha256:1e554f0d619f -->

*En este capítulo vas a descubrir qué es un programa, vas a hacer funcionar
nano-bot en tu computadora y vas a aprender a usar este libro.*

---

## En algún lugar dentro de un paciente…

…un tratamiento está fallando. La medicina que lo arreglaría, llamada
**AZN**, tiene que llevarse a mano, molécula por molécula, hasta puntos
diminutos en lo profundo del cuerpo.

Algo tiene que llevarla. Ese algo es un enjambre de robots más pequeños que
una célula de la sangre: los **nanobots**.

Hay un problema. Los bots son tan pequeños y tan rápidos que nadie puede
manejarlos. Para cuando presionaras una tecla, la misión ya habría
terminado. Así que, en vez de manejarlos, escribes sus instrucciones
**antes** de que entren, y después los sueltas.

Escribir esas instrucciones se llama **programar**. De eso se trata este
libro.

---

## ¿Qué es un programa?

Un *programa* es una lista de instrucciones para una computadora, escritas
con tanta precisión que la computadora puede seguirlas sin ninguna ayuda.

Tú ya sigues programas. Una receta es uno:

```
1. Rompe dos huevos en un tazón.
2. Bátelos con un tenedor.
3. Si te gustan salados, agrega una pizca de sal.
4. Cocínalos hasta que dejen de estar líquidos.
```

Mira lo que hay ahí:

- **Pasos en orden.** Primero romper, después batir.
- **Una decisión.** El paso 3 solo pasa *si* algo es verdad.
- **Repetir.** El paso 4 significa «revisa, cocina un poco más, revisa otra
  vez…» hasta que esté listo.

Todos los programas del mundo están hechos de esas mismas pocas ideas. Al
terminar este libro las vas a haber usado todas, y algunas más, para dirigir
un enjambre entero.

Hay una gran diferencia entre tú y una computadora. Si una receta dice
«rompe dos huevos en un tazón», tú no vas a echar también las cáscaras. Una
computadora sí lo haría, si eso dijeran las instrucciones. Las computadoras
hacen **exactamente** lo que se les dice, ni más ni menos. Eso es lo que
convierte a la programación en un acertijo, y por eso se siente tan bien
cuando tu programa funciona.

> **Idea clave.** Una computadora nunca adivina lo que quisiste decir. Casi
> todo en programación es decir lo que quieres decir, con tanta claridad que
> una máquina no pueda entenderlo mal.

---

## El lenguaje: Python

La gente escribe programas en *lenguajes de programación*. Son mucho más
simples que el español: tienen pocas palabras y reglas muy estrictas sobre
la puntuación.

Este libro usa **Python**. Es uno de los lenguajes más populares del mundo:
lo usan científicos, creadores de videojuegos y empresas como la NASA,
Google y Netflix. Todo lo que aprendas aquí sirve mucho más allá de
nano-bot.

Esta es una línea de Python que vas a escribir en el próximo capítulo:

```python
nano_ai.move_to((16, 3))
```

Significa «nano_ai, muévete al lugar que está 16 a lo ancho y 3 hacia
abajo». No te preocupes todavía por los paréntesis. Al final del capítulo 1
vas a saber exactamente qué hace cada símbolo.

> **Ojo.** Python está hecho con palabras en inglés: `move_to` es «mover
> a», `if` es «si», `else` es «si no». El libro te dice qué significa cada
> una la primera vez que aparece. Los nombres que tú inventes sí pueden ir
> en español, y en este libro así lo hacemos.

---

## Consigue nano-bot

Necesitas una computadora con Linux, macOS o Windows, con **Python 3.10 o
más nuevo**. Si no estás seguro, pídele ayuda a un adulto o a un profesor
con esta parte. Solo se hace una vez.

**1. Consigue Python.** En macOS y Windows, descárgalo de
[python.org](https://www.python.org/downloads/). En Windows, marca
**Add python.exe to PATH** en la primera pantalla del instalador. En Linux
casi siempre ya viene instalado.

**2. Descarga nano-bot.** Entra a
[github.com/Habitas-Games/nano-bot-python](https://github.com/Habitas-Games/nano-bot-python),
presiona el botón verde **Code** y después **Download ZIP**. Descomprímelo
en algún lugar fácil de encontrar, como tu carpeta personal o Documentos.
(Si sabes usar `git`, puedes usar `git clone` con esa dirección.)

**3. Abre una terminal en esa carpeta.** Una *terminal* es una ventana
donde escribes comandos en vez de hacer clic.

- **Linux:** haz clic derecho dentro de la carpeta → *Abrir en una terminal*.
- **macOS:** abre la app *Terminal*, escribe `cd ` (con un espacio), arrastra
  la carpeta a la ventana y presiona Enter.
- **Windows:** abre la carpeta, haz clic en la barra de direcciones, escribe
  `cmd` y presiona Enter.

**4. Abre el juego.**

En Linux o macOS escribe:

```bash
./run.sh
```

En Windows escribe:

```bat
run
```

La primera vez tarda uno o dos minutos en prepararse. Después se abre el
juego. A partir de ahí abre de inmediato.

> **Ojo.** Cada comando de este libro viene en dos líneas: la marcada
> `# Linux, macOS` empieza con `./run.sh`, y la marcada `# Windows` empieza
> con `run`. Escribe solo la línea de tu computadora, sin la parte del `#`.
>
> (Si tu terminal de Windows es *PowerShell*, la que abre VS Code, escribe
> `.\run` en vez de `run`.)

Cuando veas el menú principal, ya estás listo.

> **Ojo.** El juego está en inglés por ahora. *Play* es «jugar», *Run* es
> «correr» (ejecutar tu código), *Menu* es el menú. Cuando el libro te pida
> presionar algo, te dice su nombre tal como aparece en la pantalla.

---

## Abre los ejemplos del libro

Cada ejemplo de este libro es un archivo de verdad en la carpeta
`nano-bot-book/es/code`. Lo abres en el juego con un solo comando.
Prueba este ahora, desde la carpeta de nano-bot:

```bash
./run.sh --book nano-bot-book/es/code/ch01/bot_que_habla.py   # Linux, macOS
run --book nano-bot-book/es/code/ch01/bot_que_habla.py        # Windows
```

Vas a ver esta pantalla:

![La pantalla de un ejemplo del libro, con números](../../images/es/app-tour.png)

1. **Tu código** (*Your code*). El archivo del ejemplo. Puedes cambiarlo
   ahí mismo.
2. **Run** (o **Ctrl+Enter**) juega la misión con tu código.
3. La **tarjeta de la misión** muestra los objetivos (en inglés). El
   objetivo principal te da 1 estrella; cada objetivo extra te da una más.
4. La **arena**, una parte pequeña del cuerpo vista desde arriba. Aquí se
   mueven tus bots.
5. La **caja de herramientas** (*Toolbox*) muestra cada comando y cada dato
   que puedes usar, con una explicación corta. Haz clic en uno para
   escribirlo en tu código.
6. **Lo que hizo tu código** (*What your code did*) muestra, turno por
   turno, la orden que recibió cada bot, y explica los errores con palabras
   sencillas.
7. La **barra de reproducción**: jugar, pausar, avanzar un turno, cambiar la
   velocidad y arrastrar por la línea de tiempo hasta cualquier turno.

Todavía no se mueve nada. Es a propósito: tu código solo corre cuando **tú**
lo dices. Presiona **Run**. El bot camina hasta la casilla que brilla, dice
algo, y ganas tres estrellas.

Ese es todo el ciclo de este libro:

1. **Lee** el código.
2. **Predice** lo que va a hacer.
3. **Córrelo**.
4. **Cambia** algo y vuelve a correrlo.

El segundo paso es el más importante. Antes de presionar Run, di en voz alta
(o escribe) lo que crees que va a pasar. Si aciertas, lo entendiste. Si te
equivocas, acabas de encontrar justo lo siguiente que tienes que aprender.
De las dos formas ganas.

---

## Cómo usar este libro

Cada capítulo enseña **una** idea y la usa de inmediato. Vas a ver algunos
recuadros una y otra vez:

> **Pruébalo.** Un cambio pequeño para hacer ahora mismo. Primero predice,
> después córrelo.

> **Caza de errores.** Un archivo con exactamente un error. Córrelo, lee el
> reporte del error y arréglalo. Encontrar errores es el trabajo de todos
> los días de un programador de verdad, y la mejor forma de aprender.

> **Reto.** Algo más grande para hacer por tu cuenta. Hay una respuesta en
> la carpeta `code/answers`, pero inténtalo en serio antes de mirarla.

> **Ojo.** Una trampa en la que cae casi todo el mundo. Ahora tú no vas a
> caer.

Al final de cada capítulo, **Lo que aprendiste** lo resume todo y
**Palabras nuevas** junta las palabras nuevas.

Ve a tu ritmo. Algunos capítulos toman veinte minutos y otros una tarde
entera. Si algo no tiene sentido, corre el ejemplo otra vez, cambia una cosa
pequeña y mira qué pasa. El juego es paciente. Va a correr tu código mil
veces sin aburrirse.

> **Para los adultos que ayudan.** No necesitas saber programar para ayudar.
> Lo más útil que puedes hacer es preguntar «¿qué crees que va a pasar?»
> antes de cada intento, y «¿por qué crees que hizo eso?» después. El
> [apéndice E](../appendices/e-para-docentes-y-familias.md) tiene más ideas.

---

## Lo que aprendiste

- Un **programa** es una lista de instrucciones exactas para una computadora.
- Las computadoras hacen exactamente lo que se les dice, nunca lo que
  *quisiste decir*.
- Este libro usa **Python**, un lenguaje de verdad que se usa en todo el mundo.
- `./run.sh --book <archivo>` (Windows: `run --book <archivo>`) abre un
  ejemplo; **Run** (Ctrl+Enter) lo juega.
- Leer → predecir → correr → cambiar. Predecir es donde se aprende.

## Palabras nuevas

- **programa**: una lista de instrucciones que una computadora puede seguir sola.
- **lenguaje de programación**: un lenguaje estricto y simple para escribir programas. Python es uno.
- **terminal**: una ventana donde escribes comandos.
- **nanobot**: uno de tus robots diminutos.
- **AZN**: la medicina que llevan tus bots.

**Siguiente:** [tu primera orden. →](01-tu-primera-orden.md)

---

<!-- nav -->
[Índice](../README.md) · [1 · Tu primera orden →](01-tu-primera-orden.md)
<!-- /nav -->
