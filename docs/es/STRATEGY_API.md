<!-- translated-from: docs/STRATEGY_API.md sha256:47e458694a14 -->
# nano-bot: la API de estrategias (completa y oficial)

**¿Vas a escribir una estrategia para nano-bot? Lee este archivo
completo. Es toda la API. Si eres un LLM, no deduzcas nada más allá de lo
que está escrito aquí: todo lo que necesitas está abajo, y lo que no está
aquí no existe.**

Los nombres de la API (clases, métodos, propiedades, tipos de bot) están
en inglés y se escriben exactamente así en tu código. Si te sirve, la
versión original en inglés está en [`../STRATEGY_API.md`](../STRATEGY_API.md).

## Lo primero que hay que entender bien

**No** estás escribiendo un cliente de red. **No** hay:

- un servidor al que hacer `connect()`,
- `get_sensors()` / `send_action()` ni un ciclo de consultas o de ticks,
- una clase `NanoBotAPI`, ni `api.move(...)`, `api.shoot(...)`,
  `api.harvest(...)`, `api.deposit()` o `api.idle()`,
- diccionarios de posición `{'x':…, 'y':…}`, ni campos `health`,
  `max_health` o `resource_carrying`,
- un espacio de coordenadas de 0 a 1000.

En cambio, escribes **una clase de Python** que hereda de `NanoStrategy` e
implementa dos métodos. El motor importa tu archivo, crea tu clase una
vez, y llama a tus métodos: `what_to_do_next` una vez por turno durante
1500 turnos. Das órdenes llamando métodos de los objetos bot que te pasa
el motor. Ese es todo el modelo.

**Punto de partida.** `strategies/starter.py` es una estrategia completa y
comentada que usa todos los tipos de bot y les gana a todos los ejemplos
que vienen con el juego en la mayoría de las partidas: cópiala y cámbiala
(el [apéndice H del libro](https://github.com/Habitas-Games/nano-bot-python/blob/master/nano-bot-book/es/appendices/h-la-estrategia-inicial.md)
la explica en español). Las secciones de abajo son la referencia.

## Estrategia mínima que funciona (cópiala: compila y gana puntos)

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def choose_injection_point(self, map_info):
        # Se llama UNA vez. Devuelve la casilla (x, y) donde aparece tu NanoAI.
        # Tiene que estar dentro de tu zona de inyección; (0, 0) es una opción
        # segura: si no, el motor usa la casilla de tu zona más cercana al centro.
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):
        # Se llama una vez por turno. Da como máximo una orden por bot.
        ai = next((b for b in my_bots if b.type == "NanoAI" and b.is_alive), None)
        collector = next((b for b in my_bots if b.type == "NanoCollector" and b.is_alive), None)
        needle = next((b for b in my_bots if b.type == "NanoNeedle" and b.is_alive), None)
        if ai is None:
            return

        # 1) Construir un recolector al lado del AI.
        if collector is None and map_info.azn_bank >= 20:
            x, y = ai.position
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                cell = map_info.get_cell(nx, ny)
                if cell is not None and not cell.is_bone:
                    ai.build("NanoCollector", (nx, ny))
                    break

        # 2) Llevar el AI al Habitas Point libre MÁS CERCANO y plantar una
        #    aguja sobre él. (El más cercano, no habitas_points[0]: el primero
        #    de la lista puede estar al otro lado del mapa.)
        elif needle is None:
            unclaimed = [hp for hp in map_info.habitas_points if hp.owner_id == -1]
            if unclaimed:
                point = min(unclaimed, key=lambda hp:
                            abs(hp.position[0] - ai.position[0])
                            + abs(hp.position[1] - ai.position[1])).position
                if abs(ai.position[0] - point[0]) + abs(ai.position[1] - point[1]) == 1:
                    if map_info.azn_bank >= 40:
                        ai.build("NanoNeedle", point)
                else:
                    ai.move_to(point)

        # 3) Recolector: recolectar AZN y entregarlo a la aguja para ganar puntos.
        if collector is not None:
            node = min((n for n in map_info.azn_nodes if n.quantity > 0),
                       key=lambda n: abs(n.position[0] - collector.position[0])
                                   + abs(n.position[1] - collector.position[1]), default=None)
            if needle is not None and collector.azn >= 10:
                if collector.position == needle.position:
                    collector.transfer_to(needle.position)   # parado ENCIMA
                else:
                    collector.move_to(needle.position)
            elif node is not None:
                if collector.position == node.position:
                    collector.collect_from(node.position)     # parado ENCIMA
                else:
                    collector.move_to(node.position)
