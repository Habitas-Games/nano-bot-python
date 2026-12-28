# Capítulo 1 · Tu primera orden
<!-- nav -->
[← 0 · Antes de empezar](00-antes-de-empezar.md) · [Índice](../README.md) · [2 · Nombres para las cosas →](02-nombres-para-las-cosas.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/01-your-first-order.md sha256:746f79bc0577 -->

*En este capítulo le vas a dar a un bot su primera orden, vas a aprender
cómo el juego encuentra lugares en el mapa y vas a arreglar tu primer
error.*

**Mapa de práctica:** el mapa 1 de la Academy, *Hello, bot* («Hola, bot»).

---

## Un bot está esperando

Tu primer nanobot acaba de llegar al cuerpo. Se llama **NanoAI**: es el
líder de tu enjambre y el único bot que puede construir a los demás. Más
adelante vas a construir al resto del equipo. Aquí está el enjambre
completo, en los dos colores de equipo, cian (*Cyan*) y ámbar (*Amber*):

![Los ocho nanobots](../../images/bots-roster.png)

Empiezas como cian, solo con el hexágono de la izquierda. Ahora mismo está
parado a la izquierda de una cámara pequeña, esperando órdenes.

En algún lugar a la derecha, una casilla brilla. Tu trabajo: llevar al bot
hasta ahí.

Abre el ejemplo:

```bash
./run.sh --book nano-bot-book/es/code/ch01/primera_orden.py   # Linux, macOS
run --book nano-bot-book/es/code/ch01/primera_orden.py        # Windows
```

Este es el código (`code/ch01/primera_orden.py`), sin su parte de arriba:

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]          # tu primer (y único) bot

        nano_ai.move_to((16, 3))      # camina a x = 16, y = 3
```

Presiona **Run**. El bot cruza la cámara y se detiene sobre la casilla que
brilla. ⭐ Una estrella.

¡Ese es tu primer programa! Ahora vamos a entenderlo línea por línea.

---

## Las partes que no tienes que tocar (todavía)

Las primeras cinco líneas son iguales en todos los programas de nano-bot.
Piensa en ellas como el sobre en el que van tus instrucciones:

```python
from nanobot.api.nano_strategy import NanoStrategy

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
```

Con palabras sencillas dicen: *«Este es un plan para mi enjambre. Cuando el
juego pregunte qué hacer después, esta es la respuesta.»* (`what_to_do_next`
significa justamente «qué hacer después», y `my_bots` es «mis bots».) Más
adelante en el libro vas a aprender bien qué significan `class` y `def`. Por
ahora importan dos cosas:

1. El juego lee todo lo que está **con sangría debajo** de
   `what_to_do_next`. Ahí van tus órdenes.
2. El juego te da `my_bots`, una lista de tus bots. `my_bots[0]` es el
   primero. Al principio de una misión, ese es tu NanoAI.

> **Ojo.** La sangría son los espacios al principio de una línea. En Python
> significan algo: muestran qué líneas van juntas. Tus órdenes tienen que
> quedar alineadas exactamente debajo de `nano_ai = …`, 8 espacios hacia
> adentro. El editor del juego pone los espacios por ti cuando presionas
> Enter.

---

## Las cosas y sus comandos

Ahora la línea interesante:

```python
nano_ai.move_to((16, 3))
```

`nano_ai` es una **cosa** en tu programa: un bot en particular. En
programación, una cosa así se llama *objeto*. Los objetos saben datos sobre
sí mismos (dónde están, cuánta salud tienen) y saben hacer cosas (moverse,
hablar, construir).

Para decirle a un objeto que haga algo, escribes:

```
el objeto   un punto   el comando   paréntesis con los detalles
  nano_ai      .        move_to      ((16, 3))
