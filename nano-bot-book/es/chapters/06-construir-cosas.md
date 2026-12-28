# Capítulo 6 · Construir cosas
<!-- nav -->
[← 5 · Listas](05-listas.md) · [Índice](../README.md) · [7 · Ciclos →](07-ciclos.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/06-building-things.md sha256:28954f3825c0 -->

*En este capítulo tu NanoAI construye su primera NanoNeedle. Vas a contar
pasos, revisar tu presupuesto y combinar preguntas con `and`, `or` y
`not`.*

**Mapa de práctica:** el mapa 3 de la Academy, *Plant a needle*.

---

## El sitio receptor

Recuerda la misión: llevar la medicina a lugares especiales en lo profundo
del cuerpo. Esos lugares se llaman **Habitas Points**. Una **NanoNeedle**
(una aguja) plantada sobre uno empieza a entregar medicina, y así es como
ganas puntos.

Tu NanoAI es el único bot que puede construir. Construir cuesta **AZN**, la
misma medicina que estás entregando, y se toma del *banco* de tu equipo.
Una aguja cuesta **40**. En este mapa empiezas con 40 exactos: alcanza para
una aguja, y no hay segunda oportunidad.

Hay una regla sobre construir que atrapa a todo el mundo:

> **Idea clave.** Un NanoAI construye en una casilla que está **exactamente
> a un paso**: a la izquierda, a la derecha, arriba o abajo. No en su propia
> casilla, ni a dos pasos.

Así que el plan es: camina hacia el punto y, en el turno en que estés **al
lado**, construye.

![Las casillas desde donde puedes construir, y los pasos hasta el punto](../../images/es/ch06-build-next-to.png)

Los números son cuántos pasos hay desde cada casilla hasta el Habitas
Point. Las casillas verdes están a 1 paso: construye desde ahí.

---

## Contar pasos

¿Cuántos pasos hay entre el bot y el punto? Los bots no se mueven en
diagonal, así que son los pasos **a lo ancho** más los pasos **hacia
abajo**:

```
   bot en (11, 4), punto en (15, 4):   ancho 15 - 11 = 4, abajo 4 - 4 = 0  →  4 pasos
   bot en (15, 6), punto en (15, 4):   ancho 15 - 15 = 0, abajo 4 - 6 = -2 →  ¿2 pasos?
```

Un momento: ¿«abajo -2»? Si el bot está **debajo** del punto, la resta da
un número negativo. Los pasos no pueden ser negativos. Necesitas el tamaño
del número sin su signo. Python tiene una función para eso, `abs()`, que
viene de *valor absoluto*:

| Escribes | Obtienes |
|---|---|
| `abs(4)` | `4` |
| `abs(-2)` | `2` |
| `abs(0)` | `0` |

Entonces el número de pasos es:

```python
distancia = abs(x - px) + abs(y - py)
```

Esta forma de medir se llama *distancia Manhattan*, por el barrio de
Manhattan en Nueva York, donde las calles forman una cuadrícula y los taxis
no pueden cruzar en diagonal a través de los edificios. Tus bots están en
la misma situación.

---

## Plántala

```bash
./run.sh --book nano-bot-book/es/code/ch06/plantar.py   # Linux, macOS
run --book nano-bot-book/es/code/ch06/plantar.py        # Windows
```

```python
COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        punto = map_info.habitas_points[0].position    # la lista de puntos del juego

        x, y = nano_ai.position
        px, py = punto
        distancia = abs(x - px) + abs(y - py)         # pasos a lo ancho + pasos hacia abajo

        nano_ai.say(f"{distancia} pasos, banco {map_info.azn_bank}")

        if distancia == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", punto)        # construye SOBRE el punto, desde al lado
        elif distancia > 1:
            nano_ai.move_to(punto)
```

Ejecútalo. El bot cuenta los pasos hacia atrás, se detiene al lado del
punto y construye. ⭐⭐⭐

Cosas nuevas:

- `map_info.habitas_points` es una **lista** (¡capítulo 5!) con todos los
  Habitas Points del mapa. Aquí hay solo uno, así que `[0]` lo toma, y
  `.position` es su `(x, y)`.
- `map_info.azn_bank` es cuánto AZN tiene tu equipo para gastar.
- `nano_ai.build("NanoNeedle", punto)` construye. Necesita dos datos:
  **qué** construir (un texto con el nombre del tipo de bot) y **dónde**.
  El costo se descuenta del banco en ese mismo momento.

Mira la burbuja en el turno en que construye: el banco pasa de 40 a 0.

> **Pruébalo.** Borra la línea `elif distancia > 1:` y quítale la sangría a
> `nano_ai.move_to(punto)` para que quede como un `else:`. Ejecútalo. ¿Qué
> pasa después de construir la aguja? Mira «What your code did» (lo que
> hizo tu código).
>
> **Pruébalo.** Cambia `COSTO_AGUJA` a `50`. Ahora el bot cree que no le
> alcanza. ¿Qué hace cuando llega?

---

## Unir preguntas: `and`, `or`, `not`

El `if` de arriba hace **dos** preguntas a la vez, unidas con `and` (y).

| Escribes | Es `True` cuando… |
|---|---|
| `a and b` | las **dos** son verdaderas |
| `a or b` | **al menos una** es verdadera |
| `not a` | `a` es **falsa** |

Piensa en una puerta con dos cerraduras: solo se abre si la cerradura A
**y** la cerradura B están abiertas. Una tienda que acepta efectivo **o**
tarjeta te deja pagar con cualquiera de los dos. **Not** (no) da vuelta la
respuesta.

Las preguntas también se pueden guardar en variables con buenos nombres, y
eso hace que los `if` largos sean mucho más fáciles de leer:

```bash
./run.sh --book nano-bot-book/es/code/ch06/constructor_cuidadoso.py   # Linux, macOS
run --book nano-bot-book/es/code/ch06/constructor_cuidadoso.py        # Windows
```

```python
        plantada = sitio.owner_id != -1               # -1 significa que todavía no es de nadie
        al_lado = distancia == 1
        alcanza = map_info.azn_bank >= COSTO_AGUJA

        if plantada:
            nano_ai.say("¡aguja plantada!")
            nano_ai.stop()
        elif al_lado and alcanza:
            nano_ai.build("NanoNeedle", punto)
        elif not al_lado:
            nano_ai.move_to(punto)
        else:
            nano_ai.say("no alcanza el AZN")          # al lado, pero sin dinero
```

Léelo en voz alta: *«Si está plantada, dilo y quédate quieto. Si no, si
estoy al lado y me alcanza, construye. Si no, si no estoy al lado, camina.
Si nada de eso, estoy al lado pero no me alcanza.»*

`plantada`, `al_lado` y `alcanza` guardan cada una `True` o `False`.
`sitio.owner_id` dice de quién es un Habitas Point: `-1` significa de nadie,
así que `!= -1` significa «de alguien». Y `nano_ai.stop()` es la orden de
quedarse quieto este turno.

> **Pruébalo.** Cambia `elif al_lado and alcanza:` por
> `elif al_lado or alcanza:`. Primero adivina: ¿cuándo construiría? Ejecútalo
> y lee «What your code did». (Al bot le alcanza desde el turno 1, así que
> intenta construir desde el otro lado del mapa, falla, y lo vuelve a
> intentar en cada turno. ¡Nunca llega a la línea `elif not al_lado`, así
> que nunca camina!)

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch06/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch06/caza_de_errores.py        # Windows
```

```python
        if distancia == 0:
            nano_ai.build("NanoNeedle", punto)
        else:
            nano_ai.move_to(punto)
```

Ejecútalo. No hay línea roja ni reporte de error. El bot camina justo hasta
quedar encima del punto, y no se construye nada. Cero estrellas.

Este es el tipo de error más tramposo: el programa funciona perfecto, solo
que hace lo que no debe. Python no te puede avisar, porque para Python no
hay nada mal. Lo tienes que encontrar mirando lo que pasó.

Avanza por los turnos y lee **What your code did**. En el turno en que el
bot está parado sobre el punto, intenta construir, y el panel dice:

*build failed: the cell must be next to the NanoAI (1 step, no diagonals)
and not bone*

(«no se pudo construir: la casilla tiene que estar al lado del NanoAI, a 1
paso, sin diagonales, y no ser hueso».)

Ahora vuelve a leer la Idea clave del principio de este capítulo.

> **Idea clave.** «Funciona» y «hace lo correcto» son cosas distintas.
> Cuando el resultado está mal pero nada se rompe, ve más despacio, avanza
> turno por turno y compara lo que le **dijiste** al bot con lo que
> **querías** decir.

---

## Reto ⭐

Escribe un constructor que solo construya si **todo** esto es verdad: está
al lado del punto, el banco tiene suficiente AZN, **y** el punto todavía no
es de nadie. Pon cada pregunta en su propia variable con un buen nombre,
como en `constructor_cuidadoso.py`.

**Extra:** haz que el bot diga cuántos turnos tardó en llegar al lado del
punto (usa `map_info.turn`), y que lo siga diciendo en cada turno después.

(Respuesta: `code/answers/ch06_reto.py`.)

---

## Lo que aprendiste

- Un **NanoAI** construye en una casilla que está exactamente a **un paso**. Camina hasta el lado y luego construye.
- `nano_ai.build("NanoNeedle", punto)` construye; el costo sale de `map_info.azn_bank`.
- **Pasos entre dos casillas** = `abs(x - px) + abs(y - py)`, la distancia Manhattan.
- `abs()` quita el signo menos.
- `and` necesita las dos, `or` necesita una, `not` da vuelta.
- Ponle nombre a tus preguntas: `alcanza = map_info.azn_bank >= 40`.
- Un programa puede funcionar sin romperse y aun así estar mal. Avanza turno por turno y lee lo que hizo.

## Palabras nuevas

- **Habitas Point**: un lugar del cuerpo donde una aguja entrega medicina.
- **NanoNeedle**: el bot que plantas sobre un Habitas Point para ganar puntos. No se puede mover.
- **banco de AZN**: el AZN de tu equipo, que se gasta al construir.
- **abs / valor absoluto**: un número sin su signo menos.
- **distancia Manhattan**: pasos a lo ancho más pasos hacia abajo.
- **and / or / not**: palabras que combinan o dan vuelta `True` y `False`.

---

**Respuesta de la caza de errores:** no puedes construir en la casilla
donde estás parado. Construye cuando `distancia == 1`, y camina solo
mientras `distancia > 1`.

**Siguiente:** [ciclos, y cómo encontrar el mejor entre muchos. →](07-ciclos.md)

---

<!-- nav -->
[← 5 · Listas](05-listas.md) · [Índice](../README.md) · [7 · Ciclos →](07-ciclos.md)
<!-- /nav -->
