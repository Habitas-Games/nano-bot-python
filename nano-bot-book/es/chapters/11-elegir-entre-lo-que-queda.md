# Capítulo 11 · Elegir entre lo que queda
<!-- nav -->
[← 10 · Muchos bots a la vez](10-muchos-bots.md) · [Índice](../README.md) · [12 · ¡Cuidado! →](12-cuidado.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/11-choosing-whats-left.md sha256:878f5c1a1c49 -->

*En este capítulo el NanoAI se queda con cinco Habitas Points, uno tras
otro. Vas a hacer una lista de lo que todavía está libre, elegir de ella y
descubrir qué pasa cuando un bot cambia de idea a cada rato.*

**Mapa de práctica:** el mapa 7 de la Academy, *Spread out*.

---

## Cinco sitios, alcanza para todos

Este mapa tiene cinco Habitas Points, y tienes 200 de AZN: justo cinco
agujas. La misión pide al menos cuatro, y las cinco para una estrella
extra.

En el capítulo 7 el NanoAI elegía el punto más cercano. Era fácil, porque
nada cambiaba nunca. Aquí la lista de opciones se **achica**: cada aguja
que plantas es un punto menos para elegir.

---

## Una lista de lo que está libre

Cada Habitas Point sabe de quién es. `sitio.owner_id` es `-1` cuando no es
de nadie. Así que esta línea hace una lista de los libres:

```python
        libres = [sitio for sitio in map_info.habitas_points if sitio.owner_id == -1]
```

Es la comprensión de lista del capítulo 10, con otra pregunta al final.
Como se ejecuta **en cada turno**, la lista siempre está al día: planta una
aguja y, al turno siguiente, ese punto ya no está en ella.

```bash
./run.sh --book nano-bot-book/es/code/ch11/repartirse.py   # Linux, macOS
run --book nano-bot-book/es/code/ch11/repartirse.py        # Windows
```

```python
        if len(libres) == 0:                     # ya no queda nada que tomar
            nano_ai.stop()
            nano_ai.say("¡todos míos!")
            return
        if map_info.azn_bank < COSTO_AGUJA:      # no alcanza para otra
            nano_ai.stop()
            nano_ai.say("sin AZN")
            return

        destino = mas_cercano(nano_ai.position, libres)
        self.mark(destino.position, "siguiente")
        plantar_aguja(nano_ai, destino.position)
        nano_ai.say(f"quedan {len(libres)}")
```

Primero van dos revisiones, y cada una termina el turno con `return`:
¿queda algo?, ¿podemos pagarlo? Solo después elige. `mas_cercano` y
`plantar_aguja` son las funciones de la caja de herramientas del
capítulo 8, sin cambios.

Mira cómo la burbuja cuenta hacia atrás: `quedan 5`, `quedan 4`… Cuatro
puntos para el turno 64, los cinco para el turno 78. ⭐⭐⭐

> **Ojo.** Pregunta siempre «¿la lista está vacía?» **antes** de elegir de
> ella. `mas_cercano` de una lista vacía devuelve `None`, y `None.position`
> se rompe. (Vas a ver justo eso en la caza de errores.)

> **Pruébalo.** Cambia `mas_cercano(nano_ai.position, libres)` por
> `libres[0]`, el primer punto libre de la lista. ¿Siguen las tres
> estrellas? ¿Cuándo aparece ahora `¡todos míos!`?

---

## Cambiar de idea

¿Y si el NanoAI fuera al punto libre **más lejano**? Primero los lejanos y
los cercanos a la vuelta: suena como un plan.

```bash
./run.sh --book nano-bot-book/es/code/ch11/cambio_de_idea.py   # Linux, macOS
run --book nano-bot-book/es/code/ch11/cambio_de_idea.py        # Windows
```

El único cambio es una palabra: `mas_lejano` en vez de `mas_cercano`. Mira
al NanoAI. Da un paso hacia arriba… luego uno hacia abajo… luego hacia
arriba… Y así durante 400 turnos. Cero estrellas.

¿Qué está pasando? En cada turno el código vuelve a **elegir**. Estos son
los dos puntos lejanos, el de arriba a la derecha en (25, 2) y el de abajo
a la derecha en (23, 10), y a cuántos pasos está cada uno:

```
   NanoAI en   arriba-der.   abajo-der.   el más lejano es…    da un paso…
   (3, 5)          25            25       empate: arriba-der.    arriba
   (3, 4)          24            26       abajo-der.             abajo
   (3, 5)          25            25       empate: arriba-der.    arriba
   (3, 4)          24            26       abajo-der.             abajo
   …
```

Cada paso hacia arriba acerca el punto de arriba a la derecha, así que el
**otro** pasa a ser el más lejano, y el NanoAI se da vuelta. (Cuando dos
están igual de lejos, gana el que aparece primero en la lista.) Nunca llega
a ningún lado, porque nunca se queda con una decisión.

Ir primero al más cercano no tiene este problema: caminar hacia el punto
más cercano lo acerca todavía más, así que sigue siendo el más cercano.
Pero la mayoría de los buenos planes no tienen tanta suerte.

---

## Decídete

El arreglo es algo que ya conoces del capítulo 9: **recordar**. Guarda la
elección en `self`, y solo vuelve a elegir cuando no te quede otra.

```bash
./run.sh --book nano-bot-book/es/code/ch11/decidete.py   # Linux, macOS
run --book nano-bot-book/es/code/ch11/decidete.py        # Windows
```

```python
        lugares_libres = [sitio.position for sitio in libres]
        if self.destino not in lugares_libres:   # no hay nada elegido, o ya lo ocuparon
            self.destino = mas_lejano(nano_ai.position, libres).position

        self.mark(self.destino, "siguiente")
        plantar_aguja(nano_ai, self.destino)
```

La palabra nueva aquí es `in` (en). `cosa in una_lista` es `True` si la cosa
está en algún lugar de la lista, y `not in` es lo contrario. Al principio
`self.destino` es `None`, que no está en la lista, así que el NanoAI elige.
Después de eso, se queda con su elección hasta que la aguja está plantada y
el punto ya no está libre.

Ahora camina directo a la esquina lejana, planta y sigue con el próximo.
Los cinco para el turno 234. ⭐⭐⭐ Más lento que ir primero al más cercano
(turno 78), pero funciona.

> **Idea clave.** Si tu código vuelve a elegir en cada turno, un cambio
> pequeño puede hacer que la elección vaya y vuelva. Recuerda la elección
> en `self`, y solo vuelve a elegir cuando la elección vieja deje de tener
> sentido.

> **Pruébalo.** En `decidete.py`, vuelve a cambiar `mas_lejano` por
> `mas_cercano`. ¿Es tan rápido como `repartirse.py`? ¿Por qué?

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch11/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch11/caza_de_errores.py        # Windows
```

El NanoAI debería plantar cinco agujas. Nunca se mueve, y el reporte del
error aparece en el turno 1. Lee las variables: ¿qué hay en `libres`?
Después lee con mucho cuidado la línea que crea `libres`.

---

## Reto ⭐

Ayúdate a ver lo que ve el código. A partir de `repartirse.py`, marca
**cada** punto libre con a cuántos pasos está, como `12 pasos`. Vas a
necesitar un ciclo `for` sobre `libres`, `distancia` y `self.mark`.
Conserva las tres estrellas.

(Respuesta: `code/answers/ch11_reto.py`.)

---

## Lo que aprendiste

- Haz una lista nueva de lo que queda **en cada turno**, con una
  comprensión de lista.
- Revisa que la lista no esté vacía, y que puedes pagar, **antes** de elegir.
- Volver a elegir en cada turno puede hacer que un bot cambie de idea para siempre.
- Recuerda una elección en `self`, y solo vuelve a elegir cuando haga falta.
- `cosa in una_lista` pregunta «¿está ahí?»; `not in` pregunta lo contrario.

## Palabras nuevas

- **owner_id**: de quién es un Habitas Point; `-1` significa de nadie.
- **`in`**: pregunta si algo está en una lista.

---

**Respuesta de la caza de errores:** la comprensión de lista dice
`sitio.owner_id != -1`, «los puntos que **sí** tienen dueño». Al principio
nada es de nadie, así que `libres` es `[]`, `mas_cercano` devuelve `None`,
y `destino.position` se rompe. Debería ser `== -1`. (Y por eso importa la
revisión de la lista vacía: esta versión se la saltó.)

**Siguiente:** [¡cuidado! →](12-cuidado.md)

---

<!-- nav -->
[← 10 · Muchos bots a la vez](10-muchos-bots.md) · [Índice](../README.md) · [12 · ¡Cuidado! →](12-cuidado.md)
<!-- /nav -->
