# Capítulo 18 · El cuerpo vivo
<!-- nav -->
[← 17 · ¿Es mejor? Demuéstralo.](17-demuestralo.md) · [Índice](../README.md) · [19 · ¿Y ahora qué? →](19-y-ahora-que.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/18-the-living-body.md sha256:ef84cb0b189a -->

*En este capítulo piensas en el tiempo. El cuerpo no es una foto quieta: la
medicina se gasta, el AZN vuelve a crecer y el mundo cambia mientras tus
bots caminan. Vas a leer el reloj del cuerpo, hacer algunas cuentas sobre
el futuro y armar un plan a la medida del mapa.*

**Mapa de práctica:** *Starved Marrow*, el mapa de verdad más hambriento,
contra la estrategia de ejemplo. (Es un mapa de práctica del libro: no lo
vas a encontrar en la lista de la Academy.)

---

## El reloj del cuerpo

Hay dos cosas que pasan solas, durante toda la partida:

- **Las agujas gastan medicina.** Cada 10 turnos, una aguja que tiene AZN
  gasta 1 unidad. Una aguja que dejas de alimentar se va secando de a poco.
- **El AZN vuelve a crecer.** Cada tantos turnos, cada nodo de AZN recupera
  1 unidad, hasta la cantidad con que empezó. Nunca más.

Tu código puede leer el reloj:

| Escribes | Obtienes |
|---|---|
| `map_info.dose_every` | una aguja gasta 1 de AZN cada esta cantidad de turnos |
| `map_info.regrow_every` | cada nodo recupera 1 de AZN cada esta cantidad de turnos |
| `nodo.max_quantity` | lo máximo que puede tener un nodo |

En la mayoría de los mapas los dos números son 10. En **Starved Marrow**,
los nodos recuperan solo cada **25** turnos. Empiezas con 80 de AZN en vez
de 150, hay solo cuatro nodos, y dos de ellos tienen apenas 15.

---

## Cuentas sobre el futuro

¿Cuánto AZN va a haber en total? Calculémoslo, como lo haría alguien que
planea.

**Marrow Junction** (capítulo 15): 10 nodos, cada uno crece 1 cada 10
turnos. Eso son 10 unidades cada 10 turnos: **1 de AZN por turno** para
todo el mapa. En 1500 turnos, unos **1.500 de AZN**, más los 380 que hay al
principio.

**Starved Marrow**: 4 nodos, cada uno crece 1 cada 25 turnos. Eso son 4
unidades cada 25 turnos: unos **0,16 de AZN por turno**. En toda una
partida, unos **240 de AZN**, más 110 al principio. Para **los dos**
equipos.

Y una aguja alimentada gasta 1 cada 10 turnos: **150 de AZN** en una
partida, solo para quedarse donde está.

Así que en Starved Marrow, todo el cuerpo produce apenas lo suficiente
para mantener alimentadas dos agujas. Cada unidad cuenta, y cada unidad
que recolectas **tú** es una que el rival no puede recolectar.

> **Idea clave.** Algunas preguntas son sobre el futuro: «¿cuánto va a
> haber?», «¿cuánto va a tardar?». Muchas veces las puedes responder con
> una cuenta antes de escribir nada de código de estrategia.

---

## Leer el reloj

```bash
./run.sh --book nano-bot-book/es/code/ch18/el_reloj.py   # Linux, macOS
run --book nano-bot-book/es/code/ch18/el_reloj.py        # Windows
```

Es la estrategia del capítulo 15, sin cambios, más dos pistas del capítulo
16. En el turno 1 imprime el reloj (mira debajo de **print()** en el turno
1):

```
las agujas gastan 1 de AZN cada 10 turnos
los nodos recuperan 1 de AZN cada 25 turnos
```

y cuenta los turnos que un recolector pasa de verdad parado sobre un nodo,
recolectando:

```python
            if trabajo == "recolectando" and recolector.position == nodo:
                self.turnos_recolectando = self.turnos_recolectando + 1
```

Todavía gana: 35.605 a 26.239. ⭐⭐⭐ Pero lee la burbuja del NanoAI al
final: **turnos recolectando: 18**. En 1500 turnos, dos recolectores
pasaron 18 turnos recolectando. El resto del tiempo estuvieron caminando.

---

## El mundo cambia mientras caminas

¿Por qué tanta caminata? Esta es la línea que elige un nodo:

```python
            nodo = mas_cercano(aguja, nodos)
```

*«El nodo más cercano a mi aguja».* Eso nunca cambia: la aguja no se mueve.
Pero los nodos sí cambian. El recolector del rival mantiene casi vacío el
nodo que está entre las dos agujas, y un nodo vaciado sale de la lista
hasta que vuelve a crecer a 5. Aquí eso tarda mucho: 25 turnos por cada
unidad. Así que «el buen nodo más cercano» sigue cambiando mientras el
recolector va en camino, y termina cruzando el mapa, una y otra vez, detrás
de un nodo que ya no vale la pena.

Ahora cambia **una palabra**:

```bash
./run.sh --book nano-bot-book/es/code/ch18/desde_donde_estoy.py   # Linux, macOS
run --book nano-bot-book/es/code/ch18/desde_donde_estoy.py        # Windows
```

```python
            nodo = mas_cercano(recolector.position, nodos)  # desde donde estoy, ahora
```

*«El nodo más cercano a donde estoy parado ahora».* Cuando un nodo deja de
valer la pena, el recolector va al buen nodo más cercano **a él**, y no de
vuelta al otro lado del mapa. Turnos recolectando: **48**. El puntaje:
**140.625** a 24.203. Casi seis veces lo del rival, por una palabra. ⭐⭐⭐

(En Marrow Junction también es mejor: 419.142 en vez de 381.795.)

> **Ojo.** Una elección que era correcta cuando un bot salió puede estar
> mal cuando llega. En un mapa lento, un viaje equivocado sale muy caro.
> Elige desde donde está el bot **ahora**.

---

## Un plan a la medida del mapa

Una cuenta más. Dos de los nodos de aquí nunca tienen más de **15**. Un
recolector que espera hasta llevar 20 se pararía en uno de esos nodos, lo
vaciaría, y después esperaría a que vuelvan a crecer 5 unidades más:
5 × 25 = **125 turnos** sin hacer nada.

Así que el plan: en el turno 1, mira el nodo más chico, y nunca pidas más
de lo que puede dar.

```bash
./run.sh --book nano-bot-book/es/code/ch18/a_la_medida_del_mapa.py   # Linux, macOS
run --book nano-bot-book/es/code/ch18/a_la_medida_del_mapa.py        # Windows
```

```python
        if map_info.turn == 1:
            ...
            el_menor = min([nodo.max_quantity for nodo in map_info.azn_nodes])
            if el_menor < self.lleno:
                self.lleno = el_menor
            print(f"el nodo más chico tiene {el_menor}, así que los recolectores llevan {self.lleno}")
```

`min(…)` da el número más chico de una lista. (También existe `max(…)`.)
En Starved Marrow, ahora los recolectores llevan 15. Puntaje: **144.695**.
Un poco mejor. Y en Marrow Junction, donde el nodo más chico tiene 30, no
cambia nada: `self.lleno` se queda en 20.

Esa es una estrategia que se *adapta*: el mismo código arma un plan
distinto en un mapa distinto, porque primero lee el mapa.

> **Pruébalo.** En vez del nodo más chico, usa el **promedio**:
> `sum(...) // len(...)` de todos los valores de `max_quantity`. Primero
> adivina: ¿mejor o peor en Starved Marrow? (Haz la cuenta: ¿cuál es el
> promedio de 40, 40, 15 y 15?)

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch18/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch18/caza_de_errores.py        # Windows
```

El reporte del error aparece en el turno 1, y después la partida sigue como
si nada. Dos estrellas: pierdes la de *sin errores*. ¿Por qué se rompe una
sola vez? ¿Y qué sugiere la pista?

---

## Reto ⭐

¿Qué tan llenas se mantienen tus agujas? Cada 100 turnos, imprime con
`print` el AZN de cada una de tus agujas (el informe del capítulo 16), en
`desde_donde_estoy.py`. Después responde con una cuenta: si una aguja tiene
40 de AZN y nadie la alimenta, ¿cuántos turnos tarda en quedar vacía?
Compara tu respuesta con el informe.

(Respuesta: `code/answers/ch18_reto.py`.)

---

## Lo que aprendiste

- El cuerpo tiene un reloj: las agujas gastan 1 de AZN cada
  `map_info.dose_every` turnos; los nodos recuperan 1 cada
  `map_info.regrow_every` turnos.
- Cuentas sobre el futuro: cuánto AZN produce un mapa, cuánto dura una espera.
- El mundo cambia mientras los bots caminan: elige desde donde está un bot **ahora**.
- `min(una_lista)` y `max(una_lista)` dan el más chico y el más grande.
- Una estrategia se puede **adaptar**: leer el mapa en el turno 1 y armar su plan.

## Palabras nuevas

- **dosis** (*dose*): la medicina que una aguja va gastando con el tiempo.
- **recuperación** (*regrowth*): el AZN que vuelve a un nodo, de a poco.
- **adaptarse**: cambiar tu plan para que calce con la situación.

---

**Respuesta de la caza de errores:** `map_info.regrowth_every` debería ser
`map_info.regrow_every`; la pista lo dice. Solo se rompe en el turno 1
porque es el único turno en que se ejecuta el `print`
(`if map_info.turn == 1:`). Después de un error, el turno siguiente empieza
de cero.

**Siguiente:** [¿y ahora qué? →](19-y-ahora-que.md)

---

<!-- nav -->
[← 17 · ¿Es mejor? Demuéstralo.](17-demuestralo.md) · [Índice](../README.md) · [19 · ¿Y ahora qué? →](19-y-ahora-que.md)
<!-- /nav -->
