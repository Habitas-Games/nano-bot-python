<!-- translated-from: docs/TUTORIAL.md sha256:e0e62d7e99c0 -->
# Tutorial de nano-bot: arma una estrategia competitiva en 4 etapas

> En algún lugar bajo la piel, un tratamiento está fallando. Tienes 1500
> turnos para llevar la medicina adonde tiene que ir, y no puedes pilotear
> el enjambre: escribes la mente que lleva consigo. Lee la historia
> completa en [`LORE.md`](LORE.md); esta página pone en marcha tu primer
> enjambre.

**¿Recién empiezas a programar?** Lee primero el
[libro](https://github.com/Habitas-Games/nano-bot-python/blob/master/nano-bot-book/es/README.md)
o [`learn_to_program.html`](learn_to_program.html): enseñan Python desde
cero usando el enjambre. Esta página da por hecho que sabes leer un ciclo
`for`.

Cada etapa es una **estrategia completa que se puede ejecutar**. Cópiala
en `strategies/mi_estrategia.py`, ejecútala, mírala, y pasa a la
siguiente. Cada número de abajo se midió ejecutando de verdad estos
archivos, sin inventar nada.

¿Primera vez aquí? Lee primero [`STRATEGY_API.md`](STRATEGY_API.md) (es toda
la API en una página). Después vuelve.

El código usa los nombres de la API, que están en inglés; los comentarios
van en español.

**Ejecuta cualquier etapa:**

```bash
python run_headless.py --map maps/bone_maze.json \
    --strategy_a strategies/mi_estrategia.py \
    --strategy_b strategies/example_strategy.py --seed 5
```

(En Windows, usa `.venv\Scripts\python` y pon todo en una sola línea, sin
las `\`.)

…o abre `python main.py`, aprieta **Play**, haz clic en la tarjeta Cyan o
Amber para elegir tu archivo, y aprieta **Start match** para mirarla.

---

## Etapa 1: sumar puntos (plantar una aguja)

Lo mínimo para poner un número en el marcador: llevar el NanoAI al Habitas
Point libre más cercano y plantar una NanoNeedle sobre él. Una aguja vacía
da **5 puntos por turno**.

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def choose_injection_point(self, map_info):
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):
        ai = next((b for b in my_bots if b.type == "NanoAI" and b.is_alive), None)
        if ai is None:
            return
        if any(b.type == "NanoNeedle" and b.is_alive for b in my_bots):
            return                                    # ya tenemos uno
        free = [h for h in map_info.habitas_points if h.owner_id == -1]
        if not free:
            return
        pt = min(free, key=lambda h: abs(h.position[0] - ai.position[0])
                                   + abs(h.position[1] - ai.position[1])).position
        if abs(ai.position[0] - pt[0]) + abs(ai.position[1] - pt[1]) == 1:
            if map_info.azn_bank >= 40:               # una NanoNeedle cuesta 40
                ai.build("NanoNeedle", pt)            # se construye SOBRE el punto
        else:
            ai.move_to(pt)
```

**Medido: 21.945 puntos** en total en tres mapas (Bone Maze, Circulation,
Spinal Canal; semilla 5, contra `example_strategy`): una aguja vacía que
gana 5 por turno.

Dos reglas hacen el trabajo aquí: tienes que estar **exactamente a 1
casilla** para `build()`, y la aguja va **sobre** el Habitas Point, no al
lado.

---

## Etapa 2: tener una economía (alimentar la aguja)

Una aguja vacía da 5 por turno. Una aguja con AZN da **20 + 2 × AZN**: una
llena da 220 por turno. Así que construye un NanoCollector, recolecta AZN y
llévalo a la aguja. La aguja gasta 1 de AZN cada 10 turnos, así que conviene
llevar cargas chicas seguido (5 de AZN) en vez de esperar a que el
recolector se llene.

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def choose_injection_point(self, map_info):
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):
        ai     = next((b for b in my_bots if b.type == "NanoAI" and b.is_alive), None)
        col    = next((b for b in my_bots if b.type == "NanoCollector" and b.is_alive), None)
        needle = next((b for b in my_bots if b.type == "NanoNeedle" and b.is_alive), None)
        if ai is None:
            return

        # Orden de construcción: primero el recolector (paga todo), después la aguja.
        if col is None and map_info.azn_bank >= 20:
            x, y = ai.position
            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                cell = map_info.get_cell(nx, ny)
                if cell is not None and not cell.is_bone:
                    ai.build("NanoCollector", (nx, ny))
                    break
        elif needle is None:
            free = [h for h in map_info.habitas_points if h.owner_id == -1]
            if free:
                pt = min(free, key=lambda h: abs(h.position[0] - ai.position[0])
                                           + abs(h.position[1] - ai.position[1])).position
                if abs(ai.position[0] - pt[0]) + abs(ai.position[1] - pt[1]) == 1:
                    if map_info.azn_bank >= 40:
                        ai.build("NanoNeedle", pt)
                else:
                    ai.move_to(pt)

        # Ciclo del recolector: llevar AZN a la aguja, o ir a buscar más.
        if col is not None:
            node = min((n for n in map_info.azn_nodes if n.quantity > 0),
                       key=lambda n: abs(n.position[0] - col.position[0])
                                   + abs(n.position[1] - col.position[1]), default=None)
            if needle is not None and col.azn >= 5:
                if col.position == needle.position:
                    col.transfer_to(needle.position)   # tiene que estar PARADO encima
                else:
                    col.move_to(needle.position)
            elif node is not None:
                if col.position == node.position:
                    col.collect_from(node.position)    # tiene que estar PARADO encima
                else:
                    col.move_to(node.position)
```

**Medido: 167.792 puntos en los mismos tres mapas, casi 8 veces la
etapa 1.**

La regla de oro que hay que aprenderse: `collect_from()` y `transfer_to()`
solo funcionan mientras el bot está **parado sobre** la casilla. No se
puede actuar a distancia.

---

## Etapa 3: sobrevivir a un atacante (el salto más grande que vas a dar)

La etapa 2 se ve muy bien hasta que alguien le dispara. Medido contra
`example_combat` (8 mapas × 3 semillas):

| | contra example_combat |
|---|---|
| Etapa 2 (sin defensa) | **2 de 24 victorias** |
| Etapa 3 (con defensa) | **20 de 24 victorias** |

Una economía pura es una presa fácil: cuando todos tus bots desaparecen,
la partida termina y gana el lado que sigue en pie, tenga los puntos que
tenga. La defensa necesita tres piezas trabajando *juntas*:

1. **Visión**: un NanoExplorer (ve 30 casillas) estacionado en la aguja.
   Con niebla de guerra solo ves a los enemigos que están dentro del radio
   de visión de un bot tuyo, y todo salvo el Explorer está casi ciego
   mientras un atacante dispara desde 12 casillas.
2. **Un muro de reacción**: cuando se ve a un atacante, el NanoAI pone un
   NanoWall en la línea de fuego. Las construcciones se resuelven *antes*
   que los ataques, así que el muro le gana al disparo.
3. **Responder el fuego**: tu recolector es el único bot con un arma.

Las tres vienen como un *mixin* reutilizable, así que no tienes que
escribir la geometría:

```python
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.reactive_defense import ReactiveDefenseMixin


class MyStrategy(ReactiveDefenseMixin, NanoStrategy):   # <-- hereda el mixin
    def choose_injection_point(self, map_info):
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):
        ai     = next((b for b in my_bots if b.type == "NanoAI" and b.is_alive), None)
        col    = next((b for b in my_bots if b.type == "NanoCollector" and b.is_alive), None)
        needle = next((b for b in my_bots if b.type == "NanoNeedle" and b.is_alive), None)
        if ai is None:
            return

        if col is None and map_info.azn_bank >= 20:
            x, y = ai.position
            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                cell = map_info.get_cell(nx, ny)
                if cell is not None and not cell.is_bone:
                    ai.build("NanoCollector", (nx, ny))
                    break
        elif needle is None:
            free = [h for h in map_info.habitas_points if h.owner_id == -1]
            if free:
                pt = min(free, key=lambda h: abs(h.position[0] - ai.position[0])
                                           + abs(h.position[1] - ai.position[1])).position
                if abs(ai.position[0] - pt[0]) + abs(ai.position[1] - pt[1]) == 1:
                    if map_info.azn_bank >= 40:
                        ai.build("NanoNeedle", pt)
                else:
                    ai.move_to(pt)
        else:
            # La aguja está puesta: ahora el mixin maneja al AI. Construye la
            # torre de vigía, después pone muros de reacción, después hace guardia.
            self.run_defense_ai(map_info, ai, needle, my_bots)

        if needle is not None:
            self.park_watchtower(map_info, my_bots, needle)   # mantiene la vista sobre la aguja

        if col is not None:
            if self.shoot_back(map_info, col):
                return                                        # atacante a tiro: dispara en vez de eso
            node = min((n for n in map_info.azn_nodes if n.quantity > 0),
                       key=lambda n: abs(n.position[0] - col.position[0])
                                   + abs(n.position[1] - col.position[1]), default=None)
            if needle is not None and col.azn >= 5:
                if col.position == needle.position:
                    col.transfer_to(needle.position)
                else:
                    col.move_to(needle.position)
            elif node is not None:
                if col.position == node.position:
                    col.collect_from(node.position)
                else:
                    col.move_to(node.position)
