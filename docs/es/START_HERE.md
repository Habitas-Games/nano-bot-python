<!-- translated-from: docs/START_HERE.md sha256:037c1304d34c -->
# Empieza aquí

¿Eres nuevo en nano-bot? Esta página te explica todo el juego en unos diez
minutos: qué tienes que lograr, con qué empiezas, para qué sirve cada bot,
qué hace distinto a cada mapa y por dónde empezar a escribir código.

> Los nombres del juego (*Habitas Points*, *AZN*, *NanoAI*, los nombres de
> los mapas) se quedan en inglés, igual que en la pantalla. Los comandos
> que escribes en Python, como `move_to`, también.

## El problema en un minuto

Dos enjambres de nanobots entran al mismo cuerpo. Cada enjambre lo dirige
un programa en Python, y tú escribes uno de ellos. Cuando empieza la
partida ya no puedes tocarlo: el código es lo único que tiene.

En algún lugar del tejido están los **Habitas Points**, los lugares donde
la medicina hace su trabajo. Un equipo suma puntos cuando planta una
**NanoNeedle** (una aguja) en un punto y la mantiene llena de **AZN**, la
medicina:

| Una aguja en un punto… | suma, cada turno |
|---|---|
| sin AZN adentro | 5 puntos |
| con AZN adentro | 20 puntos, **más 2 por cada AZN guardado** (hasta 100 AZN) |

O sea, una aguja bien alimentada puede dar 220 puntos por turno. Una aguja
gasta 1 AZN cada 10 turnos, así que hay que seguir alimentándola.

El AZN está en los **nodos de AZN** (las manchas verdes) repartidos por el
mapa. Los recolectores lo buscan y lo llevan a tus agujas. Los nodos
vuelven a crecer poco a poco.

Una partida dura **1500 turnos**. Los puntos se suman durante toda la
partida y gana el equipo con el total más alto. Si un equipo destruye
todos los bots del otro, gana en ese mismo momento.

## Con qué empiezas

- **Un NanoAI**, tu comandante, parado en tu punto de inyección. Es el
  único bot que puede construir otros. Si lo destruyen, ya no puedes
  construir nunca más.
- **150 AZN en el banco** (solo 80 en Starved Marrow). Construir un bot
  cuesta AZN del banco. Para volver a llenarlo, un bot que lleva AZN lo
  entrega parado sobre uno de tus **puntos de inyección**: donde empezaste,
  o uno que abre después un IP Creator.
- **Un mapa que ves casi entero.** Todo el tejido y la mayoría de los
  puntos y nodos están en el mapa desde el turno 1. Algunos mapas
  **esconden** unos cuantos puntos y nodos: solo sabes que existen cuando
  uno de tus bots se acerca a 5 casillas o menos.
- **Ni idea de dónde está el enemigo.** Los bots enemigos y los glóbulos
  blancos solo aparecen mientras uno de tus bots puede verlos.

## Cómo funciona un turno

Cada turno, el juego llama una vez a tu `what_to_do_next(map_info, my_bots)`.

- `map_info` es lo que sabes: el número de turno, tu banco, los puntos y
  nodos que conoces, los enemigos y glóbulos blancos que puedes ver.
- `my_bots` es una lista de tus bots vivos: su tipo, posición, salud y el
  AZN que llevan.

A cada bot le das **una orden**: `move_to` (moverse), `collect_from`
(recolectar), `transfer_to` (entregar), `defend` (disparar), `build`
(construir), `open_ip` (abrir un punto de inyección), `stop` (detenerse)…
Después el juego mueve todo, resuelve las peleas, cuenta los puntos de las
agujas y empieza el turno siguiente. El tejido grueso tarda varios turnos
por paso; el hueso no se puede cruzar. La lista completa de órdenes está
en la [Strategy API](../STRATEGY_API.md) (en inglés).

## Los bots: para qué sirve cada uno

Cada bot cuesta AZN y cualquier bot puede ser destruido. La pregunta nunca
es «¿cuál es el mejor bot?», sino **«¿vale lo que cuesta en este mapa,
ahora mismo?»**

La **vista** es qué tan lejos ve un bot, en casillas. Lo que ve cualquiera
de tus bots lo sabe todo tu equipo.

### NanoAI: el comandante (gratis, empiezas con él)

*20 de salud · vista 5 · no puede cargar ni disparar*

