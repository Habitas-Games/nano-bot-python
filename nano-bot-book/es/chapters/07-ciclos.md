# Capítulo 7 · Ciclos
<!-- nav -->
[← 6 · Construir cosas](06-construir-cosas.md) · [Índice](../README.md) · [8 · Crea tus propios comandos →](08-tus-propios-comandos.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/07-loops.md sha256:9eafcc0ef11d -->

*En este capítulo vas a hacer que Python haga lo mismo con cada elemento de
una lista, y lo vas a usar para encontrar la mejor opción entre muchas.*

**Mapa de práctica:** el mapa 4 de la Academy, *The nearest one*.

---

## Cuatro sitios, una aguja

Esta cámara tiene **cuatro** Habitas Points, y tienes AZN para una sola
aguja. Cada turno que tu NanoAI pasa caminando es un turno en que la
medicina no se está entregando, así que quieres el punto **más cercano**.

¿Cuál es el más cercano? Podrías calcularlo a mano y escribir la respuesta.
Pero en un mapa de verdad hay muchos puntos, otros bots, y las cosas
cambian. Tu código tiene que averiguarlo solo, mirando cada punto y
midiendo.

«Haz esto con cada punto» es un trabajo para un *ciclo*.

---

## `for`: una vez por cada elemento

```bash
./run.sh --book nano-bot-book/es/code/ch07/marcarlos_todos.py   # Linux, macOS
run --book nano-bot-book/es/code/ch07/marcarlos_todos.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        for sitio in map_info.habitas_points:         # una vez por CADA punto
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            self.mark(sitio.position, f"{pasos} pasos")

        nano_ai.say(f"veo {len(map_info.habitas_points)} puntos")
```

Ejecútalo. El bot no se mueve (este solo mira, así que no da estrellas),
pero cada Habitas Point recibe un anillo con su distancia:

![Cada punto marcado con su distancia](../../images/es/ch07-mark-them-all.png)

Así funciona el ciclo:

```python
        for sitio in map_info.habitas_points:
            ...las líneas con sangría...
```

Léelo así: *«Para cada sitio en la lista de Habitas Points, haz las líneas
con sangría.»* Python toma el primer punto, lo llama `sitio` y ejecuta las
líneas con sangría; luego toma el segundo punto, llama `sitio` a **ese**, y
vuelve a ejecutar las líneas; y así hasta que se acaba la lista. Cuatro
puntos, cuatro vueltas.

```
   vuelta 1:  sitio = punto A  →  mide A, marca A
   vuelta 2:  sitio = punto B  →  mide B, marca B
   vuelta 3:  sitio = punto C  →  mide C, marca C
   vuelta 4:  sitio = punto D  →  mide D, marca D
   (se acabó la lista: sigue después del ciclo)
```

El nombre después de `for` lo eliges tú. `sitio` es un buen nombre aquí
porque cada elemento es un sitio. Su valor cambia en cada vuelta.

La línea `nano_ai.say(...)` no tiene sangría debajo del `for`, así que se
ejecuta **una vez**, cuando el ciclo ya terminó.

> **Idea clave.** Escribes los pasos **una vez**. El ciclo los ejecuta para
> cada elemento, tenga la lista 4 elementos o 4.000.

> **Pruébalo.** Agrega `nano_ai.say(f"mirando {sitio.position}")` **dentro**
> del ciclo (con sangría debajo del `for`). La burbuja muestra un solo
> mensaje. ¿Cuál, y por qué? (Pista: gana el último `say` del turno.)

### Ya conocías un ciclo

¿Te acuerdas del ciclo del juego del capítulo 3? El juego ejecuta tu código
una y otra vez, turno tras turno. Un ciclo `for` es la misma idea, pero lo
controlas **tú**, y recorre una lista dentro de un solo turno.

---

## Encontrar el mejor

Medir cada punto es la mitad del trabajo. Ahora tenemos que **recordar el
mejor** mientras miramos. Es lo que harías tú con un montón de cartas: mira
la primera carta y quédatela en la mano; luego mira cada carta siguiente, y
si es mejor que la que tienes, cámbiala.

```bash
./run.sh --book nano-bot-book/es/code/ch07/el_mas_cercano.py   # Linux, macOS
run --book nano-bot-book/es/code/ch07/el_mas_cercano.py        # Windows
```

```python
COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        mejor = None                 # todavía no hay ninguno elegido
        pasos_del_mejor = 0
        for sitio in map_info.habitas_points:
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            if mejor is None or pasos < pasos_del_mejor:  # ¿el primero, o más cerca?
                mejor = sitio
                pasos_del_mejor = pasos
        # Aquí ya terminó el ciclo: mejor es el punto más cercano.

        self.mark(mejor.position, "el más cercano")
        if pasos_del_mejor == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", mejor.position)
        elif pasos_del_mejor > 1:
            nano_ai.move_to(mejor.position)
```

Ejecútalo. ⭐⭐⭐ El bot va directo al punto más cercano y planta ahí.

### `None`: todavía nada

```python
        mejor = None
```

`None` es el valor especial de Python para **«nada»**, o «todavía no
elegido». Antes de empezar el ciclo no hemos mirado ningún punto, así que
`mejor` es `None`. Se revisa con `is None`:

```python
            if mejor is None or pasos < pasos_del_mejor:
```

*«Si todavía no elegí ninguno, **o** este está más cerca que mi mejor hasta
ahora, entonces este es mi nuevo mejor.»* En la primera vuelta,
`mejor is None` es `True`, así que el primer punto siempre se vuelve el
mejor hasta ahora. Después de eso, un punto solo toma su lugar si está más
cerca.

Sigámoslo con los números del dibujo de arriba (9, 13, 5 y 17 pasos, en el
orden en que están en la lista):

| vuelta | pasos del sitio | mejor antes | ¿es mejor? | mejor después |
|---|---|---|---|---|
| 1 | 9 | `None` | sí (todavía nada) | 9 |
| 2 | 13 | 9 | no | 9 |
| 3 | 5 | 9 | sí | **5** |
| 4 | 17 | 5 | no | **5** |

Cuando el ciclo termina, `mejor` es el punto que está a 5 pasos. Este
patrón (empieza con nada, guarda el mejor hasta ahora, cámbialo cuando
encuentres uno mejor) se usa en todas partes: la vuelta más rápida, el
puntaje más alto, el precio más barato.

> **Pruébalo.** Cambia `<` por `>`. Ahora el bot busca el punto **más
> lejano**. Míralo ir. (Vas a perder las estrellas, claro.)
>
> **Pruébalo.** Cuenta cuántos puntos están a 10 pasos o menos. Pon
> `self.cerca = 0` al principio del turno (antes del ciclo), súmale 1 dentro
> del ciclo cuando `pasos <= 10`, y dilo después del ciclo.

> **Ojo.** La sangría decide qué está **dentro** del ciclo. Las líneas con
> sangría debajo del `for` se ejecutan una vez por elemento. Las líneas
> alineadas con el `for` se ejecutan una vez, después del ciclo. Si te
> equivocas, tu código igual funciona, pero hace algo bastante distinto,
> como estás a punto de ver.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch07/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch07/caza_de_errores.py        # Windows
```

```python
        for sitio in map_info.habitas_points:
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            if mejor is None or pasos < pasos_del_mejor:
                mejor = sitio
                pasos_del_mejor = pasos

            self.mark(sitio.position, "el más cercano")
            if pasos == 1 and map_info.azn_bank >= COSTO_AGUJA:
                nano_ai.build("NanoNeedle", sitio.position)
            elif pasos > 1:
                nano_ai.move_to(sitio.position)
```

No se rompe nada. Pero **todos** los puntos quedan marcados como «el más
cercano», y el bot se va caminando a la esquina más lejana. Cero
estrellas.

Hay dos cosas mal, y van juntas. Las últimas cinco líneas tienen sangría
**dentro** del ciclo, así que se ejecutan una vez por cada punto. En cada
vuelta el bot recibe una nueva orden `move_to`, y solo cuenta la **última**
orden del turno, así que camina hacia el punto que esté al final de la
lista. Y esas líneas usan `sitio` (el punto que el ciclo está mirando en
ese momento) en vez de `mejor` (el ganador).

Arréglalo para que la decisión se tome **una vez**, después de que el
ciclo encontró al ganador.

---

## Reto ⭐

En el mismo mapa, haz que el bot plante en el punto más cercano (como en
`el_mas_cercano.py`), **y** que en cada turno dibuje una línea desde el bot
hasta cada punto que **no** sea el más cercano, con
`self.line(nano_ai.position, sitio.position)`. Para eso necesitas un
segundo ciclo, después del primero.

**Extra:** ponle al punto más cercano una etiqueta con su distancia, como
`"el más cercano: 5"`.

(Respuesta: `code/answers/ch07_reto.py`.)

---

## Lo que aprendiste

- `for elemento in mi_lista:` ejecuta las líneas con sangría una vez por cada elemento.
- El nombre del ciclo (`sitio`) guarda un elemento distinto en cada vuelta.
- Las líneas después del ciclo (sin sangría debajo de él) se ejecutan una vez, cuando termina.
- **El mejor hasta ahora:** empieza con `None`, revisa cada elemento y cámbialo cuando encuentres uno mejor.
- `None` significa «nada»; se revisa con `is None`.
- Lo que está dentro o fuera del ciclo lo decide la sangría, y es importante.

## Palabras nuevas

- **ciclo** (*loop*): código que se repite.
- **ciclo for**: un ciclo que recorre una lista, un elemento a la vez.
- **None**: el valor de Python para «nada» o «todavía no elegido».
- **el mejor hasta ahora**: un patrón para encontrar lo más grande, lo más chico o lo más cercano de una lista.

---

**Respuesta de la caza de errores:** saca las últimas cinco líneas
**fuera** del ciclo (con 4 espacios menos de sangría, para que queden
alineadas con el `for`), y usa `mejor` y `pasos_del_mejor` en vez de
`sitio` y `pasos`. Eso es `el_mas_cercano.py`.

**Siguiente:** [crear tus propios comandos. →](08-tus-propios-comandos.md)

---

<!-- nav -->
[← 6 · Construir cosas](06-construir-cosas.md) · [Índice](../README.md) · [8 · Crea tus propios comandos →](08-tus-propios-comandos.md)
<!-- /nav -->
