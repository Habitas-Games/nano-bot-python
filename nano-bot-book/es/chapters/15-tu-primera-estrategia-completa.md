# Capítulo 15 · Tu primera estrategia completa
<!-- nav -->
[← 14 · El otro equipo](14-el-otro-equipo.md) · [Índice](../README.md) · [16 · Los errores son pistas →](16-los-errores-son-pistas.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/15-your-first-full-strategy.md sha256:dc42cfff87a0 -->

*En este capítulo juegas una partida entera: 1500 turnos, un mapa de verdad,
un rival de verdad. Vas a planear un programa grande, dividirlo en piezas y
construirlo de a una pieza. Y vas a ganar.*

**Mapa de práctica:** el mapa 11 de la Academy, *Final exam*: el mapa de
verdad **Marrow Junction**, contra la estrategia de ejemplo del juego.

---

## El examen final

Todo lo de los últimos catorce capítulos, a la vez. El mapa es grande (50
por 50). Hay cinco Habitas Points: uno cerca de tu esquina, uno cerca de la
del rival, dos en las otras esquinas y uno en el medio, donde patrullan dos
células inmunitarias. Hay nodos de AZN cerca de cada esquina. Empiezas con
150 de AZN.

El rival es `example_strategy.py`, la estrategia inicial que viene con el
juego. Planta una aguja, la alimenta con un recolector y gasta lo que queda
en más agujas. No es astuta, pero es constante: en este mapa hace unos
230.000 puntos.

La misión: ganar. Las estrellas extra: ganar por 25 % o más, y sin errores.

---

## Primero el plan, después el código

Un programa así de grande no empieza con código. Empieza con un plan, en
palabras simples. Este es el nuestro:

1. **El NanoAI** planta una aguja en el punto libre más cercano.
2. Después construye **dos recolectores** para esa aguja.
3. Después planta una **segunda** aguja, y construye recolectores para
   esa, mientras alcance el AZN.
4. **Cada recolector** alimenta una de las agujas, desde el nodo de AZN más
   cercano a esa aguja, con los dos trabajos del capítulo 9.

Fíjate que el plan tiene dos tipos de bot haciendo dos cosas distintas: un
constructor, y los recolectores. Ahí es donde se divide el programa.

> **Idea clave.** Antes de escribir un programa grande, escribe el plan en
> palabras simples. Cada parte del plan se convierte en una pieza de
> código.

---

## Piezas: tus propios métodos

Ya escribiste funciones (capítulo 8), y en todo este tiempo has estado
escribiendo **métodos**: `what_to_do_next` es una función que vive dentro
de tu clase. Puedes agregar los tuyos:

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        agujas = [bot.position for bot in my_bots if bot.type == "NanoNeedle"]
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if nano_ai is not None:
            self.mover_constructor(nano_ai, agujas, recolectores, map_info)
        self.mover_recolectores(recolectores, agujas, map_info)

    def mover_constructor(self, nano_ai, agujas, recolectores, map_info):
        ...pieza 1...

    def mover_recolectores(self, recolectores, agujas, map_info):
        ...pieza 2...
```

Un método se escribe como una función, pero **dentro** de la clase, y su
primer parámetro siempre es `self`. Se llama con `self.` adelante:
`self.mover_constructor(...)`. ¿Por qué un método y no una función común?
Porque puede usar `self`: el constructor recuerda `self.destino`, los
recolectores recuerdan `self.trabajos`.

Ahora `what_to_do_next` es lo bastante corto para leerlo de un tirón:
*busca mis bots, mueve al constructor, mueve a los recolectores.* Cada
pieza se puede leer, y arreglar, por separado.

---

## De a una pieza

No escribas todo junto y presiones Run. Construye la pieza 1, revísala, y
después agrega la pieza 2.

```bash
./run.sh --book nano-bot-book/es/code/ch15/solo_el_constructor.py   # Linux, macOS
run --book nano-bot-book/es/code/ch15/solo_el_constructor.py        # Windows
```

Aquí la pieza 2 está apagada con un `#`:

```python
        # self.mover_recolectores(recolectores, agujas, map_info)  # pieza 2: apagada por ahora
```

Mira al constructor solo. ¿Planta la primera aguja? ¿Construye dos
recolectores al lado? ¿Camina al segundo punto? ¿Lo planta? ¿Construye uno
más? (Ahí el banco queda vacío: 150 de AZN son dos agujas y tres
recolectores.) Si algo de eso sale mal, sabes exactamente en qué pieza
buscar.

Los recolectores se quedan ahí parados, así que el puntaje es chiquito:
14.480 contra 230.533. No hay estrellas, pero el constructor está revisado.

Esta es la pieza 1. Es el «decídete» del capítulo 11, con la cuenta del
capítulo 10:

```python
    def mover_constructor(self, nano_ai, agujas, recolectores, map_info):
        libres = [sitio.position for sitio in map_info.habitas_points if sitio.owner_id == -1]
        if self.destino not in libres:                   # ¿ya no está libre el punto elegido? elige otra vez
            self.destino = mas_cercano(nano_ai.position, libres)

        quiere_aguja = len(agujas) == 0 or (
            len(recolectores) >= RECOLECTORES_POR_AGUJA * len(agujas) and len(agujas) < MAX_AGUJAS)

        if quiere_aguja:
            ...planta una aguja en self.destino, si alcanza...
            return

        ...si no, construye un recolector...
```

`quiere_aguja` es una respuesta `True`/`False` guardada en un nombre, así
que el `if` de abajo se lee casi como una frase. Es `True` cuando todavía
no hay ninguna aguja, o cuando cada aguja ya tiene sus recolectores y
todavía podemos plantar otra.

---

## Todo junto

```bash
./run.sh --book nano-bot-book/es/code/ch15/estrategia_completa.py   # Linux, macOS
run --book nano-bot-book/es/code/ch15/estrategia_completa.py        # Windows
```

La pieza 2 está encendida. Reparte las agujas entre los recolectores igual
que el capítulo 10 repartía los nodos:

```python
    def mover_recolectores(self, recolectores, agujas, map_info):
        if len(agujas) == 0:
            return
        # Solo los nodos que valen el viaje. (El capítulo 16 cuenta la historia de esta línea.)
        nodos = [nodo.position for nodo in map_info.azn_nodes if nodo.quantity >= MINIMO_DEL_NODO]
        numero = 0
        for recolector in recolectores:
            aguja = agujas[numero % len(agujas)]           # repártelas
            nodo = mas_cercano(aguja, nodos)
            numero = numero + 1
            if nodo is None:
                recolector.stop()
                continue
            trabajo = self.trabajos.get(recolector.id, "recolectando")
            trabajo = hacer_trabajo(recolector, trabajo, nodo, aguja)
            self.trabajos[recolector.id] = trabajo
            recolector.say(trabajo)
```

Una palabra nueva: `continue` (continuar) significa *«sáltate el resto del
ciclo para este, y sigue con el siguiente»*. Si no hay ningún nodo que
valga la pena, este recolector se queda quieto, y el ciclo pasa al
siguiente recolector.

Deja que se juegue la partida entera (tarda un poquito), y mira el puntaje
arriba. Tu enjambre: **381.795**. La estrategia de ejemplo: 230.533. Ganaste
por 66 %. ⭐⭐⭐

Arriba del archivo hay algunos números en mayúsculas:

```python
RECOLECTORES_POR_AGUJA = 2
MAX_AGUJAS = 2
LLENO = 20                               # entrega cuando lleva esto
MINIMO_DEL_NODO = 5                      # sáltate los nodos que tengan menos que esto
```

Estas son las **perillas** de la estrategia. ¿Quieres probar con tres
recolectores por aguja? Cambia un número. El capítulo 17 muestra cómo
averiguar si un cambio de verdad es mejor.

> **Pruébalo.** Baja la perilla `LLENO` a 5, para que los recolectores
> entreguen cada 5 de AZN. Primero adivina: más viajes, AZN más fresco…
> ¿mejor o peor?

> **Pruébalo.** Pon `MAX_AGUJAS = 3`. ¿Cambia algo? (Cuenta el AZN: ¿qué
> queda después de dos agujas y tres recolectores?)

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch15/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch15/caza_de_errores.py        # Windows
```

El NanoAI no se mueve, y el reporte del error aparece en el turno 1. La
pista dice que se llamó a una función con muy pocos valores. Pon la llamada
y la línea del `def` una al lado de la otra, y cuenta.

---

## Reto ⭐

Haz visible el plan. En `mover_recolectores`, dibuja una línea desde cada
recolector hasta la aguja que alimenta, con
`self.line(recolector.position, aguja, "cyan")`, y marca el nodo que usa
con `self.mark`. Después mira la partida con las notas encendidas: vas a
ver los dos equipos de recolectores. Conserva las tres estrellas.

(Respuesta: `code/answers/ch15_reto.py`.)

---

## Lo que aprendiste

- Un programa grande empieza con un **plan en palabras simples**.
- Divídelo en **métodos**: funciones dentro de tu clase, con `self`
  primero, que se llaman como `self.mover_constructor(...)`.
- Construye y revisa **de a una pieza**; apaga una pieza con `#`.
- Un `True`/`False` guardado en un nombre hace que un `if` sea fácil de leer.
- `continue` salta al siguiente elemento de un ciclo.
- Pon arriba los números que podrías cambiar, como **perillas** con nombre.

## Palabras nuevas

- **método**: una función que pertenece a una clase, como `what_to_do_next`.
- **`continue`**: sáltate el resto del ciclo para este elemento.
- **perilla** (o *parámetro*): un número arriba de un programa que puedes
  girar para cambiar cómo se comporta.

---

**Respuesta de la caza de errores:** `what_to_do_next` llama a
`self.mover_constructor(nano_ai, agujas, map_info)`, pero `mover_constructor`
se escribió como
`def mover_constructor(self, nano_ai, agujas, recolectores, map_info)`. Le
falta `recolectores`, así que Python no sabe qué poner en `map_info`.
Agrega `recolectores` en la llamada, en el mismo lugar que en el `def`.

**Siguiente:** [los errores son pistas. →](16-los-errores-son-pistas.md)

---

<!-- nav -->
[← 14 · El otro equipo](14-el-otro-equipo.md) · [Índice](../README.md) · [16 · Los errores son pistas →](16-los-errores-son-pistas.md)
<!-- /nav -->
