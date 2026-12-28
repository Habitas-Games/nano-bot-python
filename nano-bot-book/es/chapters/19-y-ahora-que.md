# Capítulo 19 · ¿Y ahora qué?
<!-- nav -->
[← 18 · El cuerpo vivo](18-el-cuerpo-vivo.md) · [Índice](../README.md) · [A · Python cheat sheet (en inglés) →](../../appendices/a-python-cheat-sheet.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/19-where-next.md sha256:941f4d0cc01d -->

*En este último capítulo vas a escribir una clase propia, aprender a leer
el código de otras personas sin miedo y ver hasta dónde te puede llevar todo
lo que aprendiste, en el juego y mucho más allá.*

**Mapa de práctica:** el mapa 6 de la Academy, *Production line*, una vez
más.

---

## Mira lo lejos que llegaste

En el capítulo 1 le diste una orden a un bot. Desde entonces usaste
variables, `if`, listas, ciclos, funciones, estado, diccionarios, `range`,
métodos, prioridades; buscaste errores como un detective y mediste como un
científico; y escribiste una estrategia que le gana por 66 % al propio
ejemplo del juego.

Eso no es «un poquito de código». Eso es programar. Queda una gran idea en
este libro. La has estado usando en cada página.

---

## Clases: crear tu propio tipo de cosa

Todos los programas que escribiste empiezan con
`class MyStrategy(NanoStrategy):`. Una *clase* es un plano: la descripción
de un tipo de cosa, lo que recuerda y lo que puede hacer. Un *objeto* es
una cosa real construida a partir de ese plano. El juego construye un
objeto `MyStrategy` a partir de tu clase y le pregunta `what_to_do_next` en
cada turno.

Los bots también son objetos. Cada recolector es un objeto `BotProxy`: el
mismo plano, así que todos tienen `.position` y `.move_to()`, pero cada uno
recuerda **su propia** posición.

Puedes escribir tus propias clases. ¿Te acuerdas del capítulo 10, donde el
trabajo de cada recolector vivía en un diccionario,
`self.trabajos[recolector.id]`? ¿Y si en vez de eso cada recolector tuviera
un pequeño **cerebro** propio, que recuerde su trabajo, su nodo y cuántos
viajes hizo?

```bash
./run.sh --book nano-bot-book/es/code/ch19/mi_propia_clase.py   # Linux, macOS
run --book nano-bot-book/es/code/ch19/mi_propia_clase.py        # Windows
```

```python
class Cargador:
    """El cerebro de un recolector: qué está haciendo y dónde trabaja."""

    def __init__(self, nodo):
        self.trabajo = "recolectando"
        self.nodo = nodo
        self.viajes = 0

    def actuar(self, recolector, punto):
        """Dale a este recolector su orden para este turno."""
        ...los dos trabajos del capítulo 9, con self.trabajo y self.nodo...
```

Ya conoces cada parte de esto:

- `__init__` se ejecuta **una vez**, cuando se crea un objeto. Aquí prepara
  lo que recuerda un Cargador. Recibe un `nodo`: cada Cargador tiene el
  suyo.
- `self` significa *«este Cargador en particular»*. `self.trabajo` es el
  trabajo de **este**; otro Cargador tiene el suyo.
- `actuar` es un método, como `mover_constructor` en el capítulo 15.

Y así lo usa la estrategia:

```python
        for recolector in recolectores:
            if recolector.id not in self.cargadores:           # un recolector nuevo:
                nodo = nodos[len(self.cargadores) % len(nodos)]  # dale el siguiente nodo
                self.cargadores[recolector.id] = Cargador(nodo)  # y un cerebro propio
            self.cargadores[recolector.id].actuar(recolector, punto)
```

`Cargador(nodo)` **crea** un objeto nuevo: Python ejecuta `__init__` con ese
nodo. El diccionario sigue relacionando ids con cosas, pero ahora las cosas
son cerebros enteros, no solo palabras. Mira las burbujas: cada una tiene su
propio trabajo y su propia cuenta de viajes. 100 de AZN para el turno 75,
como en el capítulo 10. ⭐⭐⭐

¿Para qué tomarse el trabajo, si la versión del capítulo 10 funcionaba?
Porque ahora todo lo de un recolector vive en **un solo lugar**. ¿Quieres
que cada recolector recuerde su aguja favorita, o cuánto tiempo lleva
esperando? Agrega una línea a `__init__`. La estrategia no cambia nada. Los
programas grandes, los juegos, las aplicaciones y los sitios web se
construyen con clases exactamente como esta.

> **Idea clave.** Una clase es un plano; los objetos son las cosas que
> construyes con él. Cada objeto recuerda sus propias cosas en `self`. Usa
> una clase cuando tienes muchos de algo, y cada uno necesita su propia
> memoria y su propio comportamiento.

---

## Leer el código de otras personas

Todo buen programador lee más código del que escribe. En la carpeta
`strategies/` hay ocho estrategias de ejemplo, escritas para leerse en
orden, desde arriba de cada archivo:

| Archivo | Lo que enseña |
|---|---|
| `example_strategy.py` | la inicial: aguja, recolector, más agujas |
| `example_strategy_v2.py` | la inicial, más defensa |
| `example_explorer.py` | el NanoExplorer, el bot más rápido |
| `example_container.py` | el NanoContainer, una posta para el AZN |
| `example_ip_creator.py` | el NanoIPCreator, una segunda base |
| `example_combat.py` | pelear, con un vigía |
| `example_defense.py` | defenderse, una fortaleza |
| `example_full_roster.py` | la economía ambiciosa, dos agujas |

Usan algunas cosas que este libro no vio: `@staticmethod` y anotaciones de
tipo como `-> BotProxy | None`. Que eso no te detenga. Así se lee código
que está un poco más allá de lo que sabes:

1. **Lee primero lo de arriba.** Los buenos archivos se explican en el
   primer comentario. Estos lo hacen (en inglés).
2. **Busca `what_to_do_next`.** Todo empieza ahí. Sigue las llamadas de a
   una.
3. **Sáltate lo que no conoces**, y sigue. Casi siempre puedes entender una
   línea por su nombre y su comentario.
4. **Ejecútalo y mira.** Después cambia una cosa y vuelve a mirar. Ya sabes
   hacerlo.
5. **Róbate las buenas ideas.** No el archivo entero: una idea a la vez, en
   tu propia estrategia, probada con el banco.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch19/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch19/caza_de_errores.py        # Windows
```

Aparece el primer recolector, y el código se rompe dentro de la clase
`Cargador`. Python no conoce `nodo`. Pero al Cargador se le dio un nodo en
`__init__`… entonces, ¿dónde lo guardó?

---

## Reto ⭐

Dale un recuerdo nuevo al Cargador. Agrega `self.esperas = 0` a `__init__`,
súmale 1 en cada turno que el recolector esté parado en su nodo
recolectando, y ponlo en la burbuja: `recolectando, 2 viajes, 12 esperas`.
Solo vas a cambiar la clase `Cargador`. La estrategia queda exactamente
como está. Conserva las tres estrellas.

(Respuesta: `code/answers/ch19_reto.py`.)

---

## ¿Y ahora qué?

**En el juego.**

- Toma tu estrategia del capítulo 15, 17 o 18 y hazla **tuya**. Corre el
  banco. Elige el rival contra el que más pierdes. Lee su archivo. Arregla
  una cosa a la vez.
- Haz un **mapa** con el editor de mapas (apéndice G, en inglés), y mira
  qué estrategia se las arregla mejor.
- Organiza un **torneo** con amigos, un club o una clase (apéndice G).
  Nada enseña tanto como perder contra la idea de otra persona, y después
  descubrir por qué.

**Más allá del juego.** Todo lo de este libro es Python de verdad, el mismo
lenguaje que usan todos los días científicos, creadores de videojuegos y
desarrolladores web. Cosas para probar después:

- **Programas pequeños tuyos:** un cuestionario, un juego de adivinar
  números, un examen de las tablas de multiplicar. Ya conoces `print()`;
  busca `input()`, que deja que un programa le haga una pregunta a la
  persona que está en el teclado.
- **Dibujos y juegos:** `pygame` (con él está hecho nano-bot) o el
  `turtle` que trae Python.
- **Más Python:** conjuntos, leer y escribir archivos, ciclos `while`,
  `try` y `except` (atrapar tus propios errores), y clases que se
  construyen sobre otras clases, como `MyStrategy(NanoStrategy)`.
- **El código de otros:** lee el propio nano-bot, en la carpeta `nanobot/`.
  Todo lo que hace el juego también está escrito en Python.

Lo más importante que aprendiste no es ninguna palabra de Python. Es esto:
**un programa es una lista de ideas, y siempre puedes averiguar por qué
hace lo que hace.** Ejecútalo, míralo, pregúntale, mídelo. Después cambia
una cosa.

Mucha suerte. El enjambre es tuyo.

---

## Lo que aprendiste

- Una **clase** es un plano; un **objeto** es una cosa construida con él.
- `__init__` prepara un objeto nuevo; `self` es «este».
- `Cargador(nodo)` crea un objeto nuevo; `cargador.actuar(...)` llama a su método.
- Usa una clase cuando muchas cosas necesitan cada una su propia memoria.
- Lee el código empezando por arriba, sigue `what_to_do_next`, sáltate lo
  que no conoces, ejecútalo, róbate una idea a la vez.

## Palabras nuevas

- **clase**: un plano para un tipo de cosa.
- **objeto**: una cosa construida a partir de una clase.
- **atributo**: algo que recuerda un objeto, como `self.trabajo`.

---

**Respuesta de la caza de errores:** `__init__` guarda el nodo en
`self.nodo`, pero `actuar` usa `nodo` a secas, que no existe dentro de
`actuar`. Debería ser `self.nodo` (tres veces). Dentro de una clase, los
recuerdos de un objeto siempre empiezan con `self.`.

**El fin.** (Y el comienzo.)

---

<!-- nav -->
[← 18 · El cuerpo vivo](18-el-cuerpo-vivo.md) · [Índice](../README.md) · [A · Python cheat sheet (en inglés) →](../../appendices/a-python-cheat-sheet.md)
<!-- /nav -->
