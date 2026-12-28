# Capítulo 9 · ¿Qué estoy haciendo?
<!-- nav -->
[← 8 · Crea tus propios comandos](08-tus-propios-comandos.md) · [Índice](../README.md) · [10 · Many bots at once (en inglés) →](../../chapters/10-many-bots.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/09-what-am-i-doing.md sha256:f97d470efd68 -->

*En este capítulo tu enjambre crece a tres bots, y le vas a dar a un bot un
trabajo que recuerda: recolectar o entregar. Esa idea, llamada **estado**,
está detrás de casi todos los personajes de videojuego que se han
programado.*

**Mapa de práctica:** el mapa 5 de la Academy, *Carry the dose*.

---

## Alimenta la aguja

Una aguja sobre un Habitas Point gana puntos en cada turno. Pero una aguja
**vacía** casi no sirve: 5 puntos por turno. Llénala de AZN y entrega mucho
más: 20 puntos, más 2 por cada unidad de AZN que tenga adentro.

| AZN en la aguja | puntos por turno |
|---|---|
| 0 | 5 |
| 10 | 40 |
| 40 | 100 |
| 100 (llena) | 220 |

Así que necesitas **llevar** AZN hasta la aguja. Ese es el trabajo de un
**NanoCollector** (un recolector):

- camina hasta un **nodo de AZN** (una mancha verde de medicina) y hace
  `collect_from(nodo)` mientras está **parado encima**, 5 unidades por
  turno, hasta 20;
- después camina hasta la aguja y hace `transfer_to(punto)` mientras está
  **parado encima**, 5 unidades por turno, hasta quedar vacío;
- y otra vez, y otra vez.

> **Ojo.** Recolectar y entregar solo funcionan mientras el recolector está
> **parado sobre** la casilla. No se puede recolectar de lejos. Primero
> camina hasta ahí.

![Los dos trabajos del recolector](../../images/es/ch09-two-jobs.png)

---

## El problema: ¿qué debería hacer ahora mismo?

Imagina al recolector parado a mitad de camino entre el nodo y la aguja,
con 10 de AZN. ¿Debería ir a la aguja a descargar, o volver al nodo por
más?

**No se puede saber** solo mirándolo en este momento. Si va camino a
entregar, debería seguir. Si acaba de descargar la mitad y va de vuelta,
debería seguir hacia el otro lado. La respuesta depende de lo que **estaba
haciendo**.

Entonces el recolector necesita recordar su trabajo. Lo que un bot recuerda
sobre lo que está haciendo se llama su *estado*.

---

## Un trabajo que se recuerda

```bash
./run.sh --book nano-bot-book/es/code/ch09/llevar.py   # Linux, macOS
run --book nano-bot-book/es/code/ch09/llevar.py        # Windows
```

Este es el ejemplo más largo hasta ahora, así que lo vamos a ver por
pasos. Primero la caja de herramientas de arriba: `buscar` y `distancia` (y
`casilla_libre_junto_a`, que busca una casilla libre junto a un bot para
construir):

```python
def buscar(my_bots, tipo):
    """El primer bot vivo de este tipo, o None si no hay ninguno."""
    for bot in my_bots:
        if bot.type == tipo and bot.is_alive:
            return bot
    return None
```

`buscar(my_bots, "NanoCollector")` recorre tus bots y devuelve el primer
recolector, o `None` si todavía no construiste ninguno. Fíjate en el
`return` **dentro** del ciclo: en cuanto encuentra uno, la función se
detiene y lo devuelve. Si el ciclo termina sin encontrar ninguno, la última
línea devuelve `None`.

Ahora la estrategia. El estado vive en `self.trabajo`, y empieza como
`"recolectando"`:

```python
    def __init__(self):
        super().__init__()
        self.trabajo = "recolectando"    # el trabajo del recolector: su ESTADO
```

Los pasos 1 y 2 plantan la aguja y construyen el recolector. Cada uno
termina con un `return` solo, que significa *«eso es todo por este
turno»*: el resto del método se salta hasta que esas cosas existan.

```python
        # Paso 1: planta la aguja.
        if aguja is None:
            ...camina hasta el lado del punto y construye...
            return                       # no hay nada más que hacer en este turno
```

El paso 3 es el corazón de todo, el único lugar donde cambia el trabajo:

```python
        # Paso 3: cambia de trabajo solo cuando está lleno o vacío.
        if self.trabajo == "recolectando" and recolector.azn == 20:
            self.trabajo = "entregando"
        elif self.trabajo == "entregando" and recolector.azn == 0:
            self.trabajo = "recolectando"
```

Y el paso 4 hace lo que diga el trabajo actual:

```python
        # Paso 4: haz el trabajo.
        if self.trabajo == "recolectando":
            if recolector.position == nodo:
                recolector.collect_from(nodo)    # parado SOBRE el nodo
            else:
                recolector.move_to(nodo)
        else:
            if recolector.position == punto:
                recolector.transfer_to(punto)    # parado SOBRE la aguja
            else:
                recolector.move_to(punto)
```

Ejecútalo, y mira cómo la burbuja del recolector cambia entre
`recolectando` y `entregando`. ⭐⭐⭐

### Dibujarlo como una máquina

Los programadores dibujan el estado así:

```
                   lleno (azn == 20)
           ┌──────────────────────────────────┐
           │                                  ▼
   ┌──────────────┐                    ┌────────────┐
   │ recolectando │                    │ entregando │
   └──────────────┘                    └────────────┘
           ▲                                  │
           └──────────────────────────────────┘
                   vacío (azn == 0)
```

Dos cajas (los estados) y dos flechas (lo que lo hace cambiar). Esto se
llama una *máquina de estados*. Los fantasmas de los juegos de laberintos,
los enemigos que patrullan y después te persiguen, los semáforos: todos son
máquinas de estados. Algunas tienen dos estados, otras tienen docenas, pero
la idea es la misma.

> **Idea clave.** Cuando «¿qué hago?» depende de lo que estabas haciendo
> antes, recuérdalo en una variable: el **estado**. Cambia el estado en un
> solo lugar, por razones claras. Actúa según el estado en todos los demás.

---

## Sin memoria

¿Y si nos saltamos el estado y simplemente decimos «si llevas algo,
entrégalo»?

```bash
./run.sh --book nano-bot-book/es/code/ch09/demasiado_impaciente.py   # Linux, macOS
run --book nano-bot-book/es/code/ch09/demasiado_impaciente.py        # Windows
```

```python
        if recolector.azn > 0:                   # ¿lleva algo, lo que sea? ¡a entregar!
            ...ve a la aguja y entrega...
        else:
            ...ve al nodo y recolecta...
```

Ejecútalo y mira. Después de **un** turno recolectando, el recolector tiene
5 de AZN, así que sale hacia la aguja. Descarga 5, vuelve por 5 más, y así:
un viaje por cada 5 unidades en vez de cada 20. La burbuja cuenta los
viajes. ⭐ solo una estrella, porque la aguja nunca se llena.

Vuelve a ejecutar `llevar.py` y compara. Los mismos bots, el mismo mapa,
los mismos movimientos. La única diferencia es una palabra que se recuerda.

> **Pruébalo.** En `llevar.py`, cambia `recolector.azn == 20` por
> `recolector.azn >= 10`. ¿Qué pasa con el número de viajes? ¿Y con las
> estrellas?
>
> **Pruébalo.** Agrega un tercer estado, `"descansando"`. Cuando la aguja
> tenga más de 80 de AZN, el recolector descansa (`recolector.stop()`) en
> vez de recolectar. Lo puedes leer con
> `map_info.habitas_points[0].azn_stored`. Primero dibuja tu nueva máquina
> de estados en papel: tres cajas, y las flechas entre ellas.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch09/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch09/caza_de_errores.py        # Windows
```

El recolector se llena con 20 de AZN… y se queda parado sobre el nodo,
para siempre. No se rompe nada. Cero estrellas.

Aquí va un truco de detective para los errores de estado: **haz que el bot
diga su estado.** Agrega esto como última línea de `what_to_do_next`:

```python
        recolector.say(self.trabajo)
```

Ejecútalo otra vez. Cuando el recolector se llena, la burbuja cambia a
`entregando`, así que el cambio funciona. Pero el bot sigue sin moverse.
Entonces el problema tiene que estar en la parte que **actúa** según el
estado. Mira el `elif` con mucho cuidado, letra por letra.

Python compara los textos exactamente. `"entregando"` y una palabra escrita
aunque sea un poquito distinta son tan diferentes para Python como `"gato"`
y `"perro"`. No se rompe nada, porque comparar dos textos distintos está
perfectamente bien: la respuesta simplemente siempre es `False`.

---

## Reto ⭐

Las estrellas extra de la misión piden entregar 60 de AZN antes del turno
160 **y** llevar la aguja a 80 de AZN. `llevar.py` ya lo hace. ¿Puedes
hacerlo **más rápido**?

Ideas para probar (cambia una cosa a la vez, y ejecuta después de cada una):

- Construye el recolector antes de caminar hasta el punto.
- Empieza a entregar con 15 en vez de 20. ¿Mejor o peor?
- Cuenta las entregas en `self.entregas` y haz que el recolector lo diga.

Anota en qué turno aparece la tercera estrella con cada idea. Así es como
los programadores de verdad mejoran su código: medir, cambiar una cosa,
volver a medir. (El capítulo 17 trata justamente de esto.)

(Algunas ideas y mediciones: `code/answers/ch09_reto.py`.)

---

## Lo que aprendiste

- Un **NanoCollector** recolecta parado **sobre** un nodo de AZN y entrega
  parado **sobre** la aguja, 5 por turno, y lleva hasta 20.
- Una aguja alimentada gana mucho más: `20 + 2 × AZN` puntos por turno.
- El **estado** es lo que un bot recuerda sobre lo que está haciendo: `self.trabajo`.
- Cambia el estado en un solo lugar, por razones claras; actúa según él en los demás.
- Una **máquina de estados** son cajas (estados) y flechas (lo que los hace cambiar).
- Un `return` dentro de un ciclo detiene la función en cuanto encuentra la respuesta.
- Un `return` solo termina antes de tiempo el código de este turno.
- Para los errores de estado, haz que el bot **diga** su estado.

## Palabras nuevas

- **NanoCollector**: el bot que lleva AZN.
- **nodo de AZN**: una fuente de AZN en el mapa.
- **estado**: lo que algo recuerda sobre lo que está haciendo.
- **máquina de estados**: un conjunto de estados y las reglas para pasar de uno a otro.

---

**Respuesta de la caza de errores:** a `"entrgando"` le falta una *e*.
Debería ser `elif self.trabajo == "entregando":`. (Un buen hábito: guarda
los nombres de los estados en constantes con nombre,
`ENTREGANDO = "entregando"`, y usa el nombre. Así un error de escritura se
convierte en un NameError que se rompe haciendo ruido, en vez de un error
silencioso.)

**Siguiente (parte 3):** [todo un equipo de recolectores (capítulo 10, en inglés). →](../../chapters/10-many-bots.md)

---

<!-- nav -->
[← 8 · Crea tus propios comandos](08-tus-propios-comandos.md) · [Índice](../README.md) · [10 · Many bots at once (en inglés) →](../../chapters/10-many-bots.md)
<!-- /nav -->
