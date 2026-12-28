# Apéndice F · Programar en VS Code
<!-- nav -->
[← E · Para docentes y familias](e-para-docentes-y-familias.md) · [Índice](../README.md) · [G · El juego completo →](g-el-juego-completo.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/f-vs-code.md sha256:6e923f04c2be -->

El editor del propio juego es todo lo que necesitas para este libro. Pero
tarde o temprano vas a querer un **editor de código de verdad**: del tipo
que usan los programadores profesionales todos los días. El más popular es
**Visual Studio Code**, VS Code para abreviar. Es gratis, y nano-bot viene
listo para usarlo.

Lo que obtienes:

- **Autocompletado.** Escribe `nano_ai.` y aparece una lista con todo lo que
  un bot tiene y puede hacer, cada cosa con una explicación de una línea.
  No tienes que recordar nada.
- **Ayuda al pasar el mouse.** Deja el mouse sobre cualquier nombre para
  leer qué es, con un ejemplo.
- **Errores subrayados antes de ejecutar.** Escribe `"NanoNedle"` o
  `bot.positon` y aparece de inmediato una línea roja ondulada.
- **F5 para jugar.** Aprietas una tecla y el juego se abre con tu código.
- **Puntos de interrupción.** Detén tu programa en medio de un turno y mira
  cada variable. (Más abajo.)

VS Code se puede poner en español: **Ctrl+Shift+P**, escribe
**Configure Display Language** y elige `es`. Aquí los nombres de los menús
van en inglés, que es como aparecen si no lo cambias.

---

## Prepararlo (una vez)

1. **Instala VS Code** desde [code.visualstudio.com](https://code.visualstudio.com/).
2. **Instala nano-bot** como en el capítulo 0, y ábrelo una vez con
   `./run.sh` (en Windows: `run`) para que termine de prepararse.
3. En VS Code: **File → Open Folder…** (Archivo → Abrir carpeta…) y elige
   la carpeta `nano-bot-python` completa (la carpeta, no un solo archivo).
4. VS Code pregunta si quieres instalar las **extensiones recomendadas**
   (Python, Pylance, Python Debugger). Di que **sí**. Si no pregunta, abre
   el panel de extensiones (los cuatro cuadrados a la izquierda), escribe
   `@recommended` e instálalas.
5. Abre cualquier archivo de `nano-bot-book/es/code/`. Abajo a la derecha,
   VS Code muestra qué Python está usando. Debería mencionar `.venv`. Si
   no, aprieta **Ctrl+Shift+P**, escribe **Python: Select Interpreter**, y
   elige el que tiene `.venv`.

**Revisa que funcione:** en un ejemplo del libro, pon el mouse sobre
`NanoStrategy`. Debería aparecer un cuadro que explica qué es.

---

## Abrir un ejemplo del libro

Con un ejemplo del libro abierto en VS Code, aprieta **F5** y elige
**Open this book example on its playground** («abre este ejemplo del libro
en su mapa de práctica»). El juego se abre en el mapa del ejemplo,
exactamente como con `./run.sh --book …`.

Ahora puedes editar en **cualquiera** de los dos lugares:

- Cambia el código en VS Code y **guarda** (Ctrl+S). El juego se da cuenta
  y carga tu versión guardada. Aprieta **Run** en el juego para jugarla.
- O sigue editando en el juego, como antes.

> **Ojo.** No cambies el mismo archivo en los dos lugares a la vez. Si
> escribiste algo en el juego **y** guardaste otra versión en VS Code, el
> juego te avisa, y apretar Run en el juego guarda su versión encima de la
> otra.

---

## Autocompletado: nunca más memorizar

Escribe `nano_ai.` (con el punto) y espera un momento:

```
   nano_ai.▌
           ┌──────────────────────────────────────────────┐
           │ ⬡ azn          AZN it carries                │
           │ ⬡ build        NanoAI only: build a bot…     │
           │ ⬡ collect_from stand ON a node, take AZN     │
           │ ⬡ hp           health left                   │
           │ ⬡ move_to      walk towards a cell…          │
           │ ⬡ position     where it stands, (x, y)       │
           │ …                                            │
           └──────────────────────────────────────────────┘
```

Usa las flechas y Enter para elegir uno. Las explicaciones están en inglés,
igual que los nombres. También funciona con `map_info.`, e incluso dentro
de los textos: escribe `bot.build("` y VS Code te muestra los bots que
puedes construir.

**Una regla** mantiene funcionando el autocompletado: escribe la línea del
método exactamente así, con estos nombres:

```python
    def what_to_do_next(self, map_info, my_bots):
```

Así sabe VS Code que `my_bots` es una lista de bots, y por eso sabe lo que
puede hacer `my_bots[0].`.

---

## Snippets: pedazos enteros de código con unas pocas letras

Escribe uno de estos en un archivo `.py` y aprieta **Tab**:

| Escribes | Obtienes |
|---|---|
| `nbstrategy` | un archivo de estrategia nuevo y completo, listo para llenar |
| `nbai` | encontrar tu NanoAI |
| `nbeach` | un ciclo sobre tus bots de un tipo |
| `nbnearest` | el nodo de AZN o el Habitas Point más cercano |
| `nbbuild` | construir un bot si te alcanza |
| `nbmemo` | recordar algo entre turnos |
| `nbmark` | dibujar una nota en la arena |

Aprieta Tab otra vez para saltar al siguiente espacio por llenar.

---

## Puntos de interrupción: congelar el tiempo

Esto es un superpoder. Haz clic justo **a la izquierda de un número de
línea** y aparece un punto rojo: un *punto de interrupción* (*breakpoint*).
Ahora aprieta **F5**. Cuando tu programa llega a esa línea, todo se
**congela**, y VS Code te muestra el valor de cada variable en ese momento,
en el panel **Run and Debug** de la izquierda.

```
   22 │        nano_ai = my_bots[0]
 ● 23 │        destino = RUTA[self.parada]       ← detenido aquí
   24 │
          VARIABLES
            self.parada = 2
            RUTA = [(4, 2), (17, 2), (10, 8)]
            nano_ai = <NanoAI #0 at (17, 2)>
```

Aprieta **F10** para ejecutar una línea y volver a congelar, o **F5** para
seguir hasta la próxima vez que llegue al punto de interrupción (el turno
siguiente). Es como **What your code did**, pero puedes detenerte **en
cualquier parte**, incluso a mitad de un ciclo.

Pruébalo en la caza de errores del capítulo 5: pon un punto de
interrupción en `destino = RUTA[self.parada]` y mira cómo sube
`self.parada`… 0, 1, 2, 3.

> **Consejo.** Para detenerte solo en cierto turno, haz clic derecho en el
> punto rojo, elige **Edit Breakpoint** y escribe una condición, como
> `map_info.turn == 50`.

Normalmente el juego le da a tu código 50 milisegundos por turno. Mientras
depuras, ese límite se apaga, así que congelar nunca te cuesta un turno.

---

## Otras formas de ejecutar

**Terminal → Run Task…** tiene trabajos ya listos para tus propias
estrategias (en `strategies/`):

- *nano-bot: play my strategy in the game*: juega tu estrategia en el juego
- *nano-bot: quick match (text only)*: una partida, imprime el puntaje
- *nano-bot: bench against every example*: tu estrategia contra todas las
  demás, en cada mapa (ver el apéndice G)

La guía completa para programadores con experiencia es
[`docs/VSCODE.md`](../../../docs/VSCODE.md) (en inglés).

---

<!-- nav -->
[← E · Para docentes y familias](e-para-docentes-y-familias.md) · [Índice](../README.md) · [G · El juego completo →](g-el-juego-completo.md)
<!-- /nav -->
