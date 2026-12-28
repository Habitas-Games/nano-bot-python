# Capítulo 17 · ¿Es mejor? Demuéstralo.
<!-- nav -->
[← 16 · Los errores son pistas](16-los-errores-son-pistas.md) · [Índice](../README.md) · [18 · El cuerpo vivo →](18-el-cuerpo-vivo.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/chapters/17-prove-it.md sha256:2e6357e27629 -->

*En este capítulo dejas de adivinar. Vas a probar una estrategia en 128
partidas a la vez, cambiar una cosa a la vez y descubrir que algunas ideas
que parecen mejores no lo son, y que algunas que parecen inofensivas son
las peores de todas.*

**Mapa de práctica:** el mapa 11 de la Academy, *Final exam*, y después
**todos** los mapas de verdad.

---

## Una partida te puede engañar

La estrategia del capítulo 15 ganó el examen final por 66 %. ¿Es buena? Le
ganó a un rival, en un mapa, desde un lado. Quizás ese mapa le conviene.
Quizás ese rival es fácil.

Los científicos tienen una regla: **un solo resultado demuestra muy poco.**
Antes de creer algo, lo prueban muchas veces, en condiciones distintas. Tú
puedes hacer lo mismo, porque el juego tiene un *banco de pruebas*.

---

## El banco

El banco hace jugar a tu estrategia contra **todas** las demás
estrategias, en **todos** los mapas, desde **los dos** lados (una vez como
Cyan y otra como Amber). Desde la carpeta de nano-bot:

```bash
.venv/bin/python run_bench.py nano-bot-book/es/code/ch15/estrategia_completa.py --opponents "strategies/example_*.py"
```

(En Windows: `.venv\Scripts\python run_bench.py …`. O empieza una partida
normal desde el menú principal con tu estrategia, y presiona **B**.)
Son 8 rivales × 8 mapas × 2 lados: **128 partidas**. Usa todos los núcleos
de tu computadora, así que tarda minutos, no horas. Al final:

```
opponent              W   D   L   win%
example_combat        2   0  14     12%
example_container    13   0   3     81%
example_defense       9   0   7     56%
example_explorer     13   0   3     81%
example_full_roster  13   0   3     81%
example_ip_creator    7   0   9     44%
example_strategy     13   0   3     81%
example_strategy_v2   9   0   7     56%

Overall: 79W 0D 49L — 62% wins
```

W, D y L son victorias, empates y derrotas (*wins*, *draws*, *losses*), y
*opponent* es el rival. Léelo como una libreta de notas:

- Le gana a la estrategia de ejemplo **13 veces de 16**, no siempre. En
  algunos mapas pierde incluso contra esa.
- Contra `example_combat` no tiene nada que hacer: **2 victorias de 16**.
- En total, **62 %**. Bien, no excelente. Y ahora sabes dónde mirar.

> **Idea clave.** No preguntes «¿ganó?». Pregunta «¿cuántas veces gana, y
> contra quién?». Eso solo lo pueden responder muchas partidas.

---

## Cambia una cosa

Ahora intentemos mejorarla. La regla: **cambia una sola cosa**, corre el
banco y compara. Si cambias dos cosas y el puntaje se mueve, no puedes
saber cuál de las dos fue.

La estrategia del capítulo 15 tiene perillas. Aquí hay dos experimentos,
cada uno girando **una** perilla:

```bash
# Linux, macOS
./run.sh --book nano-bot-book/es/code/ch17/entregar_con_10.py
./run.sh --book nano-bot-book/es/code/ch17/nodo_minimo_20.py

# Windows
run --book nano-bot-book/es/code/ch17/entregar_con_10.py
run --book nano-bot-book/es/code/ch17/nodo_minimo_20.py
```

```python
LLENO = 10             # entregar_con_10.py: entrega con 10 de AZN en vez de 20
MINIMO_DEL_NODO = 20   # nodo_minimo_20.py: solo visita nodos con 20 de AZN o más
```

Las dos siguen ganando el examen final, tres estrellas cada una. Pero mira
los puntajes, y después el banco:

| Versión | Puntaje en el examen final | Banco: % de victorias |
|---|---|---|
| Capítulo 15 (`LLENO = 20`, `MINIMO_DEL_NODO = 5`) | 381.795 | **62 %** |
| `entregar_con_10.py` | 320.794 | 61 % |
| `nodo_minimo_20.py` | 336.873 | **50 %** |

¿Sorprendido? En el examen final, entregar con 10 parece claramente peor:
16 % menos puntos. Pero en 128 partidas casi no hace diferencia: una
partida de 128. Y `nodo_minimo_20.py`, que en el examen final solo parecía
un poco peor, es de lejos la peor en el banco. Esperar nodos llenos deja a
los recolectores parados sin hacer nada en muchos mapas.

**Una sola partida nos contó la historia equivocada las dos veces.** Por
eso existe el banco.

> **Pruébalo.** Gira una perilla tuya: `RECOLECTORES_POR_AGUJA = 3`, o
> `MAX_AGUJAS = 3`. Anota lo que crees que va a pasar **antes** de correr
> el banco. Después córrelo. ¿Acertaste?

---

## Cuando una buena idea no funciona

El banco dijo que nuestra mayor debilidad es `example_combat`. Combate
significa disparar, y aprendiste a disparar en el capítulo 12. Entonces, la
suposición: *si nuestros recolectores devuelven los disparos, nos va a ir
mejor contra él.*

```bash
./run.sh --book nano-bot-book/es/code/ch17/defender.py   # Linux, macOS
run --book nano-bot-book/es/code/ch17/defender.py        # Windows
```

```python
            a_tiro = [e for e in map_info.visible_enemies
                      if distancia(recolector.position, e["position"]) <= ALCANCE]
            blanco = enemigo_mas_debil(a_tiro)
            if blanco is not None:                         # primero el peligro (capítulo 12)
                recolector.defend(blanco["position"])
                recolector.say("defendiendo")
                numero = numero + 1
                continue
```

El puntaje del examen final no cambia nada: 381.795. La estrategia de
ejemplo nunca se acerca, así que no hay a quién dispararle. El banco:

| Versión | contra `example_combat` | En total |
|---|---|---|
| Capítulo 15 | 2 de 16 | 62 % |
| `defender.py` | 3 de 16 | 64 % |

Un poco mejor en total (ahora incluso le gana a la estrategia de ejemplo 15
veces de 16), pero contra combat sigue sin tener nada que hacer. **La
suposición estaba casi toda equivocada.** Eso no es un fracaso: es
información. Está pasando otra cosa.

¿Qué es? El capítulo 12 tiene la pista. Un recolector ve **2 casillas**.
Solo puede dispararle a lo que vea uno de tus bots. `example_combat` manda
un explorador a vigilar para su luchador (lo dice su archivo, arriba de
todo: ¡leer el código de otros está permitido!). Nuestros recolectores
están disparando a ciegas.

> **Ojo.** El banco también acepta `--seed 2`. A nosotros nos dio
> **exactamente** la misma tabla: en estos mapas, el azar casi nunca decide
> una partida. Los mapas distintos y los rivales distintos importan mucho
> más que la suerte.

---

## Caza de errores 🐞

```bash
./run.sh --book nano-bot-book/es/code/ch17/caza_de_errores.py   # Linux, macOS
run --book nano-bot-book/es/code/ch17/caza_de_errores.py        # Windows
```

*«Bajé `LLENO` a 10, y NO cambió NADA: ¡el mismo puntaje hasta el último
punto!»* No se rompe nada, tres estrellas, y exactamente 381.795, como en
el capítulo 15. Cuando un cambio **no** hace ninguna diferencia, pregunta:
¿lo que cambié se usa en algún lado? Busca `LLENO` en el archivo.

---

## Reto ⭐

Gánale a `example_combat` más seguido. La pista está arriba: dales ojos a
tus recolectores. Un NanoExplorer cuesta 15 de AZN y ve 30 casillas. Para
pagarlo, vas a tener que renunciar a algo (¿un recolector? ¿la segunda
aguja?). Anota tu plan, cambia una cosa a la vez y usa el banco para
revisar cada paso:

```bash
.venv/bin/python run_bench.py mi_version.py --opponents "strategies/example_combat.py"
```

(En Windows, `.venv\Scripts\python` en lugar de `.venv/bin/python`.)

(Lo que probamos nosotros está en `code/answers/ch17_reto.py`, y lo que
dijo el banco, en el [apéndice D](../appendices/d-respuestas.md).)

---

## Lo que aprendiste

- Una partida demuestra muy poco. El **banco** juega 128.
- Lee el banco como una libreta de notas: en total, y rival por rival.
- **Cambia una cosa**, y después mide. Primero anota lo que crees.
- Las ideas que parecen mejores pueden ser iguales, o peores. Solo medir lo dice.
- Una suposición equivocada es información, no un fracaso.
- Leer el código de otros es una buena forma de aprender por qué ganan.

## Palabras nuevas

- **banco de pruebas** (*test bench*): una herramienta que hace jugar a tu
  estrategia en muchas partidas y cuenta los resultados.
- **porcentaje de victorias** (*win%*): cuántas veces ganas, de todas las partidas.
- **experimento**: cambiar una cosa a propósito para ver qué hace.

---

**Respuesta de la caza de errores:** la perilla está puesta (`LLENO = 10`),
pero `hacer_trabajo` no la usa: todavía dice `recolector.azn == 20`. Así que
cambiar `LLENO` no cambia nada. Debería ser `recolector.azn >= LLENO`. (Una
perilla solo es una perilla si el código la lee.)

**Siguiente:** [el cuerpo vivo. →](18-el-cuerpo-vivo.md)

---

<!-- nav -->
[← 16 · Los errores son pistas](16-los-errores-son-pistas.md) · [Índice](../README.md) · [18 · El cuerpo vivo →](18-el-cuerpo-vivo.md)
<!-- /nav -->
