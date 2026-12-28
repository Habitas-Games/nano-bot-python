# Capítulo 16 · Los errores son pistas
<!-- nav -->
[← 15 · Tu primera estrategia completa](15-tu-primera-estrategia-completa.md) · [Índice](../README.md) · [17 · ¿Es mejor? Demuéstralo. →](17-demuestralo.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/16-bugs-are-clues.md sha256:095a04ad344f -->

*En este capítulo no hay Python nuevo. Hay un misterio: una estrategia que
funciona sin un solo error, y pierde. Lo vas a resolver como lo hacen los
programadores, como un detective: juntar pistas, hacer una suposición,
ponerla a prueba.*

**Mapa de práctica:** el mapa 11 de la Academy, *Final exam* (la misma
partida del capítulo 15).

---

## Los errores más difíciles no se rompen

Que el programa se rompa es un regalo. El juego se detiene en la línea,
muestra la línea roja, explica el error y te enseña tus variables. A estas
alturas ya arreglaste decenas.

Los errores difíciles son los silenciosos. El código funciona, los bots
están ocupados, no hay nada en rojo… y el resultado está mal. Python no te
puede decir qué está mal, porque para Python no hay nada mal. Solo tú sabes
lo que **querías** decir.

---

## El misterio

Alguien escribió su propia versión de la estrategia del capítulo 15. Se
ve casi igual. Ejecútala:

```bash
./run.sh --book nano-bot-book/es/code/ch16/misterio.py   # Linux, macOS
run --book nano-bot-book/es/code/ch16/misterio.py        # Windows
```

Planta dos agujas y construye tres recolectores. Los recolectores andan de
un lado a otro, ocupados. No hay errores. Y al final: **186.933** contra
los **230.533** de la estrategia de ejemplo. Pierde. La versión del
capítulo 15 ganó con 381.795.

Entonces algo es distinto. Pero ¿qué?

---

## El método del detective

Los detectives no adivinan a lo loco, y no cambian cosas al azar esperando
que el problema desaparezca. Trabajan por pasos:

1. **¿Qué esperaba?** Que los recolectores se llenen en un nodo, lleven 20
   de AZN a su aguja y mantengan la aguja bien alimentada.
2. **¿Qué pasó de verdad?** Perdimos, así que las agujas no pueden estar
   bien alimentadas. Eso sigue siendo una suposición. Tenemos que **verlo**.
3. **Junta pistas.** Haz que el código te muestre lo que sabe.
4. **Haz una suposición** que explique todas las pistas. (Los científicos
   la llaman *hipótesis*.)
5. **Pon a prueba la suposición** cambiando **una** sola cosa, y vuelve a
   ejecutar.

---

## Juntar pistas

Tienes más herramientas de las que crees:

| Herramienta | Qué muestra | Dónde la ves |
|---|---|---|
| `bot.say("…")` | una burbuja sobre un bot | el mapa |
| `self.mark(casilla, "…")` | un anillo y una etiqueta en una casilla | el mapa |
| `self.line(a, b)` | una línea entre dos casillas | el mapa |
| `print(…)` | el texto que quieras | *What your code did*, debajo de **print()** |
| *What your code did* | cada orden que recibió cada bot en este turno, y por qué algunas no funcionaron | debajo de tu código |
| **Espacio**, **←**, **→** | pausar, y retroceder o avanzar de a un turno | la barra de reproducción |

`print` (imprimir) es nuevo. Es la herramienta más antigua de Python para
buscar errores: escribe texto para ti, y para nadie más. Tus bots nunca lo
ven. El juego lo atrapa y lo muestra en el turno en que se imprimió.

Aquí está el misterio con tres pistas agregadas. **Lo que hace no
cambió**: solo lo que muestra.

```bash
./run.sh --book nano-bot-book/es/code/ch16/pistas.py   # Linux, macOS
run --book nano-bot-book/es/code/ch16/pistas.py        # Windows
```

```python
        # Pista 1: ¿cuánto hay en cada nodo?
        for nodo in map_info.azn_nodes:
            self.mark(nodo.position, f"{nodo.quantity}", "green")

        # Pista 2: un informe cada 100 turnos (búscalo debajo de "print()").
        if map_info.turn % 100 == 0:
            for sitio in map_info.habitas_points:
                if sitio.position in agujas:
                    print(f"turno {map_info.turn}: la aguja en {sitio.position} tiene {sitio.azn_stored} de AZN")
```

y cada recolector dice lo que lleva:

```python
            recolector.say(f"{trabajo} {recolector.azn}")  # pista 3: lo que lleva
```

`map_info.turn % 100 == 0` es `True` en los turnos 100, 200, 300… (el resto
de dividir por 100 es 0), así que el informe no te inunda.

---

## Leer las pistas

Pausa en el turno 100 y lee debajo de **print()**:

```
turno 100: la aguja en (8, 8) tiene 34 de AZN
turno 100: la aguja en (8, 41) tiene 0 de AZN
```

Avanza hasta el turno 400, y después al 800:

```
turno 800: la aguja en (8, 8) tiene 24 de AZN
turno 800: la aguja en (8, 41) tiene 22 de AZN
```

**Pista A:** las agujas nunca pasan de unos 25 de AZN. Una aguja bien
alimentada debería subir hacia 100. Así que los recolectores no están
trayendo mucho.

Ahora mira a un recolector cerca de tu primera aguja, alrededor del turno
300. Avanza con **→** y lee su burbuja y los números verdes de los nodos:

```
   turno 301   recolectando 0   camina al nodo en (5, 11), que tiene 1 de AZN
   turno 313   recolectando 0   llega: el nodo está en 0. Se da vuelta, hacia (11, 5)
   turno 321   recolectando 0   (5, 11) volvió a crecer a 1. Se da vuelta otra vez
   turno 329   recolectando 1   consiguió 1 de AZN. El nodo quedó vacío: se va a (11, 5)…
   turno 331   recolectando 1   …y vuelve: (5, 11) tiene 1 otra vez
```

**Pista B:** el recolector va y viene entre dos nodos, recolectando de a 1
de AZN. En 40 turnos recolectó 2 de AZN.

**Pista C:** mira los otros números verdes: **40, 40, 40**. Tres nodos
llenos, justo al lado, que nadie visita.

---

## La suposición, y la prueba

¿Qué línea de código elige el nodo? Esta, en `mover_recolectores`:

```python
        nodos = [nodo.position for nodo in map_info.azn_nodes if nodo.quantity > 0]
```

«Los nodos con más de 0 de AZN». Un nodo con **1** de AZN cuenta. Es el más
cercano a la aguja, así que se elige. Un recolector lo vacía en un turno,
así que sale de la lista y se elige el siguiente nodo… después vuelve a
crecer a 1, y se vuelve a elegir. ¿Te recuerda algo? Es el NanoAI del
capítulo 11 que cambiaba de idea a cada rato.

**La suposición:** los recolectores pierden el tiempo en nodos casi vacíos,
porque «más de 0» es demasiado poco para que valga el viaje.

**La prueba:** cambia esa **única** línea para que un nodo necesite al
menos 5 de AZN (un turno de recolección):

```python
        nodos = [nodo.position for nodo in map_info.azn_nodes if nodo.quantity >= 5]
```

Esa es exactamente la línea del capítulo 15, con su perilla
`MINIMO_DEL_NODO = 5`. El puntaje pasa de 186.933 a **381.795**: de perder a
ganar por 66 %. Una línea. La suposición explicaba todas las pistas, y la
prueba lo demostró.

> **Idea clave.** Cuando el código funciona pero el resultado está mal, no
> cambies cosas al azar. Haz que el código te **muestre** lo que sabe,
> encuentra una suposición que explique todas las pistas, y ponla a prueba
> cambiando una sola cosa.

> **Ojo.** Cuando resuelvas el misterio, saca las pistas (o conviértelas
> en comentarios). Una estrategia que imprime en cada turno hace que el
> panel sea difícil de leer.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch16/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch16/caza_de_errores.py        # Windows
```

Se levanta la aguja y después… nada. Nunca aparece un recolector. No se
rompe nada. Pausa en cualquier turno después de que se plantó la aguja y
lee **What your code did** para el NanoAI. Te dice qué orden recibió, y por
qué esa orden no funcionó.

---

## Reto ⭐

Sé tu propio detective. Toma **tu** estrategia de la Academy, o la del
capítulo 15, y agrégale una pista que nunca hayas usado: `self.line` desde
el NanoAI hasta el punto al que va, y un `print` cada 250 turnos con los
datos que hacen el puntaje (`map_info.azn_bank`, y cuánto AZN tiene cada
una de tus agujas). Juega una partida entera y anota una cosa que no sabías
de tu propia estrategia.

(Este reto no tiene respuesta: se trata de **tu** código. En el
[apéndice D](../appendices/d-respuestas.md) hay algunas ideas.)

---

## Lo que aprendiste

- Los errores más difíciles no se rompen: el código hace exactamente lo que
  escribiste, no lo que querías decir.
- El método del detective: esperar, observar, juntar pistas, suponer,
  probar.
- Pistas: `say`, `mark`, `line`, `print`, *What your code did*, y avanzar de
  a un turno.
- `print(…)` muestra texto debajo de **print()** en ese turno; solo lo ves tú.
- `turn % 100 == 0` hace algo cada 100 turnos.
- Cambia **una** sola cosa para poner a prueba una suposición.

## Palabras nuevas

- **depurar** (*debugging*): encontrar y arreglar los errores de un programa.
- **`print`**: muestra texto para ti, el programador.
- **hipótesis**: una suposición que explica las pistas, y que puedes poner a prueba.

---

**Respuesta de la caza de errores:** el NanoAI construye en `(x, y + 2)`,
dos casillas debajo de él. *What your code did* dice: *"build failed: the
cell must be next to the NanoAI (1 step, no diagonals) and not bone"* («no
se pudo construir: la casilla tiene que estar al lado del NanoAI, a 1 paso,
sin diagonales, y no ser hueso»). Debería ser `(x, y + 1)`. (Mejor todavía,
usa `casilla_libre_junto_a`, que además revisa el hueso.)

**Siguiente:** [¿es mejor? Demuéstralo. →](17-demuestralo.md)

---

<!-- nav -->
[← 15 · Tu primera estrategia completa](15-tu-primera-estrategia-completa.md) · [Índice](../README.md) · [17 · ¿Es mejor? Demuéstralo. →](17-demuestralo.md)
<!-- /nav -->