El corazón de tu equipo. Construye todos los demás bots, pero solo en una
casilla justo al lado de él, así que tiene que caminar hasta donde quieras
una aguja. Esa caminata es lo más peligroso que hace.

**Úsalo bien:** mantenlo cerca de casa y de tus agujas. Mándalo a plantar
una aguja y luego tráelo de vuelta. Si se acerca un atacante, huye, o
levanta un muro.

### NanoCollector: el trabajador y el soldado (20 AZN)

*50 de salud · carga 20 AZN · toma o entrega 5 AZN por turno · vista 2 · dispara hasta 12 casillas, 1–5 de daño*

Tus ingresos. Un recolector camina hasta un nodo, recolecta hasta llenarse,
camina hasta una aguja y le entrega el AZN. Cuando tus agujas están bien
alimentadas, lleva el AZN a casa, al banco, para que tu NanoAI construya
más. Más recolectores significa más AZN, y más AZN significa más puntos.

Además, es **el único bot que puede disparar**. Dispara lejos (12
casillas) pero casi no ve (2 casillas): a un recolector le puede disparar
un atacante que él no ve. Los recolectores pelean mejor en pareja, con un
Explorer vigilando por ellos.

**Vale la pena:** siempre. Toda estrategia se construye sobre recolectores.

### NanoNeedle: los puntos (40 AZN)

*150 de salud · guarda 100 AZN · nunca se mueve*

Plantada en un Habitas Point, suma puntos cada turno. Una aguja vacía da
5; una alimentada da 20 + 2 por cada AZN que tiene adentro. Por eso **un
AZN más en una aguja que ya tienes vale más de lo que parece**: 50 AZN de
más en una aguja son 100 puntos más cada turno.

**Vale la pena:** en cada punto que puedas mantener alimentado y defender.
Una aguja alimentada le gana a dos vacías.

### NanoExplorer: los ojos (15 AZN)

*20 de salud · vista 30 · el tejido grueso no lo frena · no puede cargar ni disparar*

El bot más barato y muchas veces el más importante. Hace dos trabajos
distintos:

- **Vigía.** Estacionado cerca de tus agujas, deja que todo tu equipo vea
  30 casillas a su alrededor, así tus recolectores pueden ver (y dispararle
  a) un atacante que les dispara desde 12 casillas. Un equipo sin vigía
  pelea a ciegas.
- **Explorador.** Recorriendo el mapa, encuentra puntos escondidos y nodos
  ricos escondidos. Lo escondido solo aparece cuando un bot llega a 5
  casillas o menos, así que alguien tiene que ir a mirar. Es rápido y ve
  mucho más lejos de lo que nadie puede disparar, así que puede mantenerse
  fuera de alcance.

**Vale la pena:** en casi todos los mapas como vigía, y en los mapas que
esconden cosas (Bone Maze, Circulation, Lymph Node) como explorador.

### NanoContainer: el tanque de carga (25 AZN)

*60 de salud · carga 60 AZN · toma o entrega 5 AZN por turno · no puede disparar*

Un recolector con el triple de carga y sin arma. En un viaje corto casi no
hace diferencia; en uno largo lo es todo, porque un solo viaje lleva lo que
a un recolector le tomaría tres.

**Vale la pena:** cuando tus agujas están lejos del AZN, en una ruta de
abastecimiento larga. Spinal Canal está pensado para esto.

### NanoIPCreator: el puesto avanzado (30 AZN)

*20 de salud · vista 30 · se agota después de 500 turnos*

Camina a algún lugar y **abre un nuevo punto de inyección** donde está
parado. Es un banco nuevo: los que cargan AZN pueden entregarlo ahí en vez
de caminar hasta casa. El bot se agota a los 500 turnos, pero el banco se
queda por el resto de la partida.

**Vale la pena:** cuando el AZN está lejos de casa y lo necesitas en el
banco para construir. No le sirve a un equipo que alimenta sus agujas
directamente.

### NanoBlocker: el bloqueo (20 AZN)

*90 de salud · no puede disparar*

Los enemigos que pasan por su casilla pierden 6 turnos extra, y los
glóbulos blancos también se frenan. En terreno abierto, los atacantes
simplemente le dan la vuelta. En un pasillo angosto, nadie puede.

**Vale la pena:** en un pasillo angosto en el camino del enemigo hacia tus
agujas, como las válvulas de Heart Chambers.

