# Apéndice G · El juego completo
<!-- nav -->
[← F · Programar en VS Code](f-vs-code.md) · [Índice](../README.md) · [H · La estrategia inicial →](h-la-estrategia-inicial.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/g-the-whole-game.md sha256:8acc046fa693 -->

El libro trabaja en mapas pequeños de la Academy, una misión a la vez. El
juego de verdad es más grande: dos enjambres, un cuerpo de tamaño
completo, 1500 turnos. Este apéndice es un recorrido por el resto de
nano-bot, y termina con cómo organizar tu propio torneo.

El juego está en inglés; aquí cada botón aparece con su nombre en inglés y
lo que significa.

---

## El menú principal

Abre el juego con `./run.sh` (en Windows: `run`), sin `--book`. El menú
tiene:

| Botón | Lo que hace |
|---|---|
| **Play** (jugar) | Una partida: eliges un mapa y dos estrategias, y miras |
| **Academy · learn to code** (aprende a programar) | Once misiones dentro del juego, los mismos mapas de práctica de este libro |
| **Watch last** (ver la última) | Vuelve a mostrar la última partida que jugaste |
| **Tournament** (torneo) | Cada estrategia contra todas las demás, con una tabla de posiciones |
| **Map editor** (editor de mapas) | Dibuja tus propios mapas del cuerpo |
| **Guide** (guía) | Las reglas y los bots, dentro del juego |

---

## Una partida de verdad

![Una partida en curso](../../images/app-match.jpg)

- **Arriba:** las dos estrategias, Cyan a la izquierda y Amber a la
  derecha, sus puntos totales, cuántos puntos hace cada una por turno, y el
  número de turno.
- **Al medio:** el cuerpo. Hueso (pálido), tejido (rojo oscuro; las manchas
  moradas son tejido denso, que hace más lentos a los bots), Habitas
  Points, nodos de AZN (verdes), y los dos enjambres. Las manchas blancas
  son **células inmunitarias**: el cuerpo defendiéndose. Atacan a cualquier
  bot que se acerque.
- **A la derecha:** los bots de cada enjambre, un gráfico de los puntos en
  el tiempo, y el **play-by-play** (el relato jugada a jugada), con cada
  evento importante. Haz clic en uno para saltar a ese turno. Haz clic en
  cualquier bot de la arena para ver sus datos.
- **Abajo:** reproducir, pausar, avanzar de a un paso, la velocidad y la
  línea de tiempo.

Teclas que vale la pena saber:

| Tecla | Hace |
|---|---|
| Espacio | reproducir / pausar |
| ← → | un turno atrás / adelante |
| D | muestra las notas de Cyan, las de Amber, o ninguna (tus `mark` y `line`) |
| L | **Live** (en vivo): cada vez que guardas tu archivo, la partida se vuelve a jugar con la misma semilla |
| B | el banco de pruebas (más abajo) |

Para empezar una partida con tu propio archivo desde la terminal:

```bash
# Linux, macOS
./run.sh --play strategies/mi_estrategia.py
./run.sh --play strategies/mi_estrategia.py --vs strategies/example_combat.py --map maps/bone_maze.json

# Windows
run --play strategies/mi_estrategia.py
run --play strategies/mi_estrategia.py --vs strategies/example_combat.py --map maps/bone_maze.json
```

Tus archivos de estrategia van en la carpeta `strategies/`. El juego trae
ocho estrategias de ejemplo. ¡Léelas! Están comentadas para quienes
aprenden (en inglés), y numeradas en orden de lectura.

### Semillas: la misma partida, otra vez

Algunas cosas de una partida se deciden por azar, como quién se mueve
primero cuando dos bots quieren la misma casilla. Una *semilla* (*seed*) es
un número que fija todos esos azares. **La misma semilla, las mismas
estrategias y el mismo mapa siempre dan exactamente la misma partida.** Eso
es lo que hace justas las pruebas: si tu puntaje cambia, es porque cambió
**tu código**, no la suerte.

---

## El banco de pruebas: ¿mi estrategia es buena?

Una partida demuestra muy poco. A lo mejor tuviste suerte con el mapa. El
**banco** (*bench*) hace jugar a tu estrategia contra **todas** las demás
estrategias, en **todos** los mapas, desde **los dos** lados, y te muestra
qué tan seguido ganas:

```bash
.venv/bin/python run_bench.py strategies/mi_estrategia.py
```

(En Windows: `.venv\Scripts\python run_bench.py strategies/mi_estrategia.py`.)
O aprieta **B** en una partida.

Cambia una cosa en tu código, ejecuta el banco otra vez y compara. Si el
porcentaje de victorias sube, quédate con el cambio. Si baja, deshazlo. Así
se hacen fuertes las estrategias: no adivinando, sino midiendo.

---

## Organizar un torneo

Un torneo es el gran evento: **cada** estrategia juega contra **todas**
las demás, y una tabla de posiciones decide quién es campeón.

![Un torneo terminado](../../images/app-tournament.jpg)

### En el juego

1. Menú principal → **Tournament**.
2. **Agrega competidores:** elige archivos de estrategia, o aprieta
   **Add all examples** (agregar todos los ejemplos) para un torneo rápido.
   Necesitas al menos dos.
3. **Elige los mapas** (las arenas) donde se juega. Más mapas significa un
   resultado más justo.
4. Marca **Play both sides** (jugar los dos lados) para jugar cada cruce
   dos veces, una como Cyan y otra como Amber, en el mismo mapa y con la
   misma semilla. Eso quita cualquier ventaja de un lado del mapa.
5. Empiézalo. Las partidas se juegan rápido, sin dibujarse, y los
   resultados aparecen a medida que terminan.

Cuando termina obtienes:

- **Standings** (posiciones): jugadas, ganadas, empatadas, perdidas, puntos
  totales y la racha reciente.
- **Head-to-head** (cara a cara): una cuadrícula de quién le ganó a quién.
- **Matches** (partidas): todas las partidas. Haz clic en una para ver su
  repetición.

Los resultados se guardan en `replays/tournament_results.json`.

### Desde la terminal

```bash
.venv/bin/python run_tournament.py
.venv/bin/python run_tournament.py --strategies "strategies/*.py" --maps "maps/*.json" --both-sides
```

(En Windows, `.venv\Scripts\python` en vez de `.venv/bin/python`.)

- `--strategies` elige qué archivos compiten (si no lo pones: todo lo que
  hay en `strategies/`).
- `--maps` elige los mapas (si no lo pones: todos).
- `--both-sides` juega cada cruce desde los dos lados.

### Un torneo para una clase o un club

Nano-bot se hizo para competencias. Para organizar una:

1. Cada participante escribe una estrategia en **un** archivo, con su
   nombre (`strategies/ana.py`, `strategies/leo.py`…), con exactamente una
   clase `NanoStrategy` adentro.
2. Junta los archivos en una sola copia de la carpeta `strategies/` del
   juego.
3. Juega un torneo con **Play both sides** activado y varios mapas.
4. Vean la final juntos. Las repeticiones de las partidas más reñidas son
   lo mejor: todos pueden ver exactamente qué estaba pensando cada
   enjambre, sobre todo si usaron `say`, `mark` y `line`.

Reglas de juego limpio que conviene acordar antes: tu código tiene 50
milisegundos por turno (el código más lento pierde su turno), y solo una
estrategia por persona.

---

## Hacer tus propios mapas

Menú principal → **Map editor**. Pinta hueso, tejido de distintas
densidades y torrentes sanguíneos (corrientes rápidas de un solo sentido),
y pon Habitas Points, nodos de AZN y la zona de inicio de cada equipo.
Guárdalo en `maps/` y aparece en todas partes donde se listan mapas: en las
partidas, en el banco de pruebas y en los torneos.

---

<!-- nav -->
[← F · Programar en VS Code](f-vs-code.md) · [Índice](../README.md) · [H · La estrategia inicial →](h-la-estrategia-inicial.md)
<!-- /nav -->
