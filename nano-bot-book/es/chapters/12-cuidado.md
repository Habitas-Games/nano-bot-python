# Capítulo 12 · ¡Cuidado!
<!-- nav -->
[← 11 · Elegir entre lo que queda](11-elegir-entre-lo-que-queda.md) · [Índice](../README.md) · [13 · En la niebla →](13-en-la-niebla.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/12-watch-out.md sha256:013fcbf34915 -->

*En este capítulo algo del mapa se defiende. Vas a leer lo que pueden ver
tus bots, medir qué tan cerca está el peligro y decidir qué hacer: seguir
caminando, o disparar primero.*

**Mapa de práctica:** el mapa 8 de la Academy, *Immune patrol*.

---

## Algo en el pasillo

El cuerpo se defiende. Una **célula inmunitaria** (el juego las llama
*hazards*, peligros) patrulla de arriba abajo por el pasillo que hay entre
tu aguja y el AZN. Todo lo que se le acerca recibe un golpe.

El trabajo es otra vez el del capítulo 9: una aguja, un recolector, llevar
AZN. La misión pide entregar 40 de AZN. Las estrellas extra piden 100, y
**no perder ningún bot**.

![El vigía y la célula inmunitaria](../../images/es/ch12-lookout.png)

---

## Caminar a ciegas

Primero, el recolector del capítulo 9, mandado sin mirar:

```bash
./run.sh --book nano-bot-book/es/code/ch12/temerario.py   # Linux, macOS
run --book nano-bot-book/es/code/ch12/temerario.py        # Windows
```

Mira la barra de vida del recolector cada vez que cruza el pasillo. Recibe
golpes, unos cuantos puntos de vida a la vez. Entrega 40 de AZN para el
turno 197 (⭐), pero en el turno 305 desaparece, y nunca más se entrega
nada.

---

## Leer el mundo

`map_info.hazards` es una lista de las células inmunitarias que tus bots
pueden ver en este momento. Cada una es un **diccionario**, como en el
capítulo 10, pero esta vez lo hizo el juego por ti:

```python
{"position": (11, 5), "hp": 60}
```

(`hp` son sus puntos de vida.) Se lee con corchetes y la clave, entre
comillas:

```python
        for peligro in map_info.hazards:
            self.mark(peligro["position"], "peligro", "red")
```

> **Ojo.** Es `peligro["position"]`, no `peligro.position`. Los bots y los
> puntos usan un punto; los diccionarios usan `["clave"]`. (La caza de
> errores es justo esto.)

Ahora, ¿cuál está más cerca? Ya escribiste este tipo de función antes (es
`mas_cercano` del capítulo 8, para diccionarios):

```python
def peligro_mas_cercano(aqui, peligros):
    """La célula inmunitaria más cercana que ves, o None si no ves ninguna."""
    mejor = None
    for peligro in peligros:
        if mejor is None or distancia(aqui, peligro["position"]) < distancia(aqui, mejor["position"]):
            mejor = peligro
    return mejor
```

---

## ¿Quién puede ver qué?

Aquí viene la sorpresa. Un recolector solo puede ver **2 casillas** a su
alrededor. La célula inmunitaria golpea a todo lo que esté a más o menos
1½ casillas. Así que cuando el recolector ve la célula, ya la está
recibiendo.

El NanoAI ve mucho más lejos: **5 casillas**. Y hay una regla que lo cambia
todo: **lo que ve uno de tus bots, lo saben todos tus bots.**
`map_info.hazards` tiene todas las células inmunitarias que **cualquiera**
de tus bots puede ver.

Entonces el NanoAI se convierte en *vigía*. Ya terminó de construir, así
que se para cerca del cruce, lo bastante cerca para ver venir a la célula
pero demasiado lejos para que lo golpee.

---

## Dispara primero

Un recolector no solo lleva cosas. También puede disparar:
`recolector.defend(posicion)` le pega a lo que haya en esa posición, hasta
a **12 pasos**, con 1 a 5 de daño. El disparo necesita el camino libre: si
hay hueso en medio, se detiene. La célula inmunitaria tiene 60 de vida.

```bash
./run.sh --book nano-bot-book/es/code/ch12/defenderse.py   # Linux, macOS
run --book nano-bot-book/es/code/ch12/defenderse.py        # Windows
```

```python
        nano_ai.move_to(VIGIA)           # ya terminó su trabajo: que vigile

        # Paso 3: primero el peligro. Dispárale a cualquier célula que esté cerca.
        for peligro in map_info.hazards:
            self.mark(peligro["position"], "peligro", "red")
        mas_cerca = peligro_mas_cercano(recolector.position, map_info.hazards)
        if mas_cerca is not None and distancia(recolector.position, mas_cerca["position"]) <= ALCANCE:
            recolector.defend(mas_cerca["position"])
            recolector.say(f"vida de la célula {mas_cerca['hp']}")
            return
```

Lee el `if` en dos mitades. `mas_cerca is not None`: ¿alguien puede ver una
célula inmunitaria? Y después: ¿está a 12 pasos o menos? Solo si las dos
son verdad el recolector dispara, y `return` se salta su trabajo en este
turno. Si no, sigue como en el capítulo 9.

Una sorpresa cuando lo mires: el recolector no se queda quieto para
disparar. Un movimiento que ya empezó sigue adelante, así que camina **y**
dispara al mismo tiempo. Lo que lo mantiene a salvo es el vigía: el
recolector empieza a disparar en cuanto el NanoAI ve la célula, antes de
que esté lo bastante cerca para devolver el golpe.

Mira cómo la burbuja cuenta hacia atrás la vida de la célula. La célula
desaparece en el turno 77, y al recolector todavía le quedan 45 de sus 50
de vida. Después entrega en paz: 100 de AZN, ningún bot perdido. ⭐⭐⭐

> **Idea clave.** Revisa el peligro **primero**, antes del trabajo normal.
> Si hay peligro, encárgate de él y haz `return`. El código de abajo solo
> se ejecuta en un turno tranquilo.

> **Pruébalo.** Cambia `nano_ai.move_to(VIGIA)` por `nano_ai.stop()`, para
> que el NanoAI se quede donde construyó el recolector y no haya vigía.
> Adivina: ¿tres estrellas? ¿Cuánta vida le queda al recolector al final?

> **Pruébalo.** En vez de disparar, espera: cambia
> `recolector.defend(mas_cerca["position"])` por `recolector.stop()`. Suena
> seguro. ¿Lo es? ¿Y el recolector logra hacer algo?

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch12/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch12/caza_de_errores.py        # Windows
```

Todo va bien hasta que la célula inmunitaria aparece a la vista por
primera vez. Entonces: error. La pista del reporte te dice qué tipo de cosa
es `peligro`.

---

## Reto ⭐

Cuenta la pelea. Guarda `self.disparos` (empiézalo en 0 en `__init__`),
súmale 1 en cada turno que el recolector dispare, y cuando no haya ninguna
célula inmunitaria a su alcance, haz que el NanoAI diga *«todo despejado
después de 49 disparos»* (o los que hayan hecho falta). Conserva las tres
estrellas.

(Respuesta: `code/answers/ch12_reto.py`.)

---

## Lo que aprendiste

- `map_info.hazards` es la lista de células inmunitarias que ven tus bots;
  cada una es un diccionario: `peligro["position"]`, `peligro["hp"]`.
- Los diccionarios usan `["clave"]`; los bots y los puntos usan un punto.
- Lo que ve cualquiera de tus bots lo saben todos. Un bot que ve lejos es
  un buen vigía.
- Un recolector puede disparar con `defend(posicion)`, hasta a 12 pasos.
- Revisa el peligro primero; encárgate de él y haz `return`.
- Esperar puede ser seguro e inútil: si el peligro nunca se va, un bot que
  lo espera nunca trabaja.

## Palabras nuevas

- **hazard** (peligro): una célula inmunitaria: se mueve sola y golpea a los bots cercanos.
- **vigía**: un bot cuyo trabajo es ver, para que los demás sepan.
- **alcance**: hasta dónde llega algo: la vista, un ataque.

---

**Respuesta de la caza de errores:** `peligro.position` debería ser
`peligro["position"]`. Un peligro es un diccionario, y los diccionarios no
usan punto. El error espera hasta que se ve la célula porque, antes de eso,
`map_info.hazards` está vacía y el ciclo nunca se ejecuta.

**Siguiente:** [en la niebla. →](13-en-la-niebla.md)

---

<!-- nav -->
[← 11 · Elegir entre lo que queda](11-elegir-entre-lo-que-queda.md) · [Índice](../README.md) · [13 · En la niebla →](13-en-la-niebla.md)
<!-- /nav -->
