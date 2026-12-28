# Capítulo 10 · Muchos bots a la vez
<!-- nav -->
[← 9 · ¿Qué estoy haciendo?](09-que-estoy-haciendo.md) · [Índice](../README.md) · [11 · Elegir entre lo que queda →](11-elegir-entre-lo-que-queda.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/10-many-bots.md sha256:5631f9a9842b -->

*En este capítulo tu enjambre crece a cinco bots. Vas a sacar bots de una
lista, darle a cada uno su propio trabajo y conocer el **diccionario**: una
forma de recordar una cosa para cada bot.*

**Mapa de práctica:** el mapa 6 de la Academy, *Production line*.

---

## Un recolector no da abasto

En el capítulo 9 un recolector alimentaba una aguja. Funcionaba, pero era
lento: pasaba casi todo el tiempo caminando. En este mapa hay **tres**
nodos de AZN, y empiezas con 100 de AZN. Eso alcanza para una aguja (40) y
tres recolectores (20 cada uno).

Tres recolectores llevan tres veces más. Pero solo si no se amontonan todos
en el mismo nodo, y solo si cada uno sabe cuál es **su propio** trabajo.

![Tres recolectores, tres nodos](../../images/es/ch10-three-collectors.png)

---

## Contar al equipo

Primero, mira al equipo.

```bash
./run.sh --book nano-bot-book/es/code/ch10/contar_el_equipo.py   # Linux, macOS
run --book nano-bot-book/es/code/ch10/contar_el_equipo.py        # Windows
```

El NanoAI planta la aguja, construye tres recolectores y después dice qué
tan grande es el equipo. Los recolectores todavía no trabajan: esta vez no
hay estrellas. Este es para mirar.

La línea nueva es esta:

```python
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]
```

Léela desde el medio: *«por cada bot en my_bots, si es un recolector,
ponlo en la lista nueva»*. Es una forma corta de escribir un ciclo que ya
conoces:

```python
        recolectores = []                        # una lista vacía
        for bot in my_bots:
            if bot.type == "NanoCollector":
                recolectores.append(bot)         # agrégalo al final
```

Las dos hacen exactamente lo mismo. La versión de una línea se llama
*comprensión de lista* (*list comprehension*). Crea una lista **nueva** y
deja `my_bots` como estaba.

Después `len(recolectores)` los cuenta, y el NanoAI construye hasta que
haya tres:

```python
        elif len(recolectores) < 3:
            ...construye un recolector junto al NanoAI...
```

Mira las burbujas sobre los recolectores. Cada una dice `soy el bot` y un
número. Ese número es el *id* del bot: cada bot de la partida tiene el
suyo, y nunca cambia. Dos recolectores se ven iguales, se paran en el mismo
tipo de lugar, llevan el mismo AZN. Su id es la forma en que **tu código**
los distingue.

> **Pruébalo.** Cambia el 3 por un 5. Primero adivina: ¿vas a tener cinco
> recolectores? (Cuenta el AZN.)

---

## ¿Un solo trabajo para todos?

En el capítulo 9 el trabajo vivía en `self.trabajo`. Probemos eso con tres
recolectores:

```bash
./run.sh --book nano-bot-book/es/code/ch10/un_trabajo_para_todos.py   # Linux, macOS
run --book nano-bot-book/es/code/ch10/un_trabajo_para_todos.py        # Windows
```

Mira las burbujas. Las tres dicen siempre la **misma** palabra. Cuando el
primer recolector se llena, `self.trabajo` pasa a ser `"entregando"`… para
todos. Los otros dos salen medio vacíos. Cuando uno de ellos llega vacío,
todos vuelven a cambiar.

Igual funciona, solo que mal: los 100 de AZN llegan en el turno 132, y la
estrella extra los pedía antes del turno 110. ⭐⭐

El problema es que hay un solo *estado* y tres bots. Cada recolector
necesita un trabajo propio.

---

## Un diccionario: un trabajo para cada bot

Una lista guarda las cosas **en orden**: elemento 0, elemento 1,
elemento 2. Un *diccionario* guarda las cosas **por nombre**: guardas un
valor bajo una *clave*, y después lo pides con la misma clave.

```python
trabajos = {}                      # un diccionario vacío: llaves
trabajos[7] = "recolectando"       # guarda "recolectando" bajo la clave 7
trabajos[9] = "entregando"         # guarda "entregando" bajo la clave 9
print(trabajos[7])                 # recolectando
trabajos[7] = "entregando"         # guardar otra vez reemplaza el valor viejo
```

Un diccionario de verdad funciona igual: buscas una **palabra** (la clave)
y encuentras su **significado** (el valor). Para nosotros, la clave es el
`id` de un recolector, y el valor es el trabajo de ese recolector.

```
       self.trabajos
   ┌───────┬────────────────┐
   │ clave │ valor          │
   ├───────┼────────────────┤
   │   3   │ "recolectando" │
   │   4   │ "entregando"   │
   │   5   │ "recolectando" │
   └───────┴────────────────┘
```

```bash
./run.sh --book nano-bot-book/es/code/ch10/linea_de_produccion.py   # Linux, macOS
run --book nano-bot-book/es/code/ch10/linea_de_produccion.py        # Windows
```

El diccionario empieza vacío, en `__init__`:

```python
        self.trabajos = {}               # id del recolector -> su trabajo
```

Y este es el ciclo que hace funcionar al equipo:

```python
        numero = 0
        for recolector in recolectores:
            nodo = nodos[numero % len(nodos)]
            trabajo = self.trabajos.get(recolector.id, "recolectando")
            trabajo = hacer_trabajo(recolector, trabajo, nodo, punto)
            self.trabajos[recolector.id] = trabajo
            recolector.say(trabajo)
            numero = numero + 1
```

Línea por línea:

1. `nodo = nodos[numero % len(nodos)]`: el recolector 0 recibe el nodo 0,
   el recolector 1 el nodo 1, el recolector 2 el nodo 2. (El `%` del
   capítulo 5 volvería a empezar en el nodo 0 si tuvieras un cuarto.)
2. `self.trabajos.get(recolector.id, "recolectando")`: busca el trabajo de
   este recolector. Un recolector recién construido todavía no está en el
   diccionario, así que `.get` devuelve el **valor por defecto**,
   `"recolectando"`.
3. `hacer_trabajo(...)`: todo el recolector del capítulo 9, convertido en
   una función. Recibe un recolector y su trabajo, le da sus órdenes y
   **devuelve** el trabajo (quizás uno nuevo).
4. `self.trabajos[recolector.id] = trabajo`: guarda el trabajo de vuelta
   bajo el id de este recolector, listo para el próximo turno.

Ejecútalo y mira las burbujas: ahora dicen cosas distintas. 100 de AZN
para el turno 75. ⭐⭐⭐

> **Idea clave.** Cuando cada bot necesita recordar su propia cosa, guarda
> un diccionario en `self`, con el `id` del bot como clave. Lee con
> `.get(id, valor_por_defecto)`, actúa, y vuelve a guardarlo.

> **Pruébalo.** Borra la línea `self.trabajos[recolector.id] = trabajo`.
> Primero adivina: ¿qué van a decir las burbujas cuando un recolector esté
> lleno? Ejecútalo.

> **Pruébalo.** Dale a cada recolector el **mismo** nodo: `nodo = nodos[0]`.
> ¿Siguen ganando tres estrellas? Mira por dónde caminan.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch10/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch10/caza_de_errores.py        # Windows
```

Se levanta la aguja, aparece el primer recolector… y el código se rompe.
El reporte del error dice `KeyError` y muestra tus variables en ese
momento. Mira `self.trabajos`. ¿Qué hay adentro? ¿Qué clave pidió el
código?

---

## Reto ⭐

Haz que el NanoAI pase lista en cada turno: *«2 recolectando, 1
entregando»*. Vas a necesitar dos contadores que empiecen en 0 antes del
ciclo, y un `if` dentro del ciclo. Conserva las tres estrellas.

(Respuesta: `code/answers/ch10_reto.py`.)

---

## Lo que aprendiste

- Una **comprensión de lista** crea una lista nueva a partir de otra:
  `[bot for bot in my_bots if bot.type == "NanoCollector"]`.
- `len(una_lista)` cuenta los elementos; `una_lista.append(elemento)` agrega uno.
- Cada bot tiene un **id**, un número que ningún otro bot tiene.
- Un **diccionario** guarda valores bajo claves: `trabajos[clave] = valor`.
- `trabajos.get(clave, valor_por_defecto)` lee una clave sin peligro, incluso antes de guardarla.
- Cuando muchos bots necesitan su propia memoria, usa un diccionario con el id como clave.

## Palabras nuevas

- **comprensión de lista**: un ciclo de una línea que construye una lista nueva.
- **id**: el número propio de un bot, distinto del de todos los demás.
- **diccionario**: una colección de valores guardados bajo claves.
- **clave**: el nombre bajo el que guardas un valor (y con el que lo buscas).
- **valor por defecto**: el valor que recibes cuando la clave no está.

---

**Respuesta de la caza de errores:** `self.trabajos[recolector.id]` pide
una clave que todavía no está guardada: un recolector nuevo no tiene
trabajo en el diccionario, y `self.trabajos` todavía es `{}`. Los corchetes
se rompen cuando falta la clave. Usa
`self.trabajos.get(recolector.id, "recolectando")`, que en ese caso
devuelve el valor por defecto.

**Siguiente:** [elegir entre lo que queda. →](11-elegir-entre-lo-que-queda.md)

---

<!-- nav -->
[← 9 · ¿Qué estoy haciendo?](09-que-estoy-haciendo.md) · [Índice](../README.md) · [11 · Elegir entre lo que queda →](11-elegir-entre-lo-que-queda.md)
<!-- /nav -->
