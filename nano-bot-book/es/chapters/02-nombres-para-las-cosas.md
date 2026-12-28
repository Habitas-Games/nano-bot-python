# Capítulo 2 · Nombres para las cosas
<!-- nav -->
[← 1 · Tu primera orden](01-tu-primera-orden.md) · [Índice](../README.md) · [3 · Otra vez, y otra vez, y otra vez →](03-otra-vez.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/02-names-for-things.md sha256:b7faa0e3617d -->

*En este capítulo les vas a poner nombre a los valores para poder usarlos
otra vez, vas a hacer cuentas con Python y vas a meter números dentro de un
texto.*

**Mapa de práctica:** el mapa 1 de la Academy, *Hello, bot*.

---

## Decirlo una sola vez

En el capítulo 1, el bot que habla escribía `(16, 3)` dos veces: una para
caminar hasta ahí y otra para marcarlo. Imagina que la meta se mueve a
`(16, 4)`. Tendrías que buscar y cambiar **cada** `(16, 3)` de tu archivo.
Si se te pasa uno, el bot camina a un lugar y la marca queda en otro.

Los programadores tienen una regla para esto: **dilo una sola vez**. Ponle
un nombre al valor y usa el nombre en todos lados.

```bash
./run.sh --book nano-bot-book/es/code/ch02/nombres.py   # Linux, macOS
run --book nano-bot-book/es/code/ch02/nombres.py        # Windows
```

```python
META = (16, 3)              # un nombre para un lugar
MENSAJE = "¡voy en camino!" # un nombre para un texto


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(META)
        nano_ai.say(MENSAJE)
        self.mark(META, "meta")
```

Córrelo. ⭐⭐⭐ Las mismas tres estrellas de antes. Pero ahora, para mover la
meta, cambias **una** línea.

---

## Qué es un nombre

```python
META = (16, 3)
```

Esta línea significa: *«de ahora en adelante, `META` significa `(16, 3)`».*
El signo `=` aquí no significa «es igual a» como en matemáticas. Significa
**«guarda este valor con este nombre»**. Léelo de derecha a izquierda: toma
`(16, 3)` y mételo en una caja con la etiqueta `META`.

```
   META  ──►  ┌─────────┐
              │ (16, 3) │
              └─────────┘
```

Un nombre con un valor guardado se llama *variable*. Ya usaste una:
`nano_ai = my_bots[0]` guarda tu primer bot con el nombre `nano_ai`, para
que no tengas que escribir `my_bots[0]` cada vez.

Cada vez que Python vuelve a ver el nombre, usa el valor que tiene adentro.
Así que `nano_ai.move_to(META)` es exactamente lo mismo que
`nano_ai.move_to((16, 3))`. Fíjate que ahora hay **un solo** par de
paréntesis: `META` ya *es* la posición, con paréntesis y todo.

> **Pruébalo.** Cambia `META` a `(16, 5)` y córrelo. La caminata y el anillo
> se mueven juntos. ¿Todavía ganas la estrella principal? ¿Por qué no?
> (Después déjalo como estaba.)

### Reglas para los nombres

- Letras, números y `_` (guion bajo), sin espacios. `veces_preguntado` está
  bien; `veces preguntado` no.
- No pueden empezar con un número. `meta2` está bien; `2meta` no.
- Las mayúsculas y las minúsculas son **distintas**: `META`, `Meta` y
  `meta` son tres nombres diferentes.
- Elige nombres que digan lo que significan. `META` es mejor que `m`;
  `nano_ai` es mejor que `cosa`.
- Python acepta letras como `ñ` o `á` en los nombres, pero en este libro no
  las usamos: así el código se escribe igual en cualquier teclado. Por eso
  verás `ultima_parada` y no `última_parada`.

Los programadores de Python escriben en MAYÚSCULAS, como `META`, los
valores que nunca cambian mientras el programa corre: ajustes que eliges
antes de que empiece la misión. Los nombres que sí cambian, como `nano_ai`,
van en minúsculas. Python no te obliga, pero todo el mundo lo hace, así que
tu código es más fácil de leer para los demás.

---

## Tipos de valores

Cada valor en Python tiene un *tipo*: qué clase de cosa es. Ya conoces tres:

| Tipo | Se ve así | Qué es |
|---|---|---|
| **int** | `16`, `0`, `-3` | un número entero (del inglés *integer*) |
| **str** | `"¡voy en camino!"` | texto, entre comillas (*string*) |
| **tuple** | `(16, 3)` | unos cuantos valores entre paréntesis, que van juntos (una *tupla*) |

Hay un cuarto que vas a conocer en el capítulo 4, `True` / `False`, y más
después.

Los tipos importan porque deciden qué puedes hacer. Puedes sumar dos
números. No puedes moverte a un texto: `nano_ai.move_to("por allá")` no
tiene sentido para Python, y te lo va a decir.

---

## Hacer cuentas

Python es una calculadora muy buena:

| Escribes | Obtienes | Nombre |
|---|---|---|
| `2 + 14` | `16` | sumar |
| `16 - 2` | `14` | restar |
| `3 * 4` | `12` | multiplicar (es un asterisco, no una x) |
| `12 / 4` | `3.0` | dividir (el `.0` significa «un número con punto decimal») |
| `17 // 5` | `3` | división entera: cuántos 5 caben en 17 |
| `17 % 5` | `2` | residuo: lo que sobra |

> **Ojo.** En Python los decimales se escriben con **punto**, no con coma:
> `3.5`, nunca `3,5`. La coma separa valores, como en `(16, 3)`.

Así que, en vez de calcular la meta tú mismo, puedes dejar que Python lo
haga.

```bash
./run.sh --book nano-bot-book/es/code/ch02/hacer_cuentas.py   # Linux, macOS
run --book nano-bot-book/es/code/ch02/hacer_cuentas.py        # Windows
```

```python
INICIO = (2, 3)                      # donde aparece el bot
PASOS = 14                           # qué tan a la derecha está la meta

META = (INICIO[0] + PASOS, INICIO[1])  # INICIO[0] es x, INICIO[1] es y -> (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position          # separa el par (x, y) en dos nombres

        nano_ai.move_to(META)
        nano_ai.say(f"estoy en {x}, {y}")  # un f-string mete valores en un texto
        self.mark(META, "meta")
```

Aquí hay tres cosas nuevas. Vamos una por una.

### 1. Sacar un valor de una tupla

`INICIO` es `(2, 3)`. Para sacar solo uno de los dos números, pon su
*índice* (su lugar en la fila) entre corchetes después del nombre:

- `INICIO[0]` es el **primer** valor, `2` (¡otra vez contando desde 0!),
- `INICIO[1]` es el **segundo** valor, `3`.

Así que `(INICIO[0] + PASOS, INICIO[1])` es `(2 + 14, 3)`, o sea `(16, 3)`.

### 2. Desempacar

```python
x, y = nano_ai.position
```

`nano_ai.position` es la posición del bot en este momento, una tupla como
`(2, 3)`. Escribir dos nombres a la izquierda, separados por una coma, la
*desempaca*: el primer valor va a `x` y el segundo a `y`. Es una forma más
rápida de escribir:

```python
x = nano_ai.position[0]
y = nano_ai.position[1]
```

`position` («posición») no lleva paréntesis después, a diferencia de
`move_to(...)`. Es porque no es un comando, es un **dato** que el bot sabe
sobre sí mismo. Los datos así se llaman *atributos*. Vas a conocer más:
`nano_ai.hp` (la salud), `nano_ai.type` (el tipo), y otros en la caja de
herramientas.

### 3. Meter valores dentro de un texto: f-strings

```python
nano_ai.say(f"estoy en {x}, {y}")
```

¿Ves la `f` justo antes de la comilla de apertura? Convierte el texto en un
*f-string*, donde todo lo que esté entre `{llaves}` se reemplaza por su
valor. Si `x` es `5` y `y` es `3`, el bot dice `estoy en 5, 3`.

Córrelo y mira el globo: los números cambian mientras el bot camina, porque
dice dónde está **en este momento**.

> **Pruébalo.** Cambia `PASOS` a `10`. Predice dónde va a aparecer el anillo
> de la meta. ¿Todavía está sobre la casilla que brilla?
>
> **Pruébalo.** Haz que el bot diga cuánto le falta:
> `nano_ai.say(f"faltan {META[0] - x}")`. Mira cómo cuenta hacia atrás.
>
> **Pruébalo.** ¿Qué muestra `nano_ai.say(f"{2 + 2}")`? ¿Y
> `nano_ai.say("{2 + 2}")`, sin la `f`? ¿Por qué son distintos?

> **Ojo.** `"16"` (entre comillas) es texto, y `16` (sin comillas) es un
> número. `"16" + "2"` da `"162"`, dos pedazos de texto pegados.
> `16 + 2` da `18`. Las comillas lo cambian todo.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch02/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch02/caza_de_errores.py        # Windows
```

```python
META = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(MTEA)
        self.mark(META, "meta")
```

El reporte del error dice `NameError: name 'MTEA' is not defined` («el
nombre 'MTEA' no está definido»). Un *NameError* significa que Python se
encontró con un nombre que nunca había visto. Python no adivina, así que no
va a pensar «seguro quiso decir META». Encuéntralo y arréglalo.

Este es el error más común del mundo. Escribir un nombre un poquito mal le
pasa a todo el mundo, todos los días. Arreglarlo toma dos segundos cuando
sabes que hay que buscarlo.

---

## Reto ⭐

Escribe un programa con tres valores con nombre al principio:

```python
META = (16, 3)
ETIQUETA = "medicina"
SALUDO = "hola"
```

El bot tiene que caminar a `META`, marcarla con `ETIQUETA` y decir el
saludo seguido de su x actual, por ejemplo `hola desde x=7`. Usa un
f-string. Gana las tres estrellas.

**Extra:** haz que el bot diga cuántos pasos le faltan en total: la
diferencia en x **más** la diferencia en y.

(Respuesta: `code/answers/ch02_reto.py`.)

---

## Lo que aprendiste

- `nombre = valor` guarda un valor en una **variable**. Lee `=` como
  «guarda», no como «es igual».
- Dilo una sola vez: ponle nombre a un valor y usa el nombre en todos lados.
- Los valores tienen **tipos**: `int` (números enteros), `str` (texto),
  `tuple` (valores que van juntos).
- Python hace cuentas: `+ - * / // %`.
- `par[0]` y `par[1]` sacan el primer y el segundo valor de una tupla;
  `x, y = par` desempaca los dos.
- `f"texto {nombre}"` mete valores dentro de un texto.
- Un **NameError** significa un nombre que Python no conoce. Revisa cómo
  está escrito.

## Palabras nuevas

- **variable**: un nombre con un valor guardado.
- **valor**: un dato: un número, un texto, una posición…
- **tipo**: qué clase de valor es algo (`int`, `str`, `tuple`…).
- **int**: un número entero.
- **tupla** (`tuple`): unos cuantos valores entre paréntesis, como `(16, 3)`.
- **índice**: el lugar de un valor en una tupla o una lista, contando desde 0.
- **desempacar**: separar una tupla en nombres sueltos: `x, y = posicion`.
- **atributo**: un dato que un objeto sabe sobre sí mismo, como `nano_ai.position`.
- **f-string**: un texto con una `f` adelante, donde `{nombre}` se reemplaza por su valor.

---

**Respuesta de la caza de errores:** `MTEA` debería ser `META`.

**Siguiente:** [tu código corre más de una vez… muchas más. →](03-otra-vez.md)

---

<!-- nav -->
[← 1 · Tu primera orden](01-tu-primera-orden.md) · [Índice](../README.md) · [3 · Otra vez, y otra vez, y otra vez →](03-otra-vez.md)
<!-- /nav -->
