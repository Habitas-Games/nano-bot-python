"""Capítulo 18 · El cuerpo vivo · Ejemplo 3 de 4

Playground: book_starved_marrow
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch18/a_la_medida_del_mapa.py
Windows: run --book nano-bot-book/es/code/ch18/a_la_medida_del_mapa.py

Qué pasa: desde_donde_estoy.py, más un plan hecho en el turno 1. Si el
nodo más chico no alcanza a llenar un recolector, un recolector que
espera 20 esperaría a que el nodo vuelva a crecer. Así que lleva menos.
"""
from nanobot.api.nano_strategy import NanoStrategy



def buscar(my_bots, tipo):
    """El primer bot vivo de este tipo, o None si no hay ninguno."""
    for bot in my_bots:
        if bot.type == tipo and bot.is_alive:
            return bot
    return None


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def casilla_libre_junto_a(bot, map_info):
    """Una casilla junto al bot donde se puede construir algo, o None.
    Se salta el hueso y los Habitas Points (esos son para las agujas)."""
    x, y = bot.position
    puntos = [sitio.position for sitio in map_info.habitas_points]
    for casilla in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(casilla[0], casilla[1])
        if info is not None and not info.is_bone and casilla not in puntos:
            return casilla
    return None


COSTO_AGUJA = 40
COSTO_RECOLECTOR = 20
RECOLECTORES_POR_AGUJA = 2
MAX_AGUJAS = 2
LLENO = 20                               # entrega cuando lleva esto
MINIMO_DEL_NODO = 5                      # sáltate los nodos que tengan menos que esto


# ---------------------------------------------------------- ayudantes pequeños

def mas_cercano(aqui, lugares):
    """El lugar (una posición) más cercano a aqui, o None si no hay ninguno."""
    mejor = None
    for lugar in lugares:
        if mejor is None or distancia(aqui, lugar) < distancia(aqui, mejor):
            mejor = lugar
    return mejor


def plantar_aguja(constructor, punto):
    """Camina hasta el lado del punto y planta una aguja encima."""
    if distancia(constructor.position, punto) == 1:
        constructor.build("NanoNeedle", punto)
    else:
        constructor.move_to(punto)


def hacer_trabajo(recolector, trabajo, nodo, aguja, lleno):
    """El recolector del capítulo 9, para un recolector y un turno. Devuelve su trabajo."""
    if trabajo == "recolectando" and recolector.azn >= lleno:
        trabajo = "entregando"
    elif trabajo == "entregando" and recolector.azn == 0:
        trabajo = "recolectando"

    if trabajo == "recolectando":
        if recolector.position == nodo:
            recolector.collect_from(nodo)
        else:
            recolector.move_to(nodo)
    else:
        if recolector.position == aguja:
            recolector.transfer_to(aguja)
        else:
            recolector.move_to(aguja)
    return trabajo


# ---------------------------------------------------------- la estrategia

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.trabajos = {}               # id del recolector -> su trabajo
        self.destino = None              # el punto hacia donde va el NanoAI
        self.turnos_recolectando = 0     # turnos que un recolector pasó sobre un nodo, recolectando
        self.lleno = LLENO               # cuánto llevar: se planea en el turno 1

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        agujas = [bot.position for bot in my_bots if bot.type == "NanoNeedle"]
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if map_info.turn == 1:
            print(f"las agujas gastan 1 de AZN cada {map_info.dose_every} turnos")
            print(f"los nodos recuperan 1 de AZN cada {map_info.regrow_every} turnos")
            el_menor = min([nodo.max_quantity for nodo in map_info.azn_nodes])
            if el_menor < self.lleno:
                self.lleno = el_menor
            print(f"el nodo más chico tiene {el_menor}, así que los recolectores llevan {self.lleno}")
        if nano_ai is not None:
            self.mover_constructor(nano_ai, agujas, recolectores, map_info)
            nano_ai.say(f"turnos recolectando: {self.turnos_recolectando}")
        self.mover_recolectores(recolectores, agujas, map_info)

    # ------------------------------------------------- pieza 1: el constructor

    def mover_constructor(self, nano_ai, agujas, recolectores, map_info):
        libres = [sitio.position for sitio in map_info.habitas_points if sitio.owner_id == -1]
        if self.destino not in libres:                   # ¿ya no está libre el punto elegido? elige otra vez
            self.destino = mas_cercano(nano_ai.position, libres)

        quiere_aguja = len(agujas) == 0 or (
            len(recolectores) >= RECOLECTORES_POR_AGUJA * len(agujas) and len(agujas) < MAX_AGUJAS)

        if quiere_aguja:
            if self.destino is not None and map_info.azn_bank >= COSTO_AGUJA:
                plantar_aguja(nano_ai, self.destino)
                nano_ai.say("plantando")
            else:
                nano_ai.stop()
            return

        if map_info.azn_bank >= COSTO_RECOLECTOR:
            lugar = casilla_libre_junto_a(nano_ai, map_info)
            if lugar is not None:
                nano_ai.build("NanoCollector", lugar)
                nano_ai.say("construyendo un recolector")
                return
        nano_ai.stop()

    # ------------------------------------------------- pieza 2: los recolectores

    def mover_recolectores(self, recolectores, agujas, map_info):
        if len(agujas) == 0:
            return
        # Solo los nodos que valen el viaje. (El capítulo 16 cuenta la historia de esta línea.)
        nodos = [nodo.position for nodo in map_info.azn_nodes if nodo.quantity >= MINIMO_DEL_NODO]
        numero = 0
        for recolector in recolectores:
            aguja = agujas[numero % len(agujas)]           # repártelas
            nodo = mas_cercano(recolector.position, nodos)  # desde donde estoy, ahora
            numero = numero + 1
            if nodo is None:
                recolector.stop()
                continue
            trabajo = self.trabajos.get(recolector.id, "recolectando")
            if trabajo == "recolectando" and recolector.position == nodo:
                self.turnos_recolectando = self.turnos_recolectando + 1
            trabajo = hacer_trabajo(recolector, trabajo, nodo, aguja, self.lleno)
            self.trabajos[recolector.id] = trabajo
            recolector.say(trabajo)
