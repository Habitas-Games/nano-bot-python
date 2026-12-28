# Capítulo 3 · Otra vez, y otra vez, y otra vez
<!-- nav -->
[← 2 · Nombres para las cosas](02-nombres-para-las-cosas.md) · [Índice](../README.md) · [4 · Tomar decisiones →](04-tomar-decisiones.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/03-again-and-again.md sha256:be15d8aebe59 -->

*En este capítulo vas a descubrir que tu código no corre una vez: corre en
cada turno. Y le vas a dar memoria a tu programa.*

**Mapa de práctica:** el mapa 1 de la Academy, *Hello, bot*.

---

## Algo raro con `move_to`

Aquí hay un acertijo. En el capítulo 1 el bot caminó 14 casillas, pero tu
programa dijo `move_to` **una sola** vez. ¿O no?

Abre este ejemplo y mira el globo de texto con atención:

```bash
./run.sh --book nano-bot-book/es/code/ch03/cada_turno.py   # Linux, macOS
run --book nano-bot-book/es/code/ch03/cada_turno.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.say(f"turno {map_info.turn}")   # map_info.turn es el número de turno
        nano_ai.move_to((16, 3))
```

El globo cuenta: `turno 1`, `turno 2`, `turno 3`… y así hasta arriba.

![El mismo código en el turno 1, 5 y 10](../../images/es/ch03-every-turn.png)

Ese es el secreto. El juego está dividido en *turnos*, como un juego de
mesa. En cada turno, el juego **le vuelve a preguntar a tu código**: «¿Qué
deben hacer tus bots ahora?». Por eso el método se llama `what_to_do_next`,
«qué hacer después». Tu código corre, da sus órdenes y termina. Después el
juego mueve todo un paso, y vuelve a preguntar.

```
   ┌──────────────────────────────────────────────────────────┐
   │  turno 1: el juego pregunta → tu código corre → órdenes  │
   │  el juego mueve cada bot un paso                         │
   │  turno 2: el juego pregunta → tu código corre → órdenes  │
   │  el juego mueve cada bot un paso                         │
   │  turno 3: …                                              │
   └──────────────────────────────────────────────────────────┘
```

Así que `move_to((16, 3))` no se dice una vez. Se dice en el turno 1, y otra
vez en el turno 2, y en el 3, y en cada turno después. Cada vez, el bot da
un paso más hacia la meta. Cuando ya está parado en la meta, `move_to` no
tiene nada más que hacer, así que el bot se queda ahí.

### Cómo se mueve un bot

En cada turno, `move_to` lleva al bot **un paso** por una ruta que el juego
calcula por él, una ruta que rodea el hueso. Un paso siempre es a una
casilla vecina: izquierda, derecha, arriba o abajo. Los bots nunca se
mueven en diagonal.

![La ruta que sigue un bot, con los números de turno](../../images/es/ch03-movement.png)

Este es el mapa 2 de la Academy, que vas a usar en el capítulo 4. El rastro
amarillo muestra cada casilla donde estuvo el bot, y los números son los
turnos. Fíjate:

- la ruta se curva alrededor del bloque de hueso del medio,
- solo va a lo ancho y hacia abajo, nunca en diagonal,
- aquí el NanoAI tarda unos **dos turnos por casilla**. Los pasos cuestan
  tiempo, y algunos bots y algunos tipos de tejido son más lentos que
  otros.

### El ciclo del juego

Algo que se repite así se llama *ciclo* (en inglés, *loop*), y este, el
que hace funcionar todo el juego, se llama el *ciclo del juego* (*game
loop*). Casi todos los videojuegos que se han hecho tienen uno.

> **Idea clave.** Tu código es una **reacción**, no un guion. No planea toda
> la misión de una vez. Mira el mundo como está en este momento y decide
> qué hacer en este turno.

`map_info` es la otra cosa que el juego te da en cada turno: datos sobre
todo el mapa (*map info* es «información del mapa»). `map_info.turn` es en
qué turno vas. Más adelante vas a usar mucho más de `map_info`: dónde está
la medicina, dónde están los enemigos, cuánto tienes para gastar.

> **Pruébalo.** Córrelo, y después arrastra la línea de tiempo de abajo
> hacia adelante y hacia atrás. El globo siempre muestra el turno que estás
> mirando.
>
> **Pruébalo.** Haz clic en el bot de la arena mientras se juega la partida.
> El panel de la izquierda, *What your code did* («lo que hizo tu código»),
> muestra la orden que recibió en ese turno.

---

## Olvidarlo todo

Aquí está la trampa. Cada vez que corre `what_to_do_next`, empieza **desde
cero**. Cualquier nombre que crees adentro (como `nano_ai`, o `x` y `y` del
capítulo 2) se tira cuando termina, y se vuelve a crear en el turno
siguiente.

Eso está bien para las cosas que puedes volver a buscar (el bot sigue en
`my_bots`, la posición sigue en `nano_ai.position`). Pero ¿y si quieres
**recordar** algo de un turno al siguiente? ¿Como contar cuántas veces te
han preguntado?

Necesitas un lugar que sobreviva entre turnos. Ese lugar es `self`.

---

## Una memoria: `self`

```bash
./run.sh --book nano-bot-book/es/code/ch03/contador.py   # Linux, macOS
run --book nano-bot-book/es/code/ch03/contador.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()          # deja que NanoStrategy se prepare primero
        self.veces = 0              # corre UNA vez, antes del primer turno

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.veces = self.veces + 1                 # recuerda una más
        nano_ai.say(f"me preguntaron {self.veces} veces")
        nano_ai.move_to((16, 3))
        self.mark((16, 3), "meta")
```

Córrelo. El bot cuenta cuántas veces le han preguntado. ⭐⭐⭐

`self` («sí mismo») es **tu estrategia misma**, el plan que estás
escribiendo. Vive durante toda la misión. Cualquier cosa que guardes en él
con un punto, como `self.veces`, se queda ahí de un turno al otro. Piensa
en `self` como el cuaderno de tu programa.

```
   dentro de what_to_do_next       en self (el cuaderno)
   ─────────────────────────       ─────────────────────
   nano_ai  (se crea cada turno,   self.veces = 3
             y luego se tira)      (se guarda toda la misión)
```

### Preparar el cuaderno: `__init__`

```python
    def __init__(self):
        super().__init__()
        self.veces = 0
```

`__init__` (dos guiones bajos de cada lado; se lee «dunder init», de
*initialize*, «inicializar») es un método especial que corre **una vez**,
cuando se crea tu estrategia, antes del turno 1. Es donde preparas tu
cuaderno con los valores iniciales. Aquí, la cuenta empieza en `0`.

La línea `super().__init__()` deja que primero corra la preparación del
propio juego. Siempre ponla como la primera línea de tu `__init__`. Es una
buena costumbre, y no necesitas cambiarla.

### Contar hacia arriba

```python
        self.veces = self.veces + 1
```

Esta línea parece estar mal si piensas en matemáticas, ¡porque nada es igual
a sí mismo más uno! Pero recuerda, `=` significa **guardar**. Python lee
primero el lado derecho:

1. Busca `self.veces`. Digamos que vale `2`.
2. Súmale 1. Ahora tenemos `3`.
3. Guarda `3` otra vez en `self.veces`.

En cada turno sube de uno en uno. Los programadores escriben esto tan
seguido que hay un atajo: `self.veces += 1` hace exactamente lo mismo.

> **Pruébalo.** Empieza el contador en `100` en vez de `0`. ¿Qué dice el bot
> en el turno 1?
>
> **Pruébalo.** Cuenta **hacia atrás**: empieza en `50` y usa `- 1`. ¿Qué
> pasa después del turno 50?
>
> **Pruébalo.** Agrega una segunda memoria, `self.total = 0`, y en cada turno
> súmale el número de turno: `self.total += map_info.turn`. Haz que el bot
> lo diga. ¿Qué tan rápido crece?

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch03/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch03/caza_de_errores.py        # Windows
```

```python
    def __init__(self):
        super().__init__()
        self.veces = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        veces = veces + 1
        nano_ai.say(f"me preguntaron {self.veces} veces")
        nano_ai.move_to((16, 3))
```

El reporte del error dice algo largo sobre una *variable local* (*local
variable*) que se usa «donde no tiene un valor asociado». Su pista lo
explica con palabras sencillas (en inglés): la variable se usa antes de que
tenga un valor en esta función.

Esto es lo que ve Python: `veces = veces + 1`. Para calcular el lado derecho
necesita `veces`, un nombre creado **dentro de este turno**, pero todavía no
se ha guardado nada en él en este turno. La cuenta de `__init__` vive en el
cuaderno, con otro nombre. ¿Cuál es la palabrita que falta, dos veces?

Debajo de la pista, el reporte muestra **tus variables en ese momento**
(*your variables at that moment*): el valor que tenía cada nombre cuando
falló. Vas a ver que `self.veces` vale `0`, ahí mismo en el cuaderno,
esperando a que lo uses.

---

## Reto ⭐

Haz un bot que:

1. cuente los turnos él mismo en `self.turnos` (no uses `map_info.turn`),
2. camine a la meta en (16, 3) y la marque,
3. diga `"faltan: N"`, donde N es cuántos turnos quedan en una misión de
   120 turnos. En el turno 1 dice `faltan: 119`.

**Extra:** recuerda también la posición del bot en el turno **anterior**
en `self.posicion_anterior`, y dibuja una línea desde ahí hasta donde está
ahora con `self.line(self.posicion_anterior, nano_ai.position)` (`line` es
«línea»). (Pista: en `__init__`, empiézala en `(2, 3)`.)

(Respuesta: `code/answers/ch03_reto.py`.)

---

## Lo que aprendiste

- El juego funciona por **turnos**. En cada turno vuelve a llamar a
  `what_to_do_next`. Ese es el **ciclo del juego**.
- Por eso funciona `move_to`: la orden se da en cada turno, un paso a la vez.
- Los nombres que se crean dentro de `what_to_do_next` se olvidan cuando
  termina.
- `self.algo` es la **memoria** de tu programa. Dura toda la misión.
- `__init__` corre **una vez**, antes del turno 1. Ahí preparas tu memoria.
- `x = x + 1` (o `x += 1`) significa «súmale uno a lo que está guardado en x».

## Palabras nuevas

- **turno**: un paso del juego; tu código corre una vez por turno.
- **ciclo** (*loop*): algo que se repite.
- **ciclo del juego** (*game loop*): el ciclo que hace funcionar todo el juego, turno tras turno.
- **self**: tu objeto de estrategia; lo que guardas en él se recuerda.
- **`__init__`**: el método de preparación que corre una vez cuando se crea tu estrategia.
- **variable local**: un nombre creado dentro de un método, que se olvida cuando el método termina.

---

**Respuesta de la caza de errores:** debería ser `self.veces = self.veces + 1`.
Los dos lados necesitan `self.`.

**Siguiente:** [enseñarle a tu código a tomar decisiones. →](04-tomar-decisiones.md)

---

<!-- nav -->
[← 2 · Nombres para las cosas](02-nombres-para-las-cosas.md) · [Índice](../README.md) · [4 · Tomar decisiones →](04-tomar-decisiones.md)
<!-- /nav -->
