# Capítulo 8 · Crea tus propios comandos
<!-- nav -->
[← 7 · Ciclos](07-ciclos.md) · [Índice](../README.md) · [9 · ¿Qué estoy haciendo? →](09-que-estoy-haciendo.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/08-your-own-commands.md sha256:7ff51dd397a8 -->

*En este capítulo vas a escribir funciones: comandos que inventas tú, con
nombres que eliges tú, y que puedes usar una y otra vez.*

**Mapa de práctica:** el mapa 4 de la Academy, *The nearest one* (otra
vez).

---

## La misma suma, una y otra vez

Mira los últimos capítulos. ¿Cuántas veces escribiste esto?

```python
pasos = abs(x - px) + abs(y - py)
```

Muchas. Y cada vez tuviste que separar primero las posiciones en `x`, `y`,
`px` y `py`. Funciona, pero es largo, y es fácil equivocarse al escribir
una copia y no las otras.

Desde el capítulo 1 estás *llamando* comandos que escribió otra gente:
`move_to`, `say`, `len`, `abs`. Ahora vas a escribir los tuyos. Un comando
que escribes tú se llama *función*.

---

## Una función: `def`

```bash
./run.sh --book nano-bot-book/es/code/ch08/con_funciones.py   # Linux, macOS
run --book nano-bot-book/es/code/ch08/con_funciones.py        # Windows
```

```python
def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
```

Esa es una función completa. Parte por parte:

```
   def distancia(a, b):
   ─┬─ ────┬──── ──┬──
    │      │       └── sus parámetros: los datos que necesita, con nombre
    │      └── su nombre: como la vas a llamar
    └── «definir»: estoy creando un comando nuevo
```

- **`def`** viene de *define* (definir): «aquí hay un comando nuevo».
- **`distancia`** es su nombre. Elige nombres que digan lo que hace.
- **`(a, b)`** son sus *parámetros*, los datos que necesita. Dentro de la
  función, `a` y `b` son nombres para las posiciones que le entregues.
- El texto entre comillas triples `"""..."""` es un *docstring*: un
  comentario que dice qué hace la función. En VS Code aparece cuando pasas
  el mouse sobre el nombre.
- **`return`** (devolver) le entrega la respuesta a quien la llamó.

Ahora, en cualquier parte de tu archivo, puedes escribir:

```python
pasos = distancia(nano_ai.position, sitio.position)
```

Python salta a la función con `a` igual a la posición del bot y `b` igual a
la posición del sitio, calcula la suma, y `return` trae el número de
vuelta. Así `pasos` recibe la respuesta.

```
   distancia((9, 5), (12, 7))
        │
        ▼   a = (9, 5),  b = (12, 7)
   return abs(9 - 12) + abs(5 - 7)   →   3 + 2   →   5
        │
        ▼
   pasos = 5
```

> **Idea clave.** Una función le pone un **nombre** a un pedazo de código.
> Una vez que funciona, puedes dejar de pensar en *cómo* funciona y
> simplemente usarla, como usas `abs()` sin preguntarte cómo hace Python
> para quitar el signo menos.

---

## Funciones que usan funciones

El ejemplo tiene una segunda función, que usa la primera:

```python
def mas_cercano(aqui, sitios):
    """El sitio más cercano a aqui."""
    mejor = None
    for sitio in sitios:
        if mejor is None or distancia(aqui, sitio.position) < distancia(aqui, mejor.position):
            mejor = sitio
    return mejor
```

Es el ciclo del «mejor hasta ahora» del capítulo 7, envuelto con un nombre.
Le das una posición y una lista de sitios, y te devuelve el sitio más
cercano.

Con esas dos funciones, la parte principal de la estrategia queda corta:

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = mas_cercano(nano_ai.position, map_info.habitas_points).position

        self.mark(destino, "el más cercano")
        pasos = distancia(nano_ai.position, destino)
        if pasos == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", destino)
        elif pasos > 1:
            nano_ai.move_to(destino)
```

Ejecútalo. ⭐⭐⭐ Hace exactamente lo mismo que `el_mas_cercano.py` en el
capítulo 7. La diferencia está en cómo se **lee**: *«el destino es la
posición del Habitas Point más cercano»*. Puedes entender el plan sin leer
las cuentas.

Las funciones van al principio del archivo, **fuera** de la clase, sin
sangría. Eso significa que cualquier parte de tu archivo las puede usar.

> **Pruébalo.** Escribe una función `esta_al_lado(a, b)` que devuelva `True`
> cuando dos casillas estén exactamente a un paso. (Una línea:
> `return distancia(a, b) == 1`.) Úsala en el `if`.
>
> **Pruébalo.** Escribe `mas_lejano(aqui, sitios)`. Es `mas_cercano` con un
> signo cambiado.

---

## Una función que da órdenes

Las funciones no solo calculan. También pueden dar órdenes.

```bash
./run.sh --book nano-bot-book/es/code/ch08/caja_de_herramientas.py   # Linux, macOS
run --book nano-bot-book/es/code/ch08/caja_de_herramientas.py        # Windows
```

```python
def plantar_aguja(constructor, punto):
    """Lleva al constructor junto al punto y construye una aguja encima.
    Devuelve True en el turno en que construye, y False mientras camina."""
    if distancia(constructor.position, punto) == 1:
        constructor.build("NanoNeedle", punto)
        return True
    constructor.move_to(punto)
    return False
```

`plantar_aguja` recibe un **bot** y una **posición**. No le importa cuál
bot ni cuál punto: dale cualquier NanoAI y cualquier Habitas Point y
camina hasta ahí y planta. Eso es lo que hace tan útiles a las funciones:
la escribes una vez y la usas para cada aguja que vayas a plantar.

Fíjate en los dos `return`. Una función se detiene en el momento en que
llega a un `return`. Si el bot está al lado del punto, construye y devuelve
`True` de inmediato, y las líneas de abajo nunca se ejecutan. Si no, camina
y devuelve `False`.

Ahora el código principal se lee como un plan:

```python
        if map_info.azn_bank < COSTO_AGUJA:
            nano_ai.say("todo gastado: ¡aguja plantada!")
        elif plantar_aguja(nano_ai, destino):
            nano_ai.say("¡construyendo!")
```

> **Pruébalo.** Agrégale un tercer parámetro, `etiqueta`, a `plantar_aguja`,
> y haz que llame a `self.mark(...)`… un momento, ¿puede? `self` pertenece a
> la estrategia, no a la función. Pruébalo y lee el error. Después haz que
> la función reciba la etiqueta y la diga con `constructor.say(etiqueta)`.

### Tu caja de herramientas

De aquí en adelante, los ejemplos del libro empiezan con unas cuantas
funciones pequeñas arriba, como `distancia`, `mas_cercano` y `buscar`. Son
tu **caja de herramientas**. Los programadores de verdad arman cajas de
herramientas así durante años y se las llevan de un proyecto a otro.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch08/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch08/caza_de_errores.py        # Windows
```

```python
def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    abs(a[0] - b[0]) + abs(a[1] - b[1])
```

El error salta en el turno 1, y la línea roja está dentro de `mas_cercano`,
no de `distancia`:

`TypeError: '<' not supported between instances of 'NoneType' and 'NoneType'`

(«`<` no se puede usar entre `NoneType` y `NoneType`».) La pista dice:
*"You compared two things that can't be ordered, e.g. a number with None."*
(«Comparaste dos cosas que no se pueden ordenar, por ejemplo un número con
None».)

Aquí va el trabajo de detective. `mas_cercano` compara dos distancias con
`<`. El error dice que los dos lados eran `None`, nada de nada. Entonces
`distancia` no devolvió nada. ¿Por qué? Mira `distancia` con cuidado.
Calcula la suma… ¿y luego qué hace con ella?

Sin `return`, una función hace su trabajo y tira la respuesta a la basura.
Entonces Python devuelve `None`. Es una trampa muy común: el error aparece
donde se **usa** el valor que falta, que no siempre es donde **está** la
equivocación.

---

## Reto ⭐

Escribe estas funciones y úsalas para plantar en el punto más cercano:

1. `pasos_hasta(bot, punto)`: la distancia desde un bot hasta una posición.
2. `puntos_libres(sitios)`: una lista nueva con solo los sitios que tienen
   `owner_id == -1`. (Empieza con una lista vacía, `resultado = []`,
   recorre los sitios, y agrega los libres con `resultado.append(sitio)`.
   Después `return resultado`.)
3. Planta en el punto **libre** más cercano.

(Respuesta: `code/answers/ch08_reto.py`.)

---

## Lo que aprendiste

- `def nombre(parametros):` crea un comando nuevo, una **función**.
- Los **parámetros** son los datos que necesita una función, con un nombre dentro de ella.
- `return` entrega una respuesta, y detiene la función.
- Sin `return`, una función devuelve `None`.
- Un docstring `"""..."""` dice qué hace una función.
- Las funciones pueden llamar a otras funciones, y pueden darles órdenes a los bots.
- Con buenos nombres de funciones, tu código principal se lee como un plan.

## Palabras nuevas

- **función**: un pedazo de código con nombre que puedes llamar una y otra vez.
- **def**: la palabra que define una función.
- **parámetro**: el nombre de un dato que recibe una función.
- **argumento**: el valor real que le pasas cuando la llamas.
- **return**: devolver un valor desde una función.
- **docstring**: el texto entre comillas triples que describe una función.

---

**Respuesta de la caza de errores:** a `distancia` le falta el `return`:
`return abs(a[0] - b[0]) + abs(a[1] - b[1])`.

**Siguiente:** [un bot que sabe lo que está haciendo. →](09-que-estoy-haciendo.md)

---

<!-- nav -->
[← 7 · Ciclos](07-ciclos.md) · [Índice](../README.md) · [9 · ¿Qué estoy haciendo? →](09-que-estoy-haciendo.md)
<!-- /nav -->
