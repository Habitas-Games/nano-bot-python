# Apéndice H · La estrategia inicial
<!-- nav -->
[← G · El juego completo](g-el-juego-completo.md) · [Índice](../README.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/h-the-starter-strategy.md sha256:435ce9a5fb9e -->

En los capítulos armaste estrategias de a una idea. En un mapa de tamaño
completo necesitas todas esas ideas a la vez: una economía, agujas,
exploradores, defensa. Escribir todo eso desde un archivo vacío es pedir
mucho.

Por eso nano-bot trae una ya hecha: `strategies/starter.py`. Usa los ocho
tipos de bot, explica cada dato que lee, y le gana a todas las estrategias
de ejemplo que vienen con el juego en la mayoría de las partidas. Está
hecha para **copiarla y cambiarla**, no para admirarla.

El archivo está en inglés, igual que el resto del juego: sus nombres
(`SHOPPING_LIST`, `run_collector`…) aparecen aquí tal como los vas a ver.

```bash
cp strategies/starter.py strategies/mi_estrategia.py
./run.sh --play strategies/mi_estrategia.py --vs strategies/example_combat.py
```

En Windows:

```bat
copy strategies\starter.py strategies\mi_estrategia.py
run --play strategies/mi_estrategia.py --vs strategies/example_combat.py
```

(O copia el archivo en VS Code o en tu explorador de archivos: clic derecho
en `starter.py` → *Copiar*, *Pegar*, y cámbiale el nombre a la copia por
`mi_estrategia.py`.)

---

## El problema que resuelve

Dos enjambres se inyectan en el mismo cuerpo. Cada equipo empieza con un
**NanoAI** (gratis, el único bot que puede construir) y algo de AZN en el
banco (150 en la mayoría de los mapas, 80 en Starved Marrow). Los puntos
vienen de las **NanoNeedles** plantadas sobre **Habitas Points**: una aguja
vacía hace 5 puntos por turno, una alimentada 20 + 2 por cada AZN que
tenga adentro. Después de 1500 turnos, gana el puntaje más alto. Si
eliminas todos los bots enemigos, ganas de inmediato.

Así que todo el juego es un ciclo:

1. Construir trabajadores (recolectores).
2. Los trabajadores traen AZN de los nodos.
3. El AZN va al banco, para construir más, o a las agujas, para ganar más
   puntos.
4. No perderlo todo en un ataque.

La estrategia inicial hace las cuatro cosas, en cada turno.

---

## Cómo está organizada

Abre el archivo. De arriba abajo:

| Parte | Qué es |
|---|---|
| El comentario grande de arriba | El juego en unos pocos párrafos: el problema, con qué empiezas, cómo funciona un turno |
| `SHOPPING_LIST` | La lista de compras: lo que construye el NanoAI, en orden |
| Las perillas | Números e interruptores que cambian cómo juega |
| `what_to_do_next` | Un turno: mirar, y después darle una orden a cada bot |
| `run_nano_ai`, `run_collector`, `run_explorer`… | Un método por cada tipo de bot |
| Las ayudas de abajo | `distance`, `closest`, `free_points`, `rich_nodes`… |

> **Idea clave.** Cada tipo de bot tiene **su propio método**. Si quieres
> que tus exploradores se comporten distinto, solo necesitas leer
> `run_explorer`. No tienes que entender todo el archivo para cambiar una
> parte.

---

## Lo que ve: los datos de entrada

En el turno 1, la estrategia inicial imprime lo que hay en `map_info` y en
`my_bots` (eso es `SHOW_INPUTS = True`). Lee ese listado una vez. Es la
forma más clara de aprender qué recibe tu código. Pausa la partida en el
turno 1 y mira el panel **What your code did**: el listado está debajo de
`print()`.

| Dato | Qué es | Cómo lo usa la estrategia inicial |
|---|---|---|
| `map_info.turn` | en qué turno vamos | Espera antes del primer viaje de exploración; se da cuenta de los bots atascados |
| `map_info.azn_bank` | el AZN que puedes gastar | Construye lo siguiente de la lista de compras cuando le alcanza, y guarda `RESERVE` de reserva |
| `map_info.habitas_points` | los puntos que conoces | Elige puntos libres y seguros para las agujas nuevas |
| `map_info.azn_nodes` | los nodos de AZN que conoces | Manda a los recolectores al más cercano que tenga al menos `NODE_MINIMUM` |
| `map_info.visible_enemies` | los bots enemigos que tu enjambre ve ahora | Responde el fuego, huye, reúne a los recolectores |
| `map_info.hazards` | las células inmunitarias que ves | Les dispara si se acercan demasiado |
| `map_info.get_cell(x, y)` | una casilla del mapa | Busca una casilla libre donde construir |
| `my_bots` | todos tus bots | Separados por tipo: un método para cada uno |

> **Ojo.** Algunos mapas **esconden** puntos y nodos. Uno escondido no está
> en `habitas_points` ni en `azn_nodes` hasta que uno de tus bots estuvo a
> 5 casillas o menos de él. Por eso la estrategia inicial manda a un
> explorador a mirar. En un mapa con cosas escondidas, las listas pueden
> crecer durante la partida.

---

## Lo que hace cada bot

**NanoAI** (tu comandante, gratis). Construye lo siguiente de la lista de
compras. Para plantar una aguja camina hasta el lado de un punto libre; si
todavía no le alcanza, espera en un lugar seguro. Si un tirador se acerca a
`DANGER` casillas o menos, construye un muro entre él y el tirador
(`USE_WALLS`) y se aleja. Si pierdes el NanoAI nunca más puedes construir,
así que juega a lo seguro.

**NanoCollector** (20 de AZN, tus trabajadores). Cada uno tiene un trabajo:
*recolectar* o *entregar*. Sigue con su trabajo hasta terminarlo, así no
cambia de idea en cada turno. Recolectar significa caminar al nodo más
cercano que valga el viaje. Entregar significa alimentar a la aguja con más
hambre hasta `NEEDLE_TARGET`, o guardar el AZN en el banco si todas las
agujas están llenas. Los recolectores también son tus únicos soldados: con
`SHOOT_BACK`, le disparan a cualquier enemigo armado a 12 casillas o menos,
y si un atacante llega a `RALLY` casillas de la casa, van todos a pelear
contra él.

**NanoNeedle** (40 de AZN). Nunca se mueve. Gana puntos. Lo único que hace
la estrategia inicial con ella es mantenerla alimentada.

**NanoExplorer** (15 de AZN, ve 30 casillas). El primero es un
**explorador**: recorre el mapa en una cuadrícula de paradas separadas por
10 casillas, y así encuentra los puntos y nodos escondidos. El segundo es
un **vigía**: se para cerca de tus agujas para que tus recolectores vean
venir a un atacante desde lejos. Si un enemigo armado se acerca, el
explorador se repliega a casa.

**NanoContainer** (25 de AZN, lleva 60). Un cargador grande para las agujas
que están lejos de cualquier nodo (a más de `LONG_HAUL` pasos). Un viaje
hace el trabajo de tres viajes de recolector.

**NanoBlocker** (20 de AZN). Se para a 4 casillas de tu primera aguja, del
lado por donde va a venir el enemigo. Los enemigos que pasan por ahí
pierden tiempo.

**NanoIPCreator** (30 de AZN). Camina hasta el nodo más rico de tu lado y
abre ahí un nuevo punto de inyección. El AZN que se entrega ahí va al banco
sin la larga caminata a casa.

**NanoWall** (25 de AZN). Nunca está en la lista de compras: el NanoAI
construye uno solo cuando aparece un tirador, para cubrirse.

---

## Hazla tuya: las perillas

Cambia una perilla, juega unas cuantas partidas, y mira. Estos son buenos
primeros experimentos. Antes de cada uno, **adivina** qué va a pasar.

> **Pruébalo.** Pon `SCOUTING = False`. Ahora nadie explora. Juégala en
> **Bone Maze** y en **Marrow Junction**. ¿En qué mapa le hace daño? (Mira
> la tarjeta del mapa en la pantalla *New match*: uno de los dos esconde
> cosas.)

> **Pruébalo.** Pon `BRAVERY = 0` (la valentía). Ahora el NanoAI solo
> planta en puntos que estén más cerca de tu lado que del lado enemigo.
> Juégala contra `example_combat.py`. ¿Pierdes menos agujas? ¿Ganas más
> puntos o menos?

> **Pruébalo.** Mueve `"NanoContainer"` al principio de `SHOPPING_LIST`, y
> juega en **Spinal Canal**, donde el AZN rico está lejos de casa.

> **Pruébalo.** Pon `SHOOT_BACK = False`. Mira una partida contra
> `example_combat.py` en el Lab. ¿Cuánto duran tus recolectores?

> **Pruébalo.** Baja `NEEDLE_TARGET` a 20. Va más AZN al banco en vez de a
> las agujas. ¿Construir más rápido le gana a alimentar más?

Cuando una perilla no alcanza, cambia un método. Uno bueno para empezar es
`run_blocker`: ¿dónde pondrías *tú* una barricada?

> **Reto.** Cada mapa tiene un desafío, escrito en su tarjeta en la pantalla
> *New match* («The maze hides its riches», el laberinto esconde sus
> riquezas; «The long haul», el largo acarreo…). Elige un mapa y cambia la
> estrategia inicial hasta que gane ahí más seguido que antes. Usa el banco
> de pruebas para medirlo
> (`.venv/bin/python run_bench.py strategies/mi_estrategia.py --maps "maps/bone*.json"`;
> en Windows, `.venv\Scripts\python` en vez de `.venv/bin/python`; ver el
> apéndice G).

---

## Cómo se prueban los mapas con ella

El revisor de mapas del propio juego también usa la estrategia inicial.
Hace cuatro copias con perillas distintas: una **economía** (sin explorar,
sin muros), un **explorador** (explora temprano, planta en cualquier
parte), un **cargador** (contenedores y puntos de inyección) y una
**tortuga** (barricadas, muros, solo planta en casa). Las hace jugar entre
ellas y contra un atacante en cada mapa, cientos de veces, para revisar que
cada mapa de verdad se juegue como dice su tarjeta: por ejemplo, que el
explorador gane en Bone Maze y que la tortuga sobreviva a la tormenta. Así
que las perillas no son solo para divertirse: cada una cambia de verdad en
qué mapas ganas.

---

## Palabras nuevas

- *perilla* (*knob*): un ajuste arriba de un archivo, un nombre con un
  valor, que cambia cómo se comporta el código sin cambiar el código mismo.
- *lista de compras* (*shopping list*): el orden en que el NanoAI construye
  los bots.
- *punto escondido / nodo escondido*: uno que solo aparece en tu
  `map_info` cuando uno de tus bots estuvo a 5 casillas o menos de él.
- *vigía* (*lookout*): un explorador que se queda cerca de casa para ver
  venir a los atacantes.

---

<!-- nav -->
[← G · El juego completo](g-el-juego-completo.md) · [Índice](../README.md)
<!-- /nav -->