```

Un comando que le pertenece a un objeto se llama *método*, y usarlo se
llama *llamar* al método. Así que `nano_ai.move_to((16, 3))` es «llamar al
método `move_to` de `nano_ai`». Los programadores lo dicen así todo el
tiempo. (`move_to` significa «moverse a».)

Los paréntesis del final son donde das los detalles. `move_to` necesita un
detalle: **a dónde**.

---

## ¿Dónde está (16, 3)?

La arena es una cuadrícula de casillas cuadradas, como una hoja
cuadriculada. Cada casilla tiene una dirección hecha de dos números:

- **x**: qué tan lejos **a lo ancho** desde el borde izquierdo,
- **y**: qué tan lejos **hacia abajo** desde el borde de arriba.

Los dos empiezan a contar en **0**, no en 1. Los programadores casi siempre
cuentan desde 0. Se siente raro como por un día, y después ya ni lo notas.

![Hello, bot con las coordenadas de cada casilla](../../images/es/ch01-grid.png)

Los números de arriba son **x**, y los del costado son **y**.

Tu NanoAI está en **(2, 3)**: 2 a lo ancho, 3 hacia abajo.
La meta que brilla está en **(16, 3)**: 16 a lo ancho, 3 hacia abajo.
La zona pálida alrededor de la cámara es **hueso**, y nada puede caminar a
través de él. (El bot naranja de abajo es el otro equipo. En estas primeras
misiones está dormido.)

Una dirección escrita como `(16, 3)` se llama *posición*. Siempre va
**primero x, después y**, entre paréntesis y con una coma en medio.

Eso explica los paréntesis dobles en `move_to((16, 3))`:

- los paréntesis de **afuera** son de `move_to` y guardan sus detalles;
- los de **adentro** son la posición `(16, 3)` misma.

`move_to` recibe **un** detalle, una posición, y resulta que una posición
también se escribe con paréntesis.

> **Pruébalo.** Cambia `(16, 3)` por `(16, 1)`. Antes de correrlo: ¿a dónde
> va a ir el bot? ¿Todavía ganas la estrella? (Córrelo y mira. La tarjeta
> de la misión solo da la estrella por la casilla que brilla.)
>
> **Pruébalo.** Manda al bot a `(2, 1)`, justo arriba de donde empieza.
> Después a `(18, 5)`, la esquina de abajo a la derecha.
>
> **Pruébalo.** Mándalo a `(0, 0)`. ¡Eso es hueso! ¿Qué hace el bot?
> (Se queda donde está. Nada puede estar dentro del hueso, así que no hay
> forma de llegar, y el bot no se mueve para nada. Las computadoras hacen
> exactamente lo que dices, aunque no pueda funcionar.)

---

## Notas para humanos: los comentarios

Mira el final de las líneas:

```python
nano_ai.move_to((16, 3))      # camina a x = 16, y = 3
```

Todo lo que va después de un `#` es un *comentario*: una nota para las
personas. Python se lo salta por completo. Usa comentarios para explicar
**por qué** escribiste algo, para cualquiera que lea tu código después,
incluido tú en el futuro.

También puedes **apagar** una línea de código poniendo `#` al principio:

```python
        # nano_ai.move_to((16, 3))
```

Ahora Python la ignora, y el bot se queda parado. Borra el `#` y la línea
vuelve a funcionar. Los programadores hacen esto todo el tiempo para probar
cosas.

---

## Más de una orden

Abre el segundo ejemplo:

```bash
./run.sh --book nano-bot-book/es/code/ch01/bot_que_habla.py   # Linux, macOS
run --book nano-bot-book/es/code/ch01/bot_que_habla.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))        # una orden: camina
        nano_ai.say("¡voy en camino!")  # una orden: muestra un globo de texto
        self.mark((16, 3), "meta")      # una nota para TI: marca la casilla
```

Dos comandos nuevos:

- `nano_ai.say("¡voy en camino!")` muestra un globo de texto sobre el bot
  (`say` es «decir»). Las palabras van entre **comillas**. En Python, el
  texto entre comillas se llama *string* («cadena», como una cadena de
  letras).
- `self.mark((16, 3), "meta")` dibuja un anillo con una etiqueta sobre una
  casilla (`mark` es «marcar»). Este empieza con `self`, no con `nano_ai`,
  porque no es una orden para un bot. Es una nota que tu programa dibuja en
  el mapa para que **tú** veas lo que está pensando. `mark` recibe dos
  detalles, una posición y una etiqueta, separados por una coma.

Córrelo. ⭐⭐⭐ Las tres estrellas.

