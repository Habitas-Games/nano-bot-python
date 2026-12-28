# Capítulo 4 · Tomar decisiones
<!-- nav -->
[← 3 · Otra vez, y otra vez, y otra vez](03-otra-vez.md) · [Índice](../README.md) · [5 · Listas →](05-listas.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/04-making-decisions.md sha256:8a3543cca8ac -->

*En este capítulo tu código va a empezar a elegir: hacer una cosa u otra
según lo que esté pasando en el cuerpo.*

**Mapas de práctica:** el mapa 1 de la Academy, *Hello, bot*, y el mapa 2,
*Waypoints* («puntos del camino»).

---

## ¿Ya llegamos?

Hasta ahora tu bot hace lo mismo en cada turno, pase lo que pase. Los bots
de verdad necesitan *reaccionar*: «si la patrulla está cerca, espera», «si
estoy lleno, entrega». Vamos a empezar con algo pequeño. Un bot que sabe
cuándo llegó.

```bash
./run.sh --book nano-bot-book/es/code/ch04/llegada.py   # Linux, macOS
run --book nano-bot-book/es/code/ch04/llegada.py        # Windows
```

```python
META = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(META, "meta")

        if nano_ai.position == META:       # == pregunta "¿son iguales?"
            nano_ai.say("¡llegué!")
        else:
            nano_ai.say("caminando...")
            nano_ai.move_to(META)
```

Córrelo. El bot dice `caminando...` todo el camino, y `¡llegué!` cuando ya
está parado en la meta. ⭐⭐⭐

---

## `if` y `else`

```python
        if nano_ai.position == META:
            nano_ai.say("¡llegué!")
        else:
            nano_ai.say("caminando...")
            nano_ai.move_to(META)
```

`if` significa «si» y `else` significa «si no». Léelo en voz alta: *«Si la
posición del bot es la meta, di llegué. Si no, di caminando y muévete a la
meta.»*

Las partes:

- `if`, después una **pregunta**, y después dos puntos `:`.
- Las líneas con **sangría** debajo solo corren cuando la respuesta es sí.
- `else:` (que es opcional) y las líneas con sangría debajo solo corren
  cuando la respuesta es no.

En cada turno corre exactamente **uno** de los dos bloques: nunca los dos,
nunca ninguno.

```
                    ┌──────────────────────────┐
                    │ ¿position == META?       │
                    └────────────┬─────────────┘
                      sí ┌───────┴───────┐ no
                         ▼               ▼
                 di "¡llegué!"    di "caminando..."
                                  move_to(META)
```

La sangría es la forma en que Python sabe qué líneas son del `if` y cuáles
del `else`. Las líneas con un nivel más de sangría (4 espacios más) están
«adentro». Cuando la sangría regresa, vuelves a estar afuera. Por eso la
línea `self.mark`, que está *arriba* del `if`, corre en cada turno pase lo
que pase.

> **Ojo.** No olvides los dos puntos `:` al final de las líneas del `if` y
> del `else`. Olvidarlos es el segundo error más común del mundo (después
> de escribir mal un nombre).

---

## Preguntas: `True` y `False`

La pregunta después del `if` se llama *condición*. Python calcula su
respuesta, y la respuesta siempre es uno de dos valores especiales: `True`
(verdadero) o `False` (falso). Este es un tipo nuevo, llamado *bool* (por
George Boole, que inventó las matemáticas de lo verdadero y lo falso en el
siglo XIX).

Las formas de hacer preguntas sobre valores:

| Escribes | Pregunta | Ejemplo que es True |
|---|---|---|
| `a == b` | ¿son iguales? | `3 == 3` |
| `a != b` | ¿son distintos? | `3 != 4` |
| `a < b` | ¿a es menor? | `2 < 5` |
| `a > b` | ¿a es mayor? | `5 > 2` |
| `a <= b` | ¿a es menor o igual? | `5 <= 5` |
| `a >= b` | ¿a es mayor o igual? | `6 >= 5` |

> **Ojo.** Un `=` **guarda** un valor: `meta = (16, 3)`.
> Dos `==` **preguntan** si dos valores son iguales: `posicion == meta`.
> Confundirlos es tan común que Python lo revisa, como vas a ver en la caza
> de errores.

---

## Esperar el momento justo

Las condiciones no tienen que ser sobre la posición. Este es un bot que
espera una cuenta regresiva antes de salir:

```bash
./run.sh --book nano-bot-book/es/code/ch04/espera.py   # Linux, macOS
run --book nano-bot-book/es/code/ch04/espera.py        # Windows
```

```python
META = (16, 3)
TURNO_DE_SALIDA = 20


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if map_info.turn < TURNO_DE_SALIDA:
            nano_ai.say(f"{TURNO_DE_SALIDA - map_info.turn}...")
        else:
            nano_ai.say("¡ya!")
            nano_ai.move_to(META)
```

Mientras el número de turno sea menor que 20, el bot cuenta hacia atrás en
voz alta: `19...`, `18...`, y así. Desde el turno 20, sale. ⭐⭐ (Esta vez no
hay marca, así que no hay tercera estrella.)

> **Pruébalo.** Cambia `<` por `>`. Antes de correrlo, predice: ¿qué va a
> hacer el bot ahora? ¿Acertaste?
>
> **Pruébalo.** Haz que espere hasta el turno 50. ¿Todavía llega a la meta
> antes de que se acaben los 120 turnos de la misión?
>
> **Pruébalo.** Agrega una marca en la meta para ganar las tres estrellas.
> ¿Dónde va la línea: dentro del `if`, dentro del `else` o antes de los dos?

---

## Más de dos opciones: `elif`

A veces hay más de dos posibilidades. Para eso existe `elif`, que es una
abreviatura de *else if*, **«si no, si»**. Python revisa cada pregunta en
orden, de arriba hacia abajo, y corre el **primer** bloque cuya respuesta
sea `True`. Los demás se saltan.

Es hora de un cuarto más grande. El mapa 2 de la Academy tiene tres paradas
que hay que visitar en orden:

```bash
./run.sh --book nano-bot-book/es/code/ch04/tres_paradas.py   # Linux, macOS
run --book nano-bot-book/es/code/ch04/tres_paradas.py        # Windows
```

```python
PRIMERA = (4, 2)
SEGUNDA = (17, 2)
TERCERA = (10, 8)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.destino = PRIMERA           # a dónde vamos en este momento

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position == PRIMERA:   # ¿llegamos a la primera parada?
            self.destino = SEGUNDA
        elif nano_ai.position == SEGUNDA: # ¿o a la segunda?
            self.destino = TERCERA

        self.line(nano_ai.position, self.destino)   # dibuja a dónde va
        nano_ai.move_to(self.destino)
```

Esto junta la memoria del capítulo 3 con las decisiones:

- `self.destino` recuerda a dónde va el bot. Empieza en `PRIMERA`.
- Cuando el bot está sobre la primera parada, el destino cambia a la segunda.
- Cuando está sobre la segunda, el destino cambia a la tercera.
- Si no (cuando va de camino a alguna parte), nada cambia, y no hay ningún
  `else`. Está permitido: `else` es opcional.

`self.line(a, b)` dibuja una línea entre dos casillas, para que veas a
dónde decidió ir tu programa. Córrelo: la línea salta a la siguiente parada
cada vez que el bot llega. ⭐⭐⭐ La tercera estrella es por terminar antes
del turno 65, y esta ruta lo logra.

¿Para qué necesita `self.destino`? Imagínalo sin él: en cuanto el bot sale
de la primera parada, `position == PRIMERA` vuelve a ser `False`, y se
olvidaría de que ya estuvo ahí. La memoria es lo que le permite **seguir
adelante**.

> **Pruébalo.** Cambia el orden: visita primero `SEGUNDA`, después `PRIMERA`
> y después `TERCERA`. ¿Qué líneas tienes que cambiar? ¿Todavía terminas
> antes del turno 65?
>
> **Pruébalo.** Haz que el bot diga a qué parada va:
> `nano_ai.say(f"voy a {self.destino}")`.
>
> **Pruébalo.** ¿Y si usaras `if` en vez de `elif` en la segunda pregunta?
> Córrelo y mira. ¿Hace alguna diferencia aquí? ¿Se te ocurre un caso en el
> que sí la haría?

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch04/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch04/caza_de_errores.py        # Windows
```

```python
        if nano_ai.position = META:
            nano_ai.say("¡llegué!")
        else:
            nano_ai.move_to(META)
```

Esta vez ni siquiera llega al turno 1: el reporte del error dice que el
archivo *no se pudo cargar* (*could not be loaded*) y muestra un
`SyntaxError`. *Sintaxis* es la gramática del lenguaje. Python leyó tu
archivo antes de correrlo, encontró una frase que no es Python gramatical, y
se detuvo.

Mira lo que dice el error al final: *«Maybe you meant '==' instead of
'='?»*, o sea, «¿quizás quisiste decir '==' en vez de '='?». Python hasta
adivinó lo que querías decir. Arréglalo.

---

## Reto ⭐

En el mapa 1 de la Academy (*Hello, bot*), escribe un bot que:

1. mientras el turno sea menor que 10, se quede quieto y diga `"¿listos?"`,
2. desde el turno 10, camine hasta la meta (16, 3) diciendo `"caminando"`,
3. cuando ya esté sobre la meta, diga `"llegué en el turno N"`, donde N es
   el turno en que llegó. (Pista: guarda el turno en `self.llego_en` la
   primera vez que llegue. Empiézalo en `0` en `__init__`, y solo guárdalo
   si todavía vale `0`.)

Marca la meta también. Gana las tres estrellas.

(Respuesta: `code/answers/ch04_reto.py`.)

---

## Lo que aprendiste

- `if condicion:` corre las líneas con sangría solo cuando la condición es `True`.
- `else:` corre cuando es `False`. `elif condicion:` hace otra pregunta.
- Python revisa de arriba hacia abajo y corre solo el **primer** bloque que
  coincide.
- Las condiciones usan `==  !=  <  >  <=  >=`, y dan `True` o `False`.
- `=` guarda, `==` compara.
- Memoria (`self.destino`) más decisiones le permiten a un bot seguir un plan.
- Un **SyntaxError** significa que Python no pudo leer tu archivo para nada.

## Palabras nuevas

- **condición**: una pregunta cuya respuesta es `True` o `False`.
- **bool**: el tipo de `True` y `False`.
- **if / elif / else**: correr código distinto según las condiciones.
- **bloque**: las líneas con sangría que van juntas debajo de un `if`, un `else`, un método…
- **sintaxis**: las reglas de gramática de un lenguaje de programación.
- **SyntaxError**: Python no pudo entender la gramática de tu archivo.

---

**Respuesta de la caza de errores:** `if nano_ai.position == META:`, con dos
signos de igual.

**Siguiente:** [listas, y un bot que sigue una ruta de cualquier tamaño. →](05-listas.md)

---

<!-- nav -->
[← 3 · Otra vez, y otra vez, y otra vez](03-otra-vez.md) · [Índice](../README.md) · [5 · Listas →](05-listas.md)
<!-- /nav -->