### NanoWall: el escudo (25 AZN)

*100 de salud · se desmorona a los 50 turnos*

Un muro impide que los enemigos pasen por su casilla y **bloquea todos los
disparos que pasarían a través de él**. Construido entre un atacante y lo
que está atacando, te da el tiempo que tus recolectores necesitan para
responder el fuego.

**Vale la pena:** durante un ataque, justo cuando pasa. Un muro construido
en tiempos de paz se desmorona antes de que algo lo golpee.

## Los mapas: ocho cuerpos, ocho acertijos

Cada mapa es un espejo: los dos equipos reciben el mismo mapa, volteado.
Cada uno tiene un **guion**, el desafío para el que fue diseñado, y el
proyecto comprueba que los mapas de verdad se juegan así (mira
[Map design](../MAP_DESIGN.md), en inglés). Puedes leer la historia de
cada mapa en la pantalla New match.

| Mapa | El desafío | Lo que suele ganar |
|---|---|---|
| **Bone Maze** | *El laberinto esconde sus riquezas.* Cada lado tiene un punto escondido y un nodo rico escondido en los pasillos de afuera. | Explorar. Las paredes de hueso bloquean los disparos, así que a los atacantes les cuesta. |
| **Circulation** | *El corazón escondido.* El punto del medio y cuatro nodos ricos están escondidos. | Piedra, papel o tijera: los exploradores les ganan a los constructores, un atacante les gana a los exploradores y una defensa atrincherada le gana al atacante. |
| **Heart Chambers** | *Las cámaras laterales.* Cuatro cámaras unidas por válvulas angostas; dos no son de nadie. | Salir y tomar una cámara lateral. Esconderse en tu propia cámara pierde. |
| **Immune Storm** | *La tormenta.* Los glóbulos blancos patrullan el centro, alrededor de los nodos más ricos. | Mantenerte firme cerca de casa con un vigía y muros. |
| **Lymph Node** | *La carrera por expandirse.* Siete puntos, poco AZN en cada nodo, un bono por tenerlos todos y nodos ricos escondidos en los lóbulos. | Crecer rápido. Pelear es perder el tiempo. |
| **Marrow Junction** | *Terreno abierto.* Nada escondido, mucho espacio abierto. | Aquí pelear paga. ¿Puedes defenderte? |
| **Spinal Canal** | *El camino largo.* El AZN rico está en el medio; las bases y la mayoría de los puntos, en los extremos. | Paciencia y un vigía: los atacantes llegan demasiado tarde y cada carga es una caminata larga. |
| **Starved Marrow** | *Hambre.* Poco AZN, crece despacio, empiezas con 80. | Encontrar hasta la última migaja. No sobra AZN para la guerra. |

## Por dónde empezar a escribir código

1. **Lee [`strategies/starter.py`](https://github.com/Habitas-Games/nano-bot-python/blob/master/strategies/starter.py).**
   Juega una partida completa con todos los tipos de bot, y cada bot tiene
   su propia sección que explica lo que hace (los comentarios están en
   inglés). Le gana a todas las estrategias de ejemplo que vienen con el
   juego en la mayoría de las partidas.
2. **Cópialo**, por ejemplo `cp strategies/starter.py strategies/mine.py`
   (Windows: `copy strategies\starter.py strategies\mine.py`), y cámbiale
   el nombre a la clase de adentro.
3. **Cambia una sola cosa.** La *lista de compras* (*shopping list*) cerca
   del principio dice qué construye tu NanoAI y en qué orden. Las
   *perillas* (*knobs*) de abajo cambian cómo juega el equipo (qué tan
   atrevido es, si explora, cuándo dispara).
4. **Juégalo** (`./run.sh`, en Windows `run`, y luego New match) y mira lo
   que pasa. Después **pruébalo** contra todos en todos los mapas:
   `python run_bench.py strategies/mine.py`.

¿Nunca has programado? El
[libro](https://github.com/Habitas-Games/nano-bot-python/blob/master/nano-bot-book/es/README.md)
(los capítulos 0 a 13 ya están en español) y la **Academy** dentro del juego
(en inglés) empiezan desde cero. ¿Ya programas? El [tutorial](../TUTORIAL.md) construye una
estrategia competitiva paso a paso, y la [Strategy API](../STRATEGY_API.md)
tiene todo en una sola página (los dos en inglés).