> **Pruébalo.** Haz que el bot diga tu nombre. Después prueba un mensaje
> largo. Los globos muestran hasta 32 letras, ¿qué le pasa al resto?
>
> **Pruébalo.** Agrega una segunda marca: `self.mark((2, 3), "inicio")`.
> ¿Puedes agregar una tercera, donde quieras?
>
> **Pruébalo.** Quita una de las comillas de `"¡voy en camino!"` y presiona
> Run. Lee lo que te dice el juego, y después vuelve a ponerla.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch01/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch01/caza_de_errores.py        # Windows
```

```python
        nano_ai = my_bots[0]

        nano_ai.move_to(16, 3)
```

Presiona Run. El bot no se mueve, la línea 18 de tu código se pone roja y
el panel debajo de tu código muestra un **reporte del error**:

![El reporte del error debajo del código](../../images/es/ch01-crash-report.png)

No te preocupes: que el programa falle no es un desastre, es una pista. El
reporte te dice:

- **qué** salió mal:
  `TypeError: BotProxy.move_to() takes 2 positional arguments but 3 were given`
  («`move_to()` recibe 2 datos, pero le dieron 3»),
- **dónde**: en qué línea de tu archivo,
- y una **pista** con palabras sencillas (en inglés):
  *«Positions go in as one pair: `move_to((x, y))`, note the double
  brackets»*, o sea, «las posiciones van como un solo par:
  `move_to((x, y))`, fíjate en los paréntesis dobles».

El mensaje del medio da miedo, así que vamos a traducirlo. `move_to`
esperaba **un** detalle (Python cuenta un detalle extra escondido, por eso
dice 2), pero recibió **dos** números sueltos, 16 y 3, en vez de una
posición. Mira los paréntesis. ¿Puedes arreglarlo?

(La respuesta está al final del capítulo.)

> **Idea clave.** Los errores son la computadora diciéndote exactamente
> dónde se confundió. Léelos con calma y después mira la línea que señalan.
> Todos los programadores ven mensajes de error todos los días, incluso los
> que llevan 30 años haciéndolo.

---

## Reto ⭐

Haz una copia de `bot_que_habla.py` y cámbiala para que el bot:

1. camine hasta la meta en (16, 3),
2. diga `"hola, cuerpo"`,
3. marque la meta con la etiqueta `"aquí va la medicina"`, **y**
4. marque la casilla donde empezó el bot, (2, 3), con la etiqueta
   `"empecé aquí"`.

Gana las tres estrellas. (Respuesta: `code/answers/ch01_reto.py`.)

---

## Lo que aprendiste

- Tus órdenes van **dentro** de `what_to_do_next`, con 8 espacios de sangría.
- `my_bots[0]` es tu primer bot, el NanoAI.
- Un **objeto** es una cosa en tu programa; un **método** es un comando que
  conoce. Lo llamas con `objeto.metodo(detalles)`.
- Una **posición** es `(x, y)`: x a lo ancho desde la izquierda, y hacia
  abajo desde arriba, los dos contando desde 0.
- El texto entre comillas es un **string**. `#` empieza un **comentario**
  que Python se salta.
- Cuando tu código falla, la línea se pone roja y el **reporte del error**
  debajo de tu código dice qué salió mal, dónde, y te da una pista.

## Palabras nuevas

- **objeto**: una cosa en un programa que tiene sus propios datos y comandos.
- **método**: un comando que le pertenece a un objeto.
- **llamar**: usar un método: `nano_ai.move_to(...)`.
- **posición**: la dirección de una casilla, `(x, y)`.
- **string**: texto entre comillas, como `"hola"`.
- **comentario**: una nota después de `#` que Python ignora.
- **sangría**: los espacios al principio de una línea, que muestran qué líneas van juntas.
- **error** (en inglés, *bug*, «bicho»): una equivocación en un programa.

---

**Respuesta de la caza de errores:** una posición necesita sus propios
paréntesis: `nano_ai.move_to((16, 3))`.

**Siguiente:** [ponerles nombre a las cosas. →](02-nombres-para-las-cosas.md)

---

<!-- nav -->
[← 0 · Antes de empezar](00-antes-de-empezar.md) · [Índice](../README.md) · [2 · Nombres para las cosas →](02-nombres-para-las-cosas.md)
<!-- /nav -->
