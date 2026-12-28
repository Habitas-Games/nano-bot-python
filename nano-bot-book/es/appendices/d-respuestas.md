# Apéndice D · Respuestas
<!-- nav -->
[← C · Palabras nuevas](c-palabras-nuevas.md) · [Índice](../README.md) · [E · Para docentes y familias →](e-para-docentes-y-familias.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/d-answers.md sha256:af36baeb140e -->

Cada respuesta de aquí es un archivo de verdad en `code/answers/`. Ábrelo
en el juego para ver cómo gana sus estrellas:

```bash
./run.sh --book nano-bot-book/es/code/answers/ch01_reto.py   # Linux, macOS
run --book nano-bot-book/es/code/answers/ch01_reto.py        # Windows
```

Casi siempre hay más de una respuesta correcta. Si la tuya gana las
estrellas y puedes explicar cada línea, está bien, aunque se vea distinta de
estas.

---

## Capítulo 1 · Tu primera orden

**Caza de errores:** `nano_ai.move_to(16, 3)` le da dos números a
`move_to`. Una posición es un solo valor con sus propios paréntesis:
`nano_ai.move_to((16, 3))`.

**Reto** (`code/answers/ch01_reto.py`):

```python
        nano_ai.move_to((16, 3))
        nano_ai.say("hola, cuerpo")
        self.mark((16, 3), "aquí va la medicina")
        self.mark((2, 3), "empecé aquí")
```

Aquí el orden de estas cuatro líneas no importa: cada una es una orden
aparte, y todas se dan en cada turno.

---

## Capítulo 2 · Nombres para las cosas

**Caza de errores:** `MTEA` está mal escrito. Debería ser `META`.

**Reto** (`code/answers/ch02_reto.py`):

```python
META = (16, 3)
ETIQUETA = "medicina"
SALUDO = "hola"

…
        x, y = nano_ai.position

        pasos_que_faltan = (META[0] - x) + (META[1] - y)   # el extra: a lo ancho + hacia abajo

        nano_ai.move_to(META)
        self.mark(META, ETIQUETA)
        nano_ai.say(f"{SALUDO} desde x={x}, faltan {pasos_que_faltan}")
```

El extra funciona aquí porque la meta está a la derecha del bot y a la
misma altura. Si la meta estuviera a la **izquierda**, `META[0] - x` daría
negativo. Los programadores lo arreglan con `abs(...)`, que quita el signo
menos: `abs(-4)` es `4`. Lo vas a usar en el capítulo 6.

---

## Capítulo 3 · Otra vez, y otra vez, y otra vez

**Caza de errores:** `veces = veces + 1` usa un nombre que solo existe
dentro de este turno. La cuenta está en la libreta:
`self.veces = self.veces + 1`.

**Reto** (`code/answers/ch03_reto.py`):

```python
    def __init__(self):
        super().__init__()
        self.turnos = 0
        self.posicion_anterior = (2, 3)  # donde empieza el bot

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.turnos += 1
        nano_ai.say(f"faltan: {TURNOS_DE_LA_MISION - self.turnos}")
        nano_ai.move_to(META)
        self.mark(META, "meta")

        # El extra: dibuja el paso del turno pasado y recuerda dónde estamos ahora.
        self.line(self.posicion_anterior, nano_ai.position)
        self.posicion_anterior = nano_ai.position
```

El orden de las dos últimas líneas importa: primero dibuja con la posición
**vieja**, y **después** recuerda la nueva. Si las cambias de lugar, la
línea va desde el bot hasta sí mismo.

---

## Capítulo 4 · Tomar decisiones

**Caza de errores:** `if nano_ai.position = META:` usa `=` (guardar). Una
pregunta necesita `==` (comparar): `if nano_ai.position == META:`.

**Reto** (`code/answers/ch04_reto.py`):

```python
    def __init__(self):
        super().__init__()
        self.llego_en = 0                # 0 significa "todavía no llega"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(META, "meta")

        if nano_ai.position == META:
            if self.llego_en == 0:       # solo la PRIMERA vez que estamos aquí
                self.llego_en = map_info.turn
            nano_ai.say(f"llegué en el turno {self.llego_en}")
        elif map_info.turn < 10:
            nano_ai.say("¿listos?")
        else:
            nano_ai.say("caminando")
            nano_ai.move_to(META)
```

Dos cosas para fijarse:

- **Un `if` dentro de un `if`.** Está permitido, y es muy común. El `if` de
  adentro tiene un paso más de sangría, así que solo se pregunta cuando la
  respuesta de afuera fue sí.
- **La revisión de llegada va primero.** Python se detiene en la primera
  pregunta que da `True`. Si la pregunta `turn < 10` fuera primero, aquí no
  cambiaría nada, pero acostúmbrate a preguntarte «¿qué caso debería
  ganar?» cuando ordenas tus preguntas.

---

## Capítulo 5 · Listas

**Caza de errores:** en la última parada, `self.parada` pasa de 2 a 3 y
`RUTA[3]` no existe. Solo pasa a la siguiente mientras haya una siguiente:
`if nano_ai.position == destino and self.parada < len(RUTA) - 1:`.

**Reto** (`code/answers/ch05_reto.py`): la casa es simplemente una parada
más al final de la lista.

```python
RUTA = [(4, 2), (17, 2), (10, 8), (2, 5)]       # la última parada es la casa
…
        destino = RUTA[self.parada]
        ultima_parada = len(RUTA) - 1

        if nano_ai.position == destino and self.parada < ultima_parada:
            self.parada += 1
            destino = RUTA[self.parada]

        if nano_ai.position == RUTA[ultima_parada]:
            nano_ai.say("¡en casa!")
        else:
            nano_ai.say(f"parada {self.parada + 1} de {len(RUTA)}")
```

Como el código usa `len(RUTA)` y nunca el número 3, agregar una parada a la
lista fue el único cambio necesario.

---

## Capítulo 6 · Construir cosas

**Caza de errores:** un NanoAI no puede construir en su propia casilla.
Construye cuando `distancia == 1`, y camina solo mientras `distancia > 1`.

**Reto** (`code/answers/ch06_reto.py`):

```python
        al_lado = distancia == 1
        alcanza = map_info.azn_bank >= COSTO_AGUJA
        sigue_libre = sitio.owner_id == -1

        if al_lado and self.llego_en == 0:
            self.llego_en = map_info.turn

        if al_lado and alcanza and sigue_libre:
            nano_ai.build("NanoNeedle", punto)
        elif distancia > 1:
            nano_ai.move_to(punto)

        if self.llego_en > 0:
            nano_ai.say(f"llegué en el turno {self.llego_en}")
```

`and` puede unir todas las preguntas que quieras. Todas tienen que ser
`True`.

---

## Capítulo 7 · Ciclos

**Caza de errores:** la decisión estaba dentro del ciclo y usaba `sitio`.
Saca las últimas cinco líneas del ciclo y usa `mejor` / `pasos_del_mejor`.

**Reto** (`code/answers/ch07_reto.py`): dos ciclos, uno después del otro.
El primero encuentra al ganador; el segundo dibuja las líneas.

```python
        for sitio in map_info.habitas_points:           # ciclo 2: líneas a los demás
            if sitio is not mejor:
                self.line(nano_ai.position, sitio.position)

        self.mark(mejor.position, f"el más cercano: {pasos_del_mejor}")   # el extra
```

`is not` pregunta «¿este es un objeto distinto de aquel?». Es la prueba
correcta para «no es el mismo punto», porque dos puntos distintos nunca
pueden ser el mismo objeto.

---

## Capítulo 8 · Crea tus propios comandos

**Caza de errores:** `distancia` calculaba la respuesta pero nunca la
devolvía, así que devolvía `None`. Agrega `return`.

**Reto** (`code/answers/ch08_reto.py`):

```python
def pasos_hasta(bot, punto):
    """Cuántos pasos hay entre el bot y el punto."""
    return distancia(bot.position, punto)


def puntos_libres(sitios):
    """Solo los sitios que todavía no son de nadie."""
    resultado = []
    for sitio in sitios:
        if sitio.owner_id == -1:
            resultado.append(sitio)
    return resultado
…
        destino = mas_cercano(nano_ai.position, puntos_libres(map_info.habitas_points))
        if destino is None:
            return                       # ya no queda nada libre
```

`resultado.append(sitio)` agrega un elemento al final de una lista. Armar
una lista nueva empezando vacía y agregando cosas es un patrón que vas a
usar todo el tiempo. En el capítulo 10 vas a ver una forma más corta de
escribirlo.

---

## Capítulo 9 · ¿Qué estoy haciendo?

**Caza de errores:** `"entrgando"` está mal escrito, así que la rama de
entregar nunca se ejecuta. Arregla la escritura o, mejor, usa una constante
con nombre.

**Reto:** esto es lo que medimos en el mapa de práctica (el turno en que
apareció la tercera estrella):

| Idea | Tercera estrella | Estrellas |
|---|---|---|
| `llevar.py`: entregar cuando está lleno (20) | turno 223 | ⭐⭐⭐ |
| Construir el recolector antes de plantar la aguja | turno 227 | ⭐⭐⭐ |
| Entregar con 15 | nunca | ⭐⭐ |
| Entregar con 10 | nunca | ⭐ |

¿Sorprendido? Construir primero el recolector **suena** más rápido. Pero en
nuestra versión se quedó parado hasta que se plantó la aguja (el `return`
del paso 1 se salta todo lo de abajo, incluidas las órdenes del
recolector), y se construyó al principio, más lejos del nodo de AZN. Y
entregar antes de tiempo significa caminar más por la misma cantidad de
AZN. Esperar a estar lleno gana. El archivo de la respuesta
(`code/answers/ch09_reto.py`) es `llevar.py` más un contador de entregas:

```python
        elif self.trabajo == "entregando" and recolector.azn == 0:
            self.trabajo = "recolectando"
            self.entregas += 1
…
        recolector.say(f"{self.trabajo} ({self.entregas} hechas)")
```

La lección importa más que los números: **las ideas que suenan bien
pueden ser peores.** La única forma de saberlo es medir.

## Capítulo 10 · Muchos bots a la vez

**Caza de errores:** `self.trabajos[recolector.id]` lee una clave que nunca
se guardó, porque un recolector nuevo todavía no tiene trabajo. Usa
`self.trabajos.get(recolector.id, "recolectando")`.

**Los Pruébalo, medidos:**

| Cambio | Qué pasa | Estrellas |
|---|---|---|
| Construir 5 recolectores en vez de 3 | solo aparecen 3: el banco queda vacío después de la aguja y tres recolectores | (`contar_el_equipo.py` no da estrellas de todos modos) |
| Borrar `self.trabajos[recolector.id] = trabajo` | el trabajo se olvida en cada turno. Un recolector lleno sale, descarga solo 5 y vuelve a estar «recolectando», así que regresa por más: un viaje largo por cada 5 de AZN. 100 de AZN en el turno 192 | ⭐⭐ |
| Todos los recolectores en `nodos[0]` | todos caminan al mismo nodo, algunos desde lejos. 100 de AZN en el turno 127 | ⭐⭐ |

**Reto:** dos contadores, puestos en 0 **antes** del ciclo, y un `if`
dentro de él (`code/answers/ch10_reto.py`):

```python
        recolectando = 0
        entregando = 0
        for recolector in recolectores:
            ...
            if trabajo == "recolectando":
                recolectando = recolectando + 1
            else:
                entregando = entregando + 1

        nano_ai.say(f"{recolectando} recolectando, {entregando} entregando")
```

¿Por qué antes del ciclo? Si los pones en 0 **dentro** del ciclo, vuelven a
0 con cada recolector, y nunca puedes contar más allá de 1.

## Capítulo 11 · Elegir entre lo que queda

**Caza de errores:** `sitio.owner_id != -1` se queda con los puntos que
**sí** tienen dueño. Al principio no hay ninguno, así que `libres` está
vacía y `destino` es `None`. Usa `== -1`.

**Los Pruébalo, medidos:**

| Cambio | Los cinco puntos | Estrellas |
|---|---|---|
| `repartirse.py`: el más cercano primero | turno 78 | ⭐⭐⭐ |
| `libres[0]`: el orden de la lista | turno 134 | ⭐⭐⭐ |
| `cambio_de_idea.py`: el más lejano, elegido en cada turno | nunca | ninguna |
| `decidete.py`: el más lejano, recordado | turno 234 | ⭐⭐⭐ |
| `decidete.py` con `mas_cercano` | turno 78 | ⭐⭐⭐ |

El más cercano con memoria es exactamente igual de rápido que sin ella: ir
primero al más cercano nunca cambia de idea, así que la memoria no cambia
nada. La memoria importa cuando la elección podría dar vuelta.

**Reto:** un ciclo más antes de elegir (`code/answers/ch11_reto.py`):

```python
        for sitio in libres:
            pasos = distancia(nano_ai.position, sitio.position)
            self.mark(sitio.position, f"{pasos} pasos", "white")
```

Mira los números mientras el NanoAI camina: el más chico siempre es el
punto hacia donde va.

## Capítulo 12 · ¡Cuidado!

**Caza de errores:** `peligro.position` debería ser `peligro["position"]`.
Un peligro es un diccionario.

**Los Pruébalo, medidos:**

| Cambio | Qué pasa | Estrellas |
|---|---|---|
| `defenderse.py` tal como está | la célula desaparece en el turno 77; al recolector le quedan 45 de 50 de vida | ⭐⭐⭐ |
| Sin vigía (`nano_ai.stop()`) | igual no se pierde ningún bot, pero el recolector termina con **3** de 50 de vida. Solo ve la célula cuando ya la tiene casi encima | ⭐⭐⭐ (¡por poco!) |
| Esperar en vez de disparar (`recolector.stop()`) | totalmente seguro: vida completa toda la partida. Pero el vigía siempre ve la célula a 12 pasos o menos, así que el recolector espera **para siempre** y no entrega nada | ninguna |

La segunda fila es suerte, no un plan: unos pocos puntos de vida para el
otro lado y el recolector se pierde. La tercera fila es el error contrario.
«Espera mientras haya peligro» necesita un peligro que se vaya.

**Reto:** un contador en `self` (`code/answers/ch12_reto.py`):

```python
            recolector.defend(mas_cerca["position"])
            self.disparos = self.disparos + 1
…
        if self.disparos > 0:
            nano_ai.say(f"todo despejado después de {self.disparos} disparos")
```

Hicieron falta 49 disparos, pero solo 18 dieron en el blanco. Los otros 31
quedaron bloqueados: mientras la célula recorre su sala, hay hueso entre
ella y el recolector, y un disparo no puede atravesar el hueso. (Mira con
atención: un disparo bloqueado se dibuja gris en vez de con tu color.)

## Capítulo 13 · En la niebla

**Caza de errores:** `enemigo["Type"]` debería ser `enemigo["type"]`. Las
claves son exactas, mayúsculas incluidas.

**Los Pruébalo, medidos:**

| Filas | `range` da | Encontrado | Estrellas |
|---|---|---|---|
| a 9 (`buscar.py`) | 3, 12, 21 | turno 354 | ⭐⭐⭐ |
| a 6 | 3, 9, 15, 21 | turno 377 | ⭐⭐⭐ |
| a 10 | 3, 13 | nunca | ninguna |
| a 12 (`filas_anchas.py`) | 3, 15 | nunca | ninguna |

Más filas es más seguro pero más lento. Muy pocas filas dejan abajo una
franja que nadie ve nunca, y justo ahí es donde duerme el rival. Un buen
espacio es un poco menos que el doble de lo que puedes ver, **y** la
última fila debería quedar cerca del borde de abajo.

**Reto:** numera las paradas con un contador (`code/answers/ch13_reto.py`):

```python
        numero = 1
        for lugar in self.ruta:
            self.mark(lugar, f"parada {numero}")
            numero = numero + 1
```

## Capítulo 14 · El otro equipo

**Caza de errores:** `e["type"] == "Collector"` no coincide con nada: los
recolectores enemigos son `"NanoCollector"`. La lista de atacantes siempre
está vacía.

**Los Pruébalo, medidos** (cuatro atacantes destruidos para…):

| Cambio | Resultado | Estrellas |
|---|---|---|
| `defender_la_linea.py`: el más débil primero, vigía en (13, 3) | turno 138, aguja intacta | ⭐⭐⭐ |
| El atacante más cercano en vez del más débil | turno 138 | ⭐⭐⭐ |
| Cada recolector a un atacante distinto | turno 138 | ⭐⭐⭐ |
| Vigía en (11, 3) | turno 142 | ⭐⭐⭐ |
| `sobre_la_aguja.py`: vigía en (9, 3) | el NanoAI se pierde en el turno 143, la aguja en el 191 | ninguna |

Cómo eliges el blanco **no hizo ninguna diferencia** aquí: cinco
recolectores derriban a un atacante en pocos turnos, elijan al que elijan.
Dónde se para el NanoAI hizo **toda** la diferencia. ¿No es lo que
esperabas? Para eso sirve medir (capítulo 17).

**Reto:** una lista de ids, y `not in` (`code/answers/ch14_reto.py`):

```python
        for atacante in atacantes:
            if atacante["id"] not in self.vistos:
                self.vistos.append(atacante["id"])
…
        nano_ai.say(f"vi {len(self.vistos)} atacantes")
```

Para el turno 400 dice `vi 7 atacantes`: las tres oleadas, 2 + 2 + 3.

## Capítulo 15 · Tu primera estrategia completa

**Caza de errores:** la llamada `self.mover_constructor(nano_ai, agujas, map_info)`
deja afuera `recolectores`. Haz que la llamada coincida con la línea del
`def`.

**Los Pruébalo, medidos** (examen final, contra 230.533):

| Cambio | Tu puntaje | Estrellas |
|---|---|---|
| `estrategia_completa.py` | 381.795 | ⭐⭐⭐ |
| `LLENO = 5` | 295.266 | ⭐⭐⭐ |
| `MAX_AGUJAS = 3` | 381.795 (sin cambios: después de dos agujas y tres recolectores solo quedan 10 de AZN) | ⭐⭐⭐ |

**Reto:** dos líneas en `mover_recolectores` (`code/answers/ch15_reto.py`):

```python
            self.line(recolector.position, aguja, "cyan")    # quién alimenta cuál aguja
            self.mark(nodo, "mi nodo", "green")
```

## Capítulo 16 · Los errores son pistas

**Caza de errores:** el NanoAI construye en `(x, y + 2)`, a dos casillas.
*What your code did* dice que la casilla tiene que estar al lado del NanoAI.
Usa `y + 1`, o `casilla_libre_junto_a`.

**Reto:** no hay una sola respuesta, porque se trata de **tu** estrategia.
Cosas que la gente suele descubrir:

- El NanoAI pasa cientos de turnos quieto después de su última
  construcción. (¿Podría hacer algo útil? ¿Ser vigía?)
- Una aguja pasa mucho tiempo en 0 de AZN al principio, porque los
  recolectores se construyen antes que ella y se van a un nodo lejano.
- El banco nunca se gasta: hay AZN para otro recolector que nunca se
  construye, por el orden de los `if`.

Lo que sea que encontraste, lo encontraste **mirando**, no adivinando.

## Capítulo 17 · ¿Es mejor? Demuéstralo.

**Caza de errores:** `LLENO = 10` está puesto, pero `hacer_trabajo` todavía
dice `recolector.azn == 20`. Una perilla solo funciona si el código la lee.

**Reto:** lo que probamos está en `code/answers/ch17_reto.py`. Después de la
primera aguja y dos recolectores, el NanoAI construye un NanoExplorer (15
de AZN) que se para a mitad de camino entre la primera aguja y el centro del
mapa, vigilando. El banco, contra los ocho ejemplos:

| Versión | contra `example_combat` | contra `example_strategy` | En total |
|---|---|---|---|
| Capítulo 15 | 2 de 16 | 13 de 16 | 62 % |
| `defender.py` | 3 de 16 | 15 de 16 | 64 % |
| con un vigía | 4 de 16 | **16 de 16** | **65 %** |

Mejor, paso a paso, y el vigía gana **todas** las partidas contra la
estrategia de ejemplo. En el examen final hace 386.580 contra apenas 71.690:
ahora los recolectores ven los bots del rival, y les disparan. Pero contra
`example_combat`, todavía solo 4 victorias de 16. Para frenar a un luchador
que persigue hace falta más que un vigía. Ese es tu próximo experimento.

## Capítulo 18 · El cuerpo vivo

**Caza de errores:** `map_info.regrowth_every` debería ser
`map_info.regrow_every`. Solo se rompe en el turno 1, el único turno en que
se ejecuta esa línea.

**Los Pruébalo, medidos** (Starved Marrow, contra la estrategia de ejemplo):

| Versión | Tu puntaje | Rival | Turnos recolectando | Estrellas |
|---|---|---|---|---|
| `el_reloj.py`: el nodo más cercano a la aguja | 35.605 | 26.239 | 18 | ⭐⭐⭐ |
| `desde_donde_estoy.py`: el nodo más cercano al recolector | 140.625 | 24.203 | 48 | ⭐⭐⭐ |
| `a_la_medida_del_mapa.py`: llevar 15, el nodo más chico | 144.695 | 25.755 | 46 | ⭐⭐⭐ |
| El nodo **promedio** en vez del más chico | 140.625 | 24.203 | 48 | ⭐⭐⭐ |

El promedio de 40, 40, 15 y 15 es 27, que es más que 20, así que
`self.lleno` se queda en 20 y no cambia nada. Una cuenta te lo habría dicho
antes de ejecutarlo.

**Reto:** el informe (`code/answers/ch18_reto.py`) imprime, por ejemplo:

```
turno 500: la aguja en (10, 30) tiene 56 de AZN
turno 600: la aguja en (10, 30) tiene 46 de AZN
turno 700: la aguja en (10, 30) tiene 36 de AZN
```

La cuenta: una aguja gasta 1 de AZN cada 10 turnos, así que 40 de AZN duran
40 × 10 = **400 turnos** sin que nadie la alimente. El informe coincide:
cuando los recolectores no están, la aguja pierde 10 de AZN cada 100 turnos.

## Capítulo 19 · ¿Y ahora qué?

**Caza de errores:** dentro de `actuar`, `nodo` debería ser `self.nodo`. El
Cargador lo guardó en `self` en `__init__`, así que ahí es donde vive.

**Reto:** dos líneas nuevas en la clase, y una burbuja más larga
(`code/answers/ch19_reto.py`):

```python
        self.esperas = 0              # en __init__
…
                recolector.collect_from(self.nodo)
                self.esperas = self.esperas + 1
…
        recolector.say(f"{self.trabajo}, {self.viajes} viajes, {self.esperas} esperas")
```

La estrategia no cambió nada. Ese es el sentido de una clase.

---

<!-- nav -->
[← C · Palabras nuevas](c-palabras-nuevas.md) · [Índice](../README.md) · [E · Para docentes y familias →](e-para-docentes-y-familias.md)
<!-- /nav -->
