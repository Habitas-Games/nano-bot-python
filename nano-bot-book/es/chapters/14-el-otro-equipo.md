# Capítulo 14 · El otro equipo
<!-- nav -->
[← 13 · En la niebla](13-en-la-niebla.md) · [Índice](../README.md) · [15 · Tu primera estrategia completa →](15-tu-primera-estrategia-completa.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/14-the-other-team.md sha256:9b891627d218 -->

*En este capítulo hay alguien más en el cuerpo, y quiere acabar con tu
aguja. Vas a leer lo que hace el enemigo, decidir qué importa más en cada
turno y poner a tus bots donde puedan servir de algo.*

**Mapa de práctica:** el mapa 10 de la Academy, *Hold the line*.

---

## Atacantes

Hasta ahora el otro equipo estaba dormido. Ya no. Un protocolo rival
encontró tu aguja, y le manda **atacantes**: recolectores que caminan hasta
tu aguja y le disparan desde 4 casillas. Llegan dos en el turno 20, dos más
en el turno 120 y tres en el turno 220.

Empiezas con 140 de AZN: una aguja (40) y cinco recolectores (20 cada uno).
La misión: mantener viva la aguja hasta el turno 400. Las estrellas extra:
destruir 4 atacantes y no perder ningún bot.

---

## Leer al enemigo

Conociste `map_info.visible_enemies` en el capítulo 13. Es una lista de
diccionarios, uno por cada bot enemigo que tu equipo puede ver en este
momento. Cada enemigo tiene un `"id"`, un `"type"` (tipo), una
`"position"` y `"hp"` (vida).

Los atacantes son **recolectores** enemigos, así que una comprensión de
lista los separa:

```python
        atacantes = [e for e in map_info.visible_enemies if e["type"] == "NanoCollector"]
```

Y después, ¿a quién dispararle? Aquí hay una función con una forma que ya
conoces bien, «el mejor hasta ahora», pero esta vez «el mejor» significa
**el que tiene menos vida**:

```python
def enemigo_mas_debil(enemigos):
    """El enemigo con menos vida, o None si no hay ninguno."""
    mejor = None
    for enemigo in enemigos:
        if mejor is None or enemigo["hp"] < mejor["hp"]:
            mejor = enemigo
    return mejor
```

Si todos los recolectores le disparan al atacante más débil, todos le
disparan al **mismo**. Cinco disparos por turno a un solo blanco: cae
rápido. Eso se llama *concentrar el fuego*.

---

## Lo primero es lo primero

Ahora un turno tiene mucho que hacer. Los recolectores tienen que disparar,
y el NanoAI tiene que plantar la aguja, construir recolectores y vigilar.
¿Qué va primero?

```python
        # Prioridad 1: disparar. Cada recolector, cada turno con un atacante a la vista.
        for recolector in recolectores:
            blanco = enemigo_mas_debil(atacantes)
            if blanco is not None:
                recolector.defend(blanco["position"])

        if nano_ai is None:
            return

        # Prioridad 2: la aguja.
        if aguja is None:
            ...camina hasta el lado del punto y plántala...
            return

        # Prioridad 3: más recolectores, hasta cinco.
        if len(recolectores) < 5 and map_info.azn_bank >= COSTO_RECOLECTOR:
            ...construye uno junto al NanoAI...
                return

        # Prioridad 4: vigilar.
        nano_ai.move_to(VIGIA)
```

Léelo de arriba abajo. Ese es el orden en que importan las cosas.
**Disparar está arriba de todo**, antes de cualquier `return`, así que pasa
en cada turno, incluso mientras el NanoAI está ocupado construyendo.
Después, cada trabajo del NanoAI termina con `return`, así que el NanoAI
solo hace el primero que corresponda.

Esta lista de «lo que más importa» se llama un conjunto de *prioridades*.
Escribirlas en orden, un bloque cada una, es la forma más simple de hacer
un bot que hace varios trabajos sin confundirse.

> **Idea clave.** Cuando un bot podría hacer varias cosas, escríbelas en
> orden de importancia. Gana la primera que corresponda; `return` detiene
> el resto. Lo que tiene que pasar **siempre** va primero, antes de
> cualquier `return`.

---

## Dónde pararse

Aquí está la misma estrategia, con un número cambiado:

```bash
./run.sh --book nano-bot-book/es/code/ch14/sobre_la_aguja.py   # Linux, macOS
run --book nano-bot-book/es/code/ch14/sobre_la_aguja.py        # Windows
```

```python
VIGIA = (9, 3)                           # justo sobre la aguja
```

El NanoAI vigila parado justo sobre la aguja. Suena seguro. Mira a los
atacantes: vienen por la aguja, y le disparan desde 4 casillas. Pero el
NanoAI solo ve 5 casillas a su alrededor, así que ve a un atacante cuando
ya casi está lo bastante cerca para disparar. Y el NanoAI está parado justo
donde caen los disparos. Lo pierdes en el turno 143, y la aguja en el turno
191. No hay estrellas.

Ahora la de verdad:

```bash
./run.sh --book nano-bot-book/es/code/ch14/defender_la_linea.py   # Linux, macOS
run --book nano-bot-book/es/code/ch14/defender_la_linea.py        # Windows
```

```python
VIGIA = (13, 3)                          # delante de la aguja, hacia el rival
```

Cuatro casillas delante de la aguja, hacia el lado de donde vienen los
atacantes. Ahora el NanoAI los ve mucho antes de que puedan disparar, y los
cinco recolectores tienen tiempo de derribar a cada uno. Cuatro atacantes
destruidos para el turno 138, la aguja ni siquiera rasguñada, ningún bot
perdido. ⭐⭐⭐

![El vigía delante de la aguja](../../images/es/ch14-hold-the-line.png)

> **Pruébalo.** Dispárale al atacante más cercano en vez de al más débil:
> en el ciclo, usa `enemigo_mas_cercano(recolector.position, atacantes)` (ya
> está en el archivo). Primero adivina: ¿mejor o peor? Después prueba con
> `VIGIA = (11, 3)`.

> **Pruébalo.** Dale a cada recolector un atacante **distinto**. Vas a
> necesitar un contador, como los nodos del capítulo 10:
> `blanco = atacantes[numero % len(atacantes)] if atacantes else None`.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch14/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch14/caza_de_errores.py        # Windows
```

Cinco recolectores, un vigía… y no se dispara ni un tiro. No se rompe
nada. Aquí va un truco de detective del capítulo 9: haz que el NanoAI
**diga** cuántos atacantes encontró el código. Agrega
`nano_ai.say(f"atacantes: {len(atacantes)}")` al final, ejecútalo y mira la
burbuja cuando haya un atacante justo ahí.

---

## Reto ⭐

¿Cuántos atacantes vinieron? Guarda una lista con los ids de los atacantes
que viste, `self.vistos = []` en `__init__`. En cada turno, por cada
atacante, haz `append` de su `"id"` si todavía `not in` (no está en) la
lista. Haz que el NanoAI diga `vi 3 atacantes`. Conserva las tres
estrellas.

(Respuesta: `code/answers/ch14_reto.py`.)

---

## Lo que aprendiste

- `map_info.visible_enemies` es la lista de enemigos a la vista; separa
  los que te importan por su `"type"`.
- **Concentrar el fuego**: todos le disparan al mismo blanco, así que cae
  rápido.
- **Prioridades**: escribe los trabajos de un bot en orden de importancia;
  gana el primero que corresponda.
- Lo que tiene que pasar siempre va antes de cualquier `return`.
- Dónde se para un bot puede importar más que lo que hace.

## Palabras nuevas

- **atacante** (*raider*): un bot enemigo enviado a destruir algo tuyo.
- **concentrar el fuego** (*focus fire*): que todos tus bots le disparen al mismo blanco.
- **prioridad**: qué tan importante es un trabajo comparado con los demás.

---

**Respuesta de la caza de errores:** la lista de atacantes pide
`e["type"] == "Collector"`. No existe ningún tipo de bot llamado
`Collector`: los recolectores enemigos son `"NanoCollector"`, igual que
los tuyos. Así que la lista siempre está vacía, y nadie dispara. El `say`
muestra `atacantes: 0` aunque haya un atacante a plena vista.

**Siguiente:** [tu primera estrategia completa. →](15-tu-primera-estrategia-completa.md)

---

<!-- nav -->
[← 13 · En la niebla](13-en-la-niebla.md) · [Índice](../README.md) · [15 · Tu primera estrategia completa →](15-tu-primera-estrategia-completa.md)
<!-- /nav -->
