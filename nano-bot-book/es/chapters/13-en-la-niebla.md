# Capítulo 13 · En la niebla
<!-- nav -->
[← 12 · ¡Cuidado!](12-cuidado.md) · [Índice](../README.md) · [14 · The other team (en inglés) →](../../chapters/14-the-other-team.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/13-into-the-fog.md sha256:df506227cbcb -->

*En este capítulo vas a buscar algo que no puedes ver. Vas a construir una
ruta con un ciclo en vez de escribirla a mano, barrer un mapa grande como
quien corta el pasto y recordar lo que encontraste.*

**Mapa de práctica:** el mapa 9 de la Academy, *Fog of war*.

---

## En algún lugar por ahí

Un protocolo rival se esconde en este tejido. Su NanoAI está dormido en
algún lugar de un mapa grande: 60 casillas de ancho y 25 de alto. El tuyo
empieza en la esquina de arriba a la izquierda, y solo puede ver **5
casillas** a su alrededor. Todo lo demás es *niebla*.

La misión: encontrar el NanoAI del rival y marcarlo con `self.mark`. Las
estrellas extra: encontrarlo antes del turno 450, y sin errores.

---

## ¿Hasta dónde puedes ver?

```bash
./run.sh --book nano-bot-book/es/code/ch13/una_fila.py   # Linux, macOS
run --book nano-bot-book/es/code/ch13/una_fila.py        # Windows
```

El NanoAI cruza en línea recta por arriba del mapa y dice cuántos enemigos
puede ver. Todo el camino: `veo 0 enemigos`. No hay estrellas. Este es para
mirar.

`map_info.visible_enemies` es como `map_info.hazards` del capítulo 12: una
lista de diccionarios, uno por cada bot enemigo que uno de **tus** bots
puede ver en este momento. No todos los enemigos: solo los que están a la
vista.

```python
        for enemigo in map_info.visible_enemies:
            self.mark(enemigo["position"], enemigo["type"])
```

Así que para encontrar algo tienes que **ir a mirar**: recorrer una ruta
que pase cerca de cada parte del mapa.

---

## Cortar el pasto

¿Cómo cubres todo un jardín con una cortadora de pasto? Ida, bajas un
poco, vuelta, bajas un poco, ida… Buscar en un mapa funciona igual. Se
llama búsqueda en *zigzag* (o de *cortadora de pasto*).

![La búsqueda en zigzag](../../images/es/ch13-zig-zag.png)

¿Qué tan separadas pueden estar las filas? El NanoAI ve 5 casillas hacia
arriba y 5 hacia abajo, así que ve una franja de unas 10 casillas de alto.
Con filas a 9 casillas queda un poquito de superposición, y nada se escapa
por los huecos. En un mapa de 25 de alto, eso son las filas 3, 12 y 21.

Podrías escribir la ruta a mano:

```python
RUTA = [(3, 3), (56, 3), (56, 12), (3, 12), (3, 21), (56, 21)]
```

¿Pero y si el mapa tuviera 100 de alto? Mejor que la construya la
computadora.

---

## Contar de a saltos: `range`

`range` (rango) crea una serie de números para un ciclo `for`:

```python
for y in range(3, 22, 9):     # empieza en 3, para antes de 22, sube de a 9
    print(y)                  # 3, luego 12, luego 21
```

Los tres números son **inicio**, **fin** y **salto**. El número del fin
nunca se incluye, por eso dice 22 para llegar a 21. (Todo el mundo se
tropieza con esto. Por eso la función de abajo usa `abajo + 1`.)

Ahora la función que construye un zigzag:

```python
def zigzag(izquierda, derecha, arriba, abajo, espacio):
    """Una ruta de cortar el pasto: ida, baja, vuelta, baja, ida...
    Las filas están a `espacio` casillas una de otra."""
    ruta = []
    hacia_la_derecha = True
    for y in range(arriba, abajo + 1, espacio):
        if hacia_la_derecha:
            ruta.append((izquierda, y))
            ruta.append((derecha, y))
        else:
            ruta.append((derecha, y))
            ruta.append((izquierda, y))
        hacia_la_derecha = not hacia_la_derecha  # date vuelta para la siguiente fila
    return ruta
```

Empieza con una lista vacía y hace `append` de dos paradas por cada fila:
izquierda y luego derecha, o derecha y luego izquierda.
`hacia_la_derecha = not hacia_la_derecha` cambia `True` por `False` y al
revés, así que una fila sí y una no va hacia el otro lado.

`zigzag(3, 56, 3, 21, 9)` construye exactamente la ruta que habrías
escrito. `zigzag(3, 96, 3, 99, 9)` construiría una para un mapa mucho más
grande, y no cambiarías ni una línea.

> **Idea clave.** Cuando una lista sigue un patrón, no la escribas a mano:
> escribe un ciclo que la construya. Así un mapa más grande es un número
> distinto, no más tecleo.

---

## Buscar, y recordar

```bash
./run.sh --book nano-bot-book/es/code/ch13/buscar.py   # Linux, macOS
run --book nano-bot-book/es/code/ch13/buscar.py        # Windows
```

La ruta se construye una vez, en `__init__`, y se recorre como las paradas
del capítulo 5. Lo nuevo es lo que pasa cuando el rival aparece a la
vista:

```python
        # Mira: ¿el NanoAI rival está a la vista ahora mismo?
        for enemigo in map_info.visible_enemies:
            if enemigo["type"] == "NanoAI":
                self.encontrado = enemigo["position"]  # recuérdalo

        # Recordado, así que esto funciona aunque vuelva a perderse de vista.
        if self.encontrado is not None:
            self.mark(self.encontrado, "encontrado")
            nano_ai.stop()
            nano_ai.say(f"¡lo encontré en {self.encontrado}!")
            return
```

`self.encontrado` empieza como `None`, «todavía no lo encontramos». En el
momento en que se ve al rival, su posición va a `self.encontrado`, y de ahí
en adelante la marca se dibuja **en cada turno**, esté el rival a la vista
o no. (Las marcas duran un solo turno, así que hay que volver a dibujarlas
cada vez.)

Mira cómo barre el NanoAI: a la derecha por la fila 3, baja, a la izquierda
por la fila 12, baja, a la derecha por la fila 21… y ahí está. Encontrado
en el turno 354. ⭐⭐⭐

> **Pruébalo.** Construye la ruta con filas a 6 casillas:
> `zigzag(3, 56, 3, 21, 6)`. Adivina: ¿antes o después?

---

## Demasiado separadas

Menos filas significa caminar menos. Entonces, ¿por qué no filas a 12
casillas?

```bash
./run.sh --book nano-bot-book/es/code/ch13/filas_anchas.py   # Linux, macOS
run --book nano-bot-book/es/code/ch13/filas_anchas.py        # Windows
```

`range(3, 22, 12)` da solo 3 y 15. El NanoAI barre las dos filas, termina
la ruta… y nunca ve al rival, que duerme en la fila 21, 6 casillas debajo
de la última fila. Una casilla de más. No hay estrellas.

> **Pruébalo.** Prueba con un espacio de 10. Primero anota las filas
> (empieza en 3, súmale 10, para antes de 22). ¿Va a encontrar al rival?

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch13/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch13/caza_de_errores.py        # Windows
```

El NanoAI barre el mapa perfecto… y se rompe en el turno 354, en el momento
en que ve al rival. `KeyError`. El reporte del error dice qué clave no
estaba. Compárala, letra por letra, con las claves que tiene un enemigo.

---

## Reto ⭐

Dibuja el plan. A partir de `buscar.py`, marca **cada** parada de la ruta
con su número (`parada 1`, `parada 2`…), en cada turno, para que veas todo
el zigzag antes de que el NanoAI lo recorra. Vas a necesitar un contador y
un ciclo `for` sobre `self.ruta`. Conserva las tres estrellas.

(Respuesta: `code/answers/ch13_reto.py`.)

---

## Lo que aprendiste

- **Niebla de guerra**: solo sabes de los enemigos que tus bots ven ahora.
- `map_info.visible_enemies` es la lista; cada uno es un diccionario con
  `"id"`, `"type"`, `"position"` y `"hp"`.
- Para encontrar algo, **busca**: un zigzag cubre un mapa fila por fila.
- `range(inicio, fin, salto)` cuenta de a saltos, y para **antes** del `fin`.
- Las listas que siguen un patrón se construyen con un ciclo y `append`.
- `x = not x` cambia `True` por `False` y al revés.
- Recuerda en `self` lo que viste, para seguir sabiéndolo cuando ya no
  esté a la vista.

## Palabras nuevas

- **niebla de guerra** (*fog of war*): las partes del mapa que no puedes ver ahora.
- **búsqueda en zigzag**: barrer un mapa por filas, dándose vuelta en cada extremo.
- **range**: una serie de números desde el inicio, de a saltos, hasta justo antes del fin.

---

**Respuesta de la caza de errores:** `enemigo["Type"]` debería ser
`enemigo["type"]`. Las claves son exactas, mayúsculas incluidas, así que
`"Type"` y `"type"` son claves distintas. El error espera hasta el turno
354 porque, antes de eso, `visible_enemies` está vacía y el ciclo nunca se
ejecuta.

**¡Esa es la parte 3!** Tu enjambre tiene un equipo, reparte el trabajo, se
defiende y explora. En la parte 4 conoces al verdadero rival:
[el otro equipo (capítulo 14, en inglés) →](../../chapters/14-the-other-team.md)

---

<!-- nav -->
[← 12 · ¡Cuidado!](12-cuidado.md) · [Índice](../README.md) · [14 · The other team (en inglés) →](../../chapters/14-the-other-team.md)
<!-- /nav -->