```

Ese solo cambio te lleva de casi nunca ganarle a un agresor a ganarle
alrededor del 83 % de las veces.

**El costo, dicho con honestidad:** en una partida *pacífica* la etapa 3
hace un poco menos que la etapa 2 (medido: 166.869 contra 167.792): la
torre de vigía y los muros cuestan AZN que si no estaría en tu aguja. Estás
comprando un seguro. Vale la pena contra cualquier cosa que dispare, y por
eso el reflejo solo gasta en muros cuando de verdad se ve a un atacante, en
vez de mantener una fortificación permanente.

---

## Etapa 4: competir por la cima

Ya tienes la forma de una estrategia de verdad. Lo que separa la cima de la
tabla del medio, más o menos en orden de cuánto rinde:

**Análisis de rutas.** Toda estrategia simple elige sus destinos por
distancia en línea recta (Manhattan). Eso solo es correcto en mapas
abiertos: con terreno de verdad, un nodo a 9 casillas puede costar *más*
que uno a 12 casillas por un pasillo despejado (moverse cuesta 2, 3 o 4
turnos por casilla según la densidad, ∓2 en los torrentes sanguíneos).
Ejecutar tu propio Dijkstra sobre `map_info.get_cell(...)` para elegir el
destino que de verdad sale más barato le gana a adivinar en línea recta.
Dos trampas cuando lo hagas: mide desde un origen **quieto** (tu aguja) y
**comprométete** con el destino elegido, o el orden cambia en cada turno a
medida que tu bot se mueve y se queda oscilando sin llegar nunca; y guarda
el resultado, porque tienes un límite de **50 ms por turno**.

**Eliminar células blancas.** `defend()` funciona sobre los peligros, no
solo sobre los bots enemigos, y no vuelven a aparecer. Entre 15 y 25 turnos
de fuego de un recolector eliminan para siempre una patrulla que si no le
cobraría peaje a tu línea de suministro durante toda la partida.

**Expandirse, pero solo cuando es seguro.** Dos agujas ganan más que una
aguja fortificada (el doble de la base de 20 puntos). Pero no se pueden
defender las dos, así que expándete solo mientras nada te amenace.
Expandirse bajo presión es exactamente como una economía ambiciosa pierde
contra un agresor.

**Conocer el ciclo de los estilos.** Medido en 48 partidas por pareja
(8 mapas × 3 semillas × los dos lados):

```
agresión  le gana a  economía ambiciosa  le gana a  defensa atrincherada  le gana a  agresión
  45/48                    39/48                          39/48
```

No hay un plan que sea el mejor: elige uno y cubre su debilidad.

---

## Adónde seguir

- [`STRATEGY_API.md`](STRATEGY_API.md): la referencia completa de la API.
- [La guía para participantes](participant_guide.html): las mecánicas a fondo
  (niebla, peligros, línea de visión, puntaje, cómo hacer mapas).
- `strategies/`: una demostración enfocada por cada mecánica; mira la lista
  en la guía.
- Depurar: si tus bots se congelan, mira el panel **play-by-play** de la
  ventana de la partida: ahí se informan los errores y los turnos que
  pasan de 50 ms, con la excepción.