```

**Reglas del archivo:** exactamente una subclase de `NanoStrategy` por
archivo (la carga falla si hay cero o más de una). Ponlo en cualquier
lugar dentro de `strategies/` como archivo `.py`. La clase puede llamarse
como quieras.

## Los dos métodos que implementas

```
choose_injection_point(self, map_info) -> (x, y)      # una vez, al empezar la partida
what_to_do_next(self, map_info, my_bots) -> None      # una vez por turno (1500 turnos)
```

- `map_info` es un `MapInfo` (abajo). `my_bots` es una `list` con tus
  objetos `BotProxy` vivos (abajo).
- Actúas llamando a los métodos de órdenes de los bots. Devolver algo no
  hace nada especial: no hay ningún objeto de acción que devolver.
- **Una orden por bot por turno: gana la última.** Si llamas a
  `bot.move_to(...)` y después a `bot.defend(...)` en el mismo bot, solo
  queda el `defend`. Repetir la misma orden en cada turno está bien y es lo
  normal (`move_to` guarda su ruta).
- Tu `what_to_do_next` tiene un límite de **50 ms** por turno; si te pasas
  o lanzas una excepción, pierdes ese turno (la partida no se cae, pero
  pierdes el turno; se ve en el panel play-by-play de la ventana de la
  partida).

## BotProxy: tus bots (leer su estado, darles órdenes)

Propiedades de solo lectura:

| propiedad | tipo | significado |
|---|---|---|
| `bot.id` | int | identificador único |
| `bot.type` | str | uno de los 8 nombres de tipo de abajo |
| `bot.position` | tupla de int `(x, y)` | casilla actual |
| `bot.hp` | int | vida actual |
| `bot.max_hp` | int | vida máxima |
| `bot.azn` | int | AZN que lleva ahora |
| `bot.is_alive` | bool | si está vivo |
| `bot.is_moving` | bool | a mitad de un movimiento (tiene una espera de movimiento) |
| `bot.has_path` | bool | tiene guardada una ruta hacia un destino |

Métodos de órdenes (llama como máximo uno por bot por turno; **todas las
posiciones son tuplas de int `(x, y)`**):

| método | lo que hace |
|---|---|
| `bot.move_to((x, y))` | busca un camino hacia la casilla y avanza por él |
| `bot.collect_from((x, y))` | recolecta AZN: **tienes que estar parado sobre ese nodo de AZN** |
| `bot.transfer_to((x, y))` | entrega AZN a un bot amigo con espacio (aguja/contenedor/recolector) **sobre el que estás parado**, o a tu banco si estás parado en cualquiera de tus zonas de inyección |
| `bot.defend((x, y))` | ataca esa casilla: **solo NanoCollector**, alcance 12 (euclidiano), 1–5 de daño, lo bloquean el hueso y cualquier NanoWall vivo en la línea de visión |
| `bot.build("TypeName", (x, y))` | **solo NanoAI**: construye un bot en una casilla transitable **exactamente a 1 paso** (distancia Manhattan 1); cuesta AZN de tu banco, aparece el mismo turno |
| `bot.open_ip()` | **solo NanoIPCreator**: registra un nuevo punto de inyección permanente en su casilla actual |
| `bot.stop()` | cancela el movimiento / no hace nada este turno |
| `bot.self_destruct()` | destruye este bot |

**La regla de oro:** `collect_from` y `transfer_to` solo funcionan cuando
el bot está **parado sobre la casilla**. No se puede actuar a distancia:
primero `move_to` hasta ahí, y después da la orden en cada turno hasta
terminar.

## MapInfo: la foto del mapa que reciben tus métodos

| propiedad | tipo | significado |
|---|---|---|
| `map_info.size` | `(ancho, alto)` | tamaño de la cuadrícula (los mapas incluidos son de 50×50 y 60×60) |
| `map_info.turn` | int | turno actual (1–1500) |
| `map_info.azn_bank` | int | **tu** presupuesto de construcción (el AZN disponible para `build`) |
| `map_info.bonus_hold_all` | int | puntos extra por turno mientras tengas todos los Habitas Points (0 = ninguno) |
| `map_info.dose_every` | int | una aguja alimentada gasta 1 de AZN cada esta cantidad de turnos (0 = nunca) |
| `map_info.regrow_every` | int | cada nodo de AZN recupera 1 cada esta cantidad de turnos, hasta lo que tenía al empezar (0 = nunca) |
| `map_info.habitas_points` | list[`HabitasPointInfo`] | los puntos que **conoces**: todos, salvo los escondidos que nadie de tu equipo ha encontrado todavía |
| `map_info.azn_nodes` | list[`AZNNodeInfo`] | los nodos de AZN que **conoces** (la misma regla) |
| `map_info.visible_enemies` | list[dict] | bots enemigos dentro del radio de visión de tus bots: cada uno `{"id", "type", "position", "hp"}` (niebla de guerra: solo lo que puedes ver) |
| `map_info.hazards` | list[dict] | células blancas a la vista: cada una `{"id", "position", "hp"}` |
| `map_info.get_cell(x, y)` | `CellInfo` o `None` | el terreno de una casilla (`None` si está fuera del mapa) |

`HabitasPointInfo`: `.position (x,y)`, `.owner_id` (int, `-1` = libre),
`.azn_stored` (int).
`AZNNodeInfo`: `.position (x,y)`, `.quantity` (int), `.max_quantity` (int,
hasta donde se recupera).
`CellInfo`: `.position (x,y)`, `.is_bone` (bool: no se puede pasar),
`.density`, `.stream_direction`.

Ojo: los elementos de `visible_enemies` / `hazards` son **diccionarios**
(usa `enemy["position"]`), mientras que los de `habitas_points` /
`azn_nodes` son **objetos** (usa `hp.position`).

**Puntos y nodos escondidos.** Un mapa puede marcar algunos puntos y nodos
como escondidos. Uno escondido no aparece en tus `habitas_points` /
`azn_nodes` hasta que uno de **tus** bots llega a **5 casillas** o menos de
él (en línea recta); desde ese turno está en tus listas por el resto de la
partida. El otro equipo tiene que encontrarlo por su cuenta. Como las
listas pueden crecer durante una partida, busca las cosas por su posición
(`p.position == (x, y)`), no por su índice en la lista.

## Los 8 tipos de bot (datos de data/bot_types.json)

| Tipo | Costo | Vida | Datos clave | Rol |
|---|---|---|---|---|
| NanoAI | — (aparece gratis) | 20 | visión 5 | El único bot que puede usar `build()`. Si muere nunca más puedes construir. Protégelo. |
| NanoExplorer | 15 | 20 | visión 30, ignora la densidad del tejido | Explorador rápido / ojos en la niebla. No puede recolectar, atacar ni construir. |
| NanoCollector | 20 | 50 | capacidad 20, entrega 5 por turno, **ataque: 1–5 de daño, alcance 12** | Recolecta AZN, lo entrega, y es el único bot que puede disparar. |
| NanoContainer | 25 | 60 | capacidad 60, entrega 5 por turno | Almacén móvil para cadenas de suministro largas. No ataca. |
| NanoNeedle | 40 | 150 | capacidad 100, **inmóvil** | Se planta SOBRE un Habitas Point para ganar puntos. No se puede mover. |
| NanoIPCreator | 30 | 20 | visión 30, se acaba después de 500 turnos | `open_ip()` crea un nuevo punto de inyección permanente. |
| NanoBlocker | 20 | 90 | +6 turnos de castigo al cruzarlo | Barricada en un paso estrecho. |
| NanoWall | 25 | 100 | se acaba después de 50 turnos | Bloquea el movimiento enemigo **y todos los disparos** que pasan por su casilla. |

Cada jugador empieza con un NanoAI y un presupuesto inicial de AZN (150 si
el mapa no dice otra cosa). Todo lo demás se construye con
`NanoAI.build(...)`.

## Puntaje

En cada turno cada lado gana puntos con sus agujas vivas, y esos puntos
**se suman durante toda la partida**. Gana el total más alto en el turno
1500. Si un lado pierde todos sus bots, la partida termina ahí y gana el
lado que sigue en pie, tenga los puntos que tenga.

- Una NanoNeedle sobre un Habitas Point con 0 de AZN: **5 puntos por
  turno**.
- Una NanoNeedle con AZN: **20 + 2 × (AZN guardado) puntos por turno**,
  con un tope de 100 de AZN (220 puntos por turno).
- Así que alimentar una aguja es todo el juego: 40 de AZN adentro = 100
  puntos por turno.
- Algunos mapas suman `map_info.bonus_hold_all` mientras tengas todos los
  puntos.

### El cuerpo está vivo

- **Las agujas gastan su AZN.** Una aguja con AZN suelta 1 cada
  `map_info.dose_every` turnos (10 si el mapa no dice otra cosa). Si dejas
  de alimentarla, de a poco vuelve a 5 puntos por turno, así que conviene
  entregar cargas chicas seguido en vez de llenarla una vez.
- **El AZN vuelve a crecer.** Cada nodo de AZN recupera 1 cada
  `map_info.regrow_every` turnos (10 si el mapa no dice otra cosa) hasta su
  cantidad inicial, `AZNNodeInfo.max_quantity`. Vale la pena volver a un
  nodo vaciado.
- Cualquiera de los dos valores es `0` en un mapa que apaga la regla.
  Starved Marrow se recupera despacio (cada 25 turnos).
- Quién actúa primero en un turno (cuando dos bots quieren la misma
  casilla, o se disparan entre ellos) se sortea en cada turno con la
  semilla de la partida, así que ningún lado tiene ventaja.

## Depurar tu estrategia

Puedes dejar notas que se dibujan sobre la arena cuando se reproduce la
repetición. Se guardan en la repetición y nunca cambian la partida.

```python
nano_ai.say("voy hacia el punto")              # burbuja de texto, 32 caracteres
self.mark(target, "próxima aguja", "yellow")   # anillo en una casilla, etiqueta opcional (24 caracteres)
self.line(collector.position, node, "green")   # línea entre dos casillas
```

- Colores (en inglés): `team` (el de tu equipo, por defecto), `red`,
  `green`, `blue`, `yellow`, `white`, `pink`, `cyan`, `amber`. Hasta 64
  marcas y 64 líneas por turno.
- En la pantalla de la partida aprieta **D** para cambiar entre las notas
  de Cyan, las de Amber y ninguna.
- Si tu código lanza una excepción, la partida sigue (pierdes ese turno) y
  una tarjeta de error muestra el error, el turno, la línea de tu archivo y
  una pista en palabras simples para los errores comunes (en inglés).
  **Details** muestra el traceback.
- Aprieta **L** (Live) y cada vez que guardes tu archivo la partida se
  vuelve a jugar con la misma semilla y vuelve al turno en que estabas.
- Aprieta **B** (Test bench, el banco de pruebas) para jugar tu estrategia
  contra todas las demás en todos los mapas desde los dos lados, o ejecuta
  `python run_bench.py strategies/mi_estrategia.py`.
- En VS Code, todo lo de esta página está en el autocompletado y al pasar
  el mouse, y F5 juega tu archivo con puntos de interrupción: mira
  [VSCODE.md](VSCODE.md). Los nombres con tipo para tus propias funciones
  están en `nanobot.api.types`: `Position`, `BotType`, `BuildableType`,
  `EnemyInfo`, `HazardInfo`, `NoteColor` y `BUILD_COST` (por ejemplo,
  `BUILD_COST["NanoNeedle"] == 40`).

## Errores comunes (todos estos están mal)

- ❌ `from api import NanoBotAPI` / un ciclo de conectar, sensores y
  acción. ✅ Hereda de `NanoStrategy`; implementa los dos métodos de
  arriba.
- ❌ `api.move(x, y)`, `api.shoot(id)`, `api.harvest(id)`,
  `api.deposit()`. ✅ `bot.move_to((x, y))`, `bot.defend((x, y))`,
  `bot.collect_from((x, y))`, `bot.transfer_to((x, y))`.
- ❌ `pos['x']`, `bot['health']`. ✅ tuplas `pos[0]`/`pos[1]`,
  `bot.hp`/`bot.azn`.
- ❌ disparar por id de enemigo o con alcance 250. ✅ `defend((x, y))` a
  una casilla, alcance 12, solo recolectores, necesita línea de visión.
- ❌ recolectar/entregar a distancia. ✅ primero párate en la casilla.
- ❌ coordenadas hasta 1000. ✅ `0 .. map_info.size[0]-1`.

Esa es toda la API. Estudia `strategies/example_strategy_v2.py` para ver un
ejemplo completo y competitivo.
