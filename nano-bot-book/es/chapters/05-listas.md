# Capítulo 5 · Listas
<!-- nav -->
[← 4 · Tomar decisiones](04-tomar-decisiones.md) · [Índice](../README.md) · [6 · Building things (en inglés) →](../../chapters/06-building-things.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/05-lists.md sha256:7d943fae7af7 -->

*En este capítulo vas a guardar muchos valores en un solo lugar, vas a
recorrer una ruta de cualquier tamaño y vas a conocer el error más famoso
de la programación: pasarse uno del final.*

**Mapa de práctica:** el mapa 2 de la Academy, *Waypoints*.

---

## Demasiados nombres

En el capítulo 4 el bot visitaba tres paradas, llamadas `PRIMERA`,
`SEGUNDA` y `TERCERA`, con un `if` o un `elif` para cada una. Ahora imagina
una ruta con veinte paradas: veinte nombres, veinte `elif`. Tiene que haber
una forma mejor.

La hay. En vez de un nombre para cada parada, guardas **todas** las paradas
en un solo valor, en orden. Ese valor se llama *lista*.

```python
RUTA = [(4, 2), (17, 2), (10, 8)]
```

Una lista se escribe con **corchetes** `[ ]`, con comas entre los
elementos. Esta tiene tres posiciones. Una lista puede tener cualquier cosa:
números, textos, posiciones, hasta bots. La usas desde el capítulo 1:
`my_bots` es una lista de tus bots.

```
            índice:    0          1          2
                  ┌──────────┬──────────┬──────────┐
   RUTA   ──►     │  (4, 2)  │ (17, 2)  │ (10, 8)  │
                  └──────────┴──────────┴──────────┘
```

---

## Sacar cosas de una lista

Cada elemento tiene un **índice**, su lugar en la fila, contando desde 0.
Ya lo hiciste con las tuplas en el capítulo 2:

| Escribes | Obtienes |
|---|---|
| `RUTA[0]` | `(4, 2)`, el primer elemento |
| `RUTA[1]` | `(17, 2)`, el segundo |
| `RUTA[2]` | `(10, 8)`, el tercero |
| `RUTA[-1]` | `(10, 8)`, el **último** (los negativos cuentan desde el final) |
| `len(RUTA)` | `3`, cuántos elementos hay |

`len` viene de *length*, «largo». Fíjate en el patrón: la lista tiene `3`
elementos, y el último índice es `2`. **El último índice siempre es uno
menos que el largo.** Tenlo en mente. Va a volver en la caza de errores.

Así que `my_bots[0]`, que escribes desde el capítulo 1, significa «el primer
elemento de la lista de mis bots».

> **Ojo.** Las listas usan corchetes `[1, 2, 3]`; las tuplas usan paréntesis
> `(1, 2)`. La gran diferencia: una lista se puede cambiar después de
> hacerla (agregar cosas, quitar cosas); una tupla se queda como está. Las
> posiciones son tuplas porque la dirección de una casilla nunca cambia.

---

## Una ruta de cualquier tamaño

```bash
./run.sh --book nano-bot-book/es/code/ch05/ruta.py   # Linux, macOS
run --book nano-bot-book/es/code/ch05/ruta.py        # Windows
```

```python
RUTA = [(4, 2), (17, 2), (10, 8)]       # una lista: tres posiciones, en orden


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.parada = 0                  # un índice: 0 es la primera parada

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = RUTA[self.parada]

        ultima_parada = len(RUTA) - 1   # len() cuenta los elementos: 3, así que el último índice es 2
        if nano_ai.position == destino and self.parada < ultima_parada:
            self.parada += 1
            destino = RUTA[self.parada] # elige el nuevo destino de una vez

        nano_ai.say(f"parada {self.parada + 1} de {len(RUTA)}")
        self.line(nano_ai.position, destino)
        nano_ai.move_to(destino)
```

Córrelo. ⭐⭐⭐

El truco está en lo que recuerda el bot. En el capítulo 4, `self.destino`
guardaba una **posición**. Aquí, `self.parada` guarda un **número**: en qué
parada vamos. `RUTA[self.parada]` convierte ese número en una posición.
Pasar a la siguiente parada ahora siempre es la misma línea,
`self.parada += 1`, sin importar cuántas paradas haya.

Dos cosas más para notar:

- **`and`** («y») une dos preguntas: el bot pasa a la siguiente parada solo
  si está sobre el destino **y** todavía no está en la última parada. Las
  dos tienen que ser `True`. Vas a conocer bien `and` en el próximo
  capítulo.
- El bot dice `parada 1 de 3`, no `parada 0 de 3`. Las computadoras cuentan
  desde 0 y las personas desde 1, así que le sumamos 1 cuando le mostramos
  el número a una persona.

> **Pruébalo.** Agrega una cuarta parada al final de `RUTA`, como `(2, 8)`.
> Córrelo. No cambiaste ninguna otra línea, y sigue funcionando. Ese es el
> poder de una lista.
>
> **Pruébalo.** Haz que la ruta visite las paradas al revés. Solo tienes que
> cambiar la lista. (¿Todavía ganas la estrella de «antes del turno 65»?)
>
> **Pruébalo.** Cambia `RUTA[self.parada]` por `RUTA[-1]`. ¿Qué hace el bot
> ahora?

---

## Vuelta tras vuelta: patrullar

¿Y si el bot no tuviera que quedarse al final, sino regresar al principio y
hacerlo todo otra vez, como un guardia que patrulla?

```bash
./run.sh --book nano-bot-book/es/code/ch05/patrulla.py   # Linux, macOS
run --book nano-bot-book/es/code/ch05/patrulla.py        # Windows
```

```python
        if nano_ai.position == destino:
            self.parada = (self.parada + 1) % len(RUTA)  # 0, 1, 2, 0, 1, 2, ...
            if self.parada == 0:
                self.vueltas += 1
            destino = RUTA[self.parada]
```

¿Te acuerdas del `%` del capítulo 2? Da el **residuo** de una división.
Con 3 paradas:

| `self.parada + 1` | `% 3` da | porque |
|---|---|---|
| 1 | 1 | 1 ÷ 3 es 0, sobra 1 |
| 2 | 2 | 2 ÷ 3 es 0, sobra 2 |
| 3 | **0** | 3 ÷ 3 es 1, sobra **0** |

Así que el índice va 0, 1, 2 y después regresa a 0, para siempre. Nunca
puede llegar a 3. Los programadores usan `% len(algo)` todo el tiempo para
dar vueltas en círculo.

Cada vez que el índice regresa a 0, el bot terminó una vuelta, y las cuenta
en `self.vueltas`. Mira el globo.

> **Pruébalo.** Agrega un segundo `if` para que el bot deje de patrullar
> después de 2 vueltas.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch05/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch05/caza_de_errores.py        # Windows
```

```python
        if nano_ai.position == destino:
            self.parada += 1
            destino = RUTA[self.parada]
```

Este es tramposo. Córrelo: ¡el bot visita todas las paradas y ganas las tres
estrellas! Pero sigue mirando. Unos turnos después, la línea
`destino = RUTA[self.parada]` se pone roja:

`IndexError: list index out of range` («el índice de la lista está fuera de
rango»)

Y la pista (en inglés): *«The list is shorter than you think… Check
`len(my_list)` before using [i]»*, o sea, «la lista es más corta de lo que
crees… revisa `len(mi_lista)` antes de usar [i]».

¿Qué pasó? Cuando el bot llegó a la última parada, `self.parada` valía `2`,
el último índice. El código le sumó uno de todas formas, quedó en `3`, y le
pidió `RUTA[3]`, un elemento que no existe. Una lista de tres elementos
tiene los índices 0, 1 y 2. No hay un cuarto asiento en la fila.

Esto se llama un error de *pasarse por uno* (en inglés, *off-by-one*): irse
uno más allá del final. Probablemente es el error más famoso de toda la
programación. Todos los programadores lo han escrito, muchas veces. Ahora
lo vas a reconocer en cuanto veas `index out of range`.

¿Puedes arreglarlo? (`ruta.py` muestra una forma, y `patrulla.py` otra.)

---

## Reto ⭐

Escribe una ruta que visite las tres paradas numeradas, después regrese a
donde empezó el bot, `(2, 5)`, y se quede ahí. Haz que el bot diga
`"¡en casa!"` cuando regrese.

Usa una lista para la ruta, un número en `self` para recordar la parada, y
`len()` para que nunca se pase del final. Gana las tres estrellas.

(Respuesta: `code/answers/ch05_reto.py`.)

---

## Lo que aprendiste

- Una **lista** guarda muchos valores en orden: `[a, b, c]`.
- `mi_lista[0]` es el primer elemento; `mi_lista[-1]` es el último.
- `len(mi_lista)` cuenta los elementos. El último índice es `len(mi_lista) - 1`.
- Recuerda **en qué elemento vas** (un número) y la lista hace el resto.
- `% len(mi_lista)` hace que un índice dé vueltas en círculo.
- Un **IndexError** significa que pediste un elemento más allá del final:
  un error de **pasarse por uno**.

## Palabras nuevas

- **lista**: muchos valores en orden, entre corchetes.
- **elemento**: un valor dentro de una lista.
- **índice**: el lugar de un elemento en una lista, contando desde 0.
- **len**: cuántos elementos tiene una lista.
- **error de pasarse por uno** (*off-by-one*): un error donde una cuenta tiene uno de más o uno de menos.
- **IndexError**: el error de Python que significa «no hay ningún elemento en ese índice».

---

**Respuesta de la caza de errores:** solo pasa a la siguiente parada si
todavía hay una:
`if nano_ai.position == destino and self.parada < len(RUTA) - 1:`.
O da la vuelta con `self.parada = (self.parada + 1) % len(RUTA)`.

**Siguiente:** [construir cosas, y gastar con inteligencia (capítulo 6, en inglés) →](../../chapters/06-building-things.md)

---

<!-- nav -->
[← 4 · Tomar decisiones](04-tomar-decisiones.md) · [Índice](../README.md) · [6 · Building things (en inglés) →](../../chapters/06-building-things.md)
<!-- /nav -->
