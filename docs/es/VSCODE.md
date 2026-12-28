<!-- translated-from: docs/VSCODE.md sha256:3f5b1bcb9483 -->
# nano-bot en VS Code

Escribe tu estrategia en VS Code sin memorizar la biblioteca. Escribe `bot.`
y aparece la lista de lo que tiene un bot, con una línea sobre cada cosa.
Pasa el mouse sobre un nombre para leer su documentación. Un error de
escritura como `"NanoNedle"` queda subrayado antes de que ejecutes nada.
Aprieta **F5** para ver jugar tu estrategia.

No hay que instalar nada aparte de VS Code y el proyecto. El kit es la
carpeta `.vscode/` del repositorio.

Los menús de VS Code aparecen aquí en inglés, que es como vienen si no
cambias el idioma (**Ctrl+Shift+P** → **Configure Display Language** →
`es`). La documentación que aparece al escribir y al pasar el mouse está
en inglés, igual que los nombres de la API.

## Prepararlo (una vez)

1. Abre el juego una vez con `./run.sh` (en Windows: `run`), para que
   exista la carpeta `.venv`. Se prepara sola la primera vez.
2. En VS Code: **File → Open Folder…** (Archivo → Abrir carpeta…) y elige
   la carpeta `nano-bot-python` (la carpeta completa, no un archivo).
3. VS Code te ofrece las extensiones recomendadas (Python, Pylance, Python
   Debugger). Acepta. Si no pregunta: panel de extensiones, escribe
   `@recommended`.
4. Abre cualquier archivo de `strategies/`. Abajo a la derecha debería
   aparecer el Python de `.venv`. Si no, aprieta Ctrl+Shift+P → **Python:
   Select Interpreter** → elige el que está en `.venv`
   (`.venv/bin/python` en Linux y macOS, `.venv\Scripts\python.exe` en
   Windows).

Para revisar que funcione, pasa el mouse sobre `NanoStrategy` en un archivo
de ejemplo. Deberías ver qué es y cómo usarlo.

## Lo que obtienes mientras escribes

| Escribes | Ves |
|---|---|
| `bot.` | Todo lo que tiene un bot: `position`, `azn`, `hp`, `move_to`, `build`… cada uno con una descripción de una línea |
| `map_info.` | `azn_nodes`, `habitas_points`, `visible_enemies`, `azn_bank`, `turn`… |
| `bot.type == "` | Los ocho nombres de bot para elegir |
| `bot.build("` | Los siete bots que puedes construir |
| `enemy["` | Las claves que tiene un enemigo: `id`, `type`, `position`, `hp` |
| `self.mark(cell, "x", "` | Los colores de las notas |
| el mouse sobre cualquier nombre | Su documentación, con un ejemplo |
| Ctrl+clic en un nombre | Salta a donde está definido en la biblioteca |

Los nombres equivocados quedan subrayados en rojo antes de ejecutar:
`bot.positon`, `"NanoNedle"`, `enemy["pos"]`, un color que no existe.

**La única regla:** deja `what_to_do_next(self, map_info, my_bots)` escrito
exactamente así. VS Code lee los tipos del método que estás reemplazando,
así que sabe que `my_bots` es una lista de bots y `bot.` se completa. Las
estrategias nuevas que crea el juego (y el snippet `nbstrategy`) ya traen
los tipos escritos:

```python
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BUILD_COST, Position

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        ...
```

`nanobot.api.types` también tiene los nombres que puedes querer en tus
propias funciones: `Position`, `BotType`, `BuildableType`, `EnemyInfo`,
`HazardInfo`, `NoteColor` y `BUILD_COST` (lo que cuesta cada bot, por
ejemplo `BUILD_COST["NanoNeedle"]` es 40).

## Snippets

Escribe el prefijo en un archivo `.py` y aprieta **Tab**. Tab otra vez
pasa al siguiente espacio por llenar. Donde un espacio tiene una lista,
elige de ella.

| Prefijo | Escribe |
|---|---|
| `nbstrategy` | Un archivo de estrategia completo: los imports, una función `distance`, la clase |
| `nbai` | `nano_ai = …` tu NanoAI, y se detiene si ya no está |
| `nbeach` | Un ciclo sobre tus bots de un tipo |
| `nbnearest` | El nodo de AZN o el Habitas Point más cercano a un bot |
| `nbenemy` | El enemigo visible más cercano |
| `nbfree` | Los Habitas Points que todavía no son de nadie |
| `nbcollector` | Un recolector que junta AZN y lo entrega a tu aguja más cercana |
| `nbbuild` | Construir un bot si el banco alcanza |
| `nbmemo` | Recordar algo entre turnos en `self` |
| `nbmark` | Una nota en la arena (un anillo en una casilla, con etiqueta y color) |

## Ejecutar y depurar

Con tu archivo de estrategia abierto:

- **F5** → **Watch my strategy in the game** (mira tu estrategia en el
  juego). Elige un mapa y un rival, y el juego se abre en esa partida con
  Live activado. Guarda en VS Code y la partida se vuelve a jugar con la
  misma semilla. Los puntos de interrupción funcionan: pon uno en una línea
  (clic a la izquierda del número de línea) y el juego se detiene ahí, con
  cada variable a la vista en el panel Run. El límite de 50 ms por turno se
  apaga mientras depuras, así que detenerte no te hace perder el turno.
- **Debug my strategy (no window, fast)** (depura sin ventana, rápido), en
  la misma lista de F5, juega una partida completa en la terminal. Úsalo
  para detenerte en el turno 900 sin mirar 900 turnos. Ayuda un punto de
  interrupción con condición: clic derecho en el punto rojo → **Edit
  Breakpoint** → `map_info.turn == 900`.
- **Terminal → Run Task…** tiene tres tareas:
  - *play my strategy in the game*: como F5, sin el depurador.
  - *quick match (text only)*: una partida contra la estrategia de ejemplo;
    imprime el puntaje.
  - *bench against every example*: todos los rivales, todos los mapas, los
    dos lados.

Lo mismo funciona desde cualquier terminal:

```bash
.venv/bin/python main.py --play strategies/mi_estrategia.py \
    --vs strategies/example_combat.py --map maps/bone_maze.json --seed 7
```

En Windows, empieza con `run` en vez de `.venv/bin/python main.py`
(`run --play strategies/mi_estrategia.py …`).

`--vs`, `--map` y `--seed` son opcionales. Sin `--seed`, cada vez que lo
vuelves a ejecutar usa una semilla nueva.

## ¿No usas VS Code?

Otros editores que usan Pyright o Pylance (Cursor, Zed, Neovim con
pyright) obtienen los mismos autocompletados y la misma documentación a
partir de la misma información de tipos. Apúntalos al intérprete de
`.venv`. La referencia completa es [STRATEGY_API.md](STRATEGY_API.md). El
editor de la Academy dentro del juego tiene una Toolbox con la misma lista.
