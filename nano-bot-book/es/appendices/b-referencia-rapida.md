# Apéndice B · Referencia rápida
<!-- nav -->
[← A · Chuleta de Python](a-chuleta-de-python.md) · [Índice](../README.md) · [C · Palabras nuevas →](c-palabras-nuevas.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/b-quick-reference.md sha256:a150df223f32 -->

Todo lo que puede usar tu código, en unas pocas páginas. La **Toolbox**
(caja de herramientas) del juego muestra la misma lista mientras escribes.

![Los ocho nanobots, Cyan y Amber](../../images/bots-roster.png)

## Los bots

| Bot | Costo | Vida | Lo que hace |
|---|---|---|---|
| **NanoAI** | gratis (empiezas con él) | 20 | El líder. El **único** bot que puede construir. Si lo destruyen, nunca más puedes construir. |
| **NanoCollector** | 20 | 50 | Recolecta AZN de los nodos (hasta 20), lo entrega, y es el único bot que puede **disparar** (alcance 12). |
| **NanoContainer** | 25 | 60 | Lleva hasta 60 de AZN, para cadenas de suministro largas. No puede disparar. |
| **NanoNeedle** | 40 | 150 | Plantada **sobre** un Habitas Point, gana puntos en cada turno. No se puede mover. Guarda hasta 100 de AZN. |
| **NanoExplorer** | 15 | 20 | Un explorador rápido que ve 30 casillas a su alrededor. No puede recolectar, disparar ni construir. |
| **NanoIPCreator** | 30 | 20 | Abre un nuevo punto de inyección donde está parado. Dura 500 turnos. |
| **NanoBlocker** | 20 | 90 | Un obstáculo: frena a los enemigos que pasan. |
| **NanoWall** | 25 | 100 | Bloquea el movimiento **y** los disparos enemigos. Se desmorona después de 50 turnos. |

## Tus dos métodos

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):                              # opcional: una vez, antes del turno 1
        super().__init__()
        self.memoria = 0

    def choose_injection_point(self, map_info):      # opcional: una vez, dónde empiezas
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):    # en cada turno
        ...
```

## Un bot: datos

| Escribes | Obtienes |
|---|---|
| `bot.type` | `"NanoAI"`, `"NanoCollector"`, … |
| `bot.position` | dónde está, `(x, y)` |
| `bot.azn` | el AZN que lleva |
| `bot.hp`, `bot.max_hp` | la vida ahora, y la vida completa |
| `bot.is_alive` | `True` o `False` |
| `bot.id` | su número, distinto para cada bot |

## Un bot: órdenes (una por bot por turno; gana la última)

| Escribes | El bot… |
|---|---|
| `bot.move_to((x, y))` | da un paso hacia esa casilla |
| `bot.stop()` | se queda quieto este turno |
| `bot.say("texto")` | muestra una burbuja (32 letras) |
| `nano_ai.build("NanoNeedle", (x, y))` | construye, en una casilla a **exactamente 1 paso**. Solo el NanoAI. |
| `recolector.collect_from(nodo)` | recolecta 5 de AZN, parado **sobre** el nodo |
| `recolector.transfer_to(punto)` | entrega 5 de AZN, parado **sobre** la aguja (o, en tu zona de inicio, al banco) |
| `recolector.defend((x, y))` | dispara a esa casilla, alcance 12. Solo los recolectores. |
| `ip_creator.open_ip()` | abre aquí un nuevo punto de inyección |
| `bot.self_destruct()` | destruye el bot |

## El mapa: `map_info`

| Escribes | Obtienes |
|---|---|
| `map_info.turn` | en qué turno vamos |
| `map_info.size` | `(ancho, alto)` |
| `map_info.azn_bank` | el AZN que tu equipo puede gastar en construir |
| `map_info.habitas_points` | lista de puntos: `.position`, `.owner_id` (`-1` = libre), `.azn_stored` |
| `map_info.azn_nodes` | lista de nodos de AZN: `.position`, `.quantity`, `.max_quantity` |
| `map_info.visible_enemies` | los enemigos que ves: `enemigo["position"]`, `enemigo["type"]`, `enemigo["hp"]` |
| `map_info.hazards` | las células inmunitarias que ves: `peligro["position"]`, `peligro["hp"]` |
| `map_info.get_cell(x, y)` | esa casilla: `.is_bone`, `.density` (o `None` fuera del mapa) |

**Quién ve qué.** `visible_enemies` y `hazards` solo tienen lo que uno de
tus bots ve en este momento. Lo que ve un bot, lo saben todos tus bots. El
NanoAI ve 5 casillas a su alrededor, un NanoExplorer o un NanoIPCreator
30, y todos los demás bots 2.

**Puntos y nodos escondidos.** Algunos mapas esconden algunos puntos y
nodos. Uno escondido no aparece en `habitas_points` ni en `azn_nodes` hasta
que uno de tus bots estuvo a 5 casillas o menos de él; desde ahí, tu equipo
lo conoce por el resto de la partida.

## Notas para ti (nunca cambian la partida)

| Escribes | Dibuja |
|---|---|
| `self.mark((x, y), "etiqueta", "yellow")` | un anillo en una casilla |
| `self.line(a, b, "green")` | una línea entre dos casillas |

Colores (se escriben en inglés): `team` (tu equipo), `red` (rojo), `green`
(verde), `blue` (azul), `yellow` (amarillo), `white` (blanco), `pink`
(rosado), `cyan` (cian), `amber` (ámbar).

## Puntaje

- Una aguja sin AZN: **5** puntos por turno.
- Una aguja con AZN: **20 + 2 × AZN** puntos por turno (con 100 de AZN: 220).
- Una aguja gasta 1 de AZN cada 10 turnos, así que hay que seguir alimentándola.
- Los nodos de AZN vuelven a crecer de a poco, hasta la cantidad con que empezaron.
- Gana el total más alto después de 1500 turnos. Si pierdes todos tus bots, pierdes.

La referencia completa, con cada detalle, es
[`docs/STRATEGY_API.md`](../../../docs/STRATEGY_API.md) (en inglés).

---

<!-- nav -->
[← A · Chuleta de Python](a-chuleta-de-python.md) · [Índice](../README.md) · [C · Palabras nuevas →](c-palabras-nuevas.md)
<!-- /nav -->
