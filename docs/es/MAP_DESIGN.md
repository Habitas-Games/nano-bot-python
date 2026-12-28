<!-- translated-from: docs/MAP_DESIGN.md sha256:5021c781062a -->
# Diseño de mapas: los guiones y cómo se revisan

Cada mapa que viene con nano-bot tiene un **guion** (*script*): una
historia corta sobre para qué sirve el mapa, y una lista de **momentos**
(*beats*), afirmaciones sobre cómo se juega el mapa que una computadora
puede revisar. `tools/check_maps.py` juega el mapa muchas veces y califica
cada momento con PASS (pasa) o FAIL (falla). Un mapa solo está terminado
cuando pasan sus momentos.

Esta página es para cualquiera que haga o cambie mapas, incluidos los
tuyos. Los campos del archivo (`script`, `beats`, `check`…) y los textos
del juego están en inglés.

## Por qué

Un mapa es más que una distribución. Cada uno debería hacer que valga la
pena probar un plan distinto, para que el juego no lo decida una sola
estrategia en todas partes. Antes de que los mapas tuvieran guiones, un
atacante agresivo ganaba en casi todos los mapas, la mayor parte de cada
mapa nunca se pisaba, y varios bots nunca valía la pena construirlos. Los
guiones hacen explícito el propósito de cada mapa, y el revisor lo
demuestra.

## El guion en el archivo del mapa

```json
"script": {
  "title": "The long haul",
  "story": "A long, thin canal. The rich AZN is in the middle; ...",
  "beats": [
    {"text": "Raiders arrive too late: the turtle beats the raider.",
     "check": {"kind": "beats", "probe": "turtle", "over": "raider", "at_least": 0.75}}
  ]
}
```

El título y la historia se muestran en la pantalla *New match*.

## Sondas: jugadores de referencia

El revisor hace jugar **sondas** (*probes*) entre sí: estrategias simples,
cada una con un estilo. Cuatro de ellas son
[`strategies/starter.py`](https://github.com/Habitas-Games/nano-bot-python/blob/master/strategies/starter.py)
con su lista de compras y sus perillas cambiadas (mira
`tools/map_probes/`), así que todas comparten el mismo código bien
probado:

| Sonda | Estilo |
|---|---|
| `economy` | Recolectores y agujas, un Explorer que solo vigila. |
| `scout` | Lo mismo, más un Explorer que explora todo el mapa. Planta en cualquier punto. |
| `hauler` | La economía más dos Containers y un IP Creator, para líneas de suministro largas. |
| `turtle` | Un vigía, dos Blockers, Walls durante un ataque, y solo los puntos más cerca de casa. |
| `raider` | `strategies/example_combat.py`: se lanza al ataque, caza bots enemigos. |

Cada sonda juega contra todas las demás, desde los dos lados, con varias
semillas (6 si no dices otra cosa, así que 12 partidas por cruce).

## Tipos de revisión

| kind | pasa cuando | campos |
|---|---|---|
| `beats` | `probe` gana al menos `at_least` de sus partidas contra `over` | `probe`, `over`, `at_least` |
| `wins_some` | `probe` gana al menos `at_least` de todas sus partidas | `probe`, `at_least` |
| `wins_few` | `probe` gana como máximo `at_most` de todas sus partidas | `probe`, `at_most` |
| `not_only_combat` | alguna sonda que no sea el atacante le gana al menos `at_least` | `at_least` |
| `holds` | `probe` tiene `points` puntos a la vez para el turno `by_turn`, en al menos `share` de sus partidas | `probe`, `points`, `by_turn`, `share` |
| `finds` | `probe` encuentra `items` cosas escondidas para el turno `by_turn`, en al menos `share` de sus partidas | `probe`, `items`, `by_turn`, `share` |
| `misses` | `probe` encuentra `items` cosas escondidas para el turno `by_turn` en como máximo `share` de sus partidas | `probe`, `items`, `by_turn`, `share` |
| `coverage` | entre todas las sondas pisan al menos `at_least` de las casillas transitables | `at_least` |

Pon los umbrales un poco por debajo de lo que mides, para que un cambio
chico en otra parte no dé vuelta un momento. Escribe el texto de cada
momento como lo que notaría quien juega («raiders arrive too late», los
atacantes llegan tarde), no como el número.

## Puntos y nodos escondidos

Un punto o un nodo con `"hidden": true` no está en el `map_info` de un
equipo hasta que uno de los bots de ese equipo llega a **5 casillas** o
menos de él. Después de eso el equipo lo conoce para siempre; el otro
equipo igual tiene que encontrarlo por su cuenta. Verlo desde más lejos no
basta, así que un vigía estacionado en casa no encuentra nada lejano:
alguien tiene que ir a mirar. El editor de mapas conserva la marca al
guardar, pero todavía no la puede poner: agrégala a mano en el archivo del
mapa.

## Hacer un mapa

1. Escribe el título, la historia y los momentos **primero**: qué debería
   pasar, y por qué.
2. Arma el mapa en el editor, y después agrega las marcas `hidden` y el
   guion al archivo.
3. Mantenlo **justo**: pon todo en pares en espejo, (x, y) para un lado y
   (ancho−1−x, alto−1−y) para el otro. Una cosa sola en el medio tiene que
   estar exactamente a la misma distancia de las dos bases.
   `tests/test_map_scripts.py` lo revisa.
4. Ejecuta `python tools/check_maps.py maps/tu_mapa.json`, lee los números,
   y mira algunas partidas de las sondas. Si un momento falla, cambia el
   mapa, no el momento, salvo que el momento estuviera equivocado sobre qué
   es el mapa.
5. Ejecuta todas las pruebas.
