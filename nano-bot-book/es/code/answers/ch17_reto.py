"""Capítulo 17 · ¿Es mejor? Demuéstralo. · Respuesta del reto

Playground: 11_final_exam
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch17_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch17_reto.py

Qué pasa: defender.py más un vigía. Tras la primera aguja y sus dos
recolectores, el NanoAI construye un NanoExplorer, que se para a mitad
de camino entre nuestra primera aguja y el centro del mapa, y mira.
Ahora los recolectores ven a quién dispararle.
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
COSTO_EXPLORADOR = 15
RECOLECTORES_POR_AGUJA = 2
MAX_AGUJAS = 2
LLENO = 20                               # entrega cuando lleva esto
ALCANCE = 12                             # hasta dónde dispara un recolector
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


def hacer_trabajo(recolector, trabajo, nodo, aguja):
    """El recolector del capítulo 9, para un recolector y un turno. Devuelve su trabajo."""
    if trabajo == "recolectando" and recolector.azn >= LLENO:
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


def enemigo_mas_debil(enemigos):
    """El enemigo con menos vida, o None si no hay ninguno."""
    mejor = None
    for enemigo in enemigos:
        if mejor is None or enemigo["hp"] < mejor["hp"]:
            mejor = enemigo
    return mejor


# ---------------------------------------------------------- la estrategia

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.trabajos = {}               # id del recolector -> su trabajo
        self.destino = None              # el punto hacia donde va el NanoAI
        self.casa = None                 # nuestra primera aguja

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        agujas = [bot.position for bot in my_bots if bot.type == "NanoNeedle"]
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        explorador = buscar(my_bots, "NanoExplorer")
        if self.casa is None and len(agujas) > 0:
            self.casa = agujas[0]
        if explorador is not None and self.casa is not None:
            self.mover_vigia(explorador, map_info)
        if nano_ai is not None:
            self.mover_constructor(nano_ai, agujas, recolectores, explorador, map_info)
        self.mover_recolectores(recolectores, agujas, map_info)

    # ------------------------------------------------- pieza 1: el constructor

    def mover_vigia(self, explorador, map_info):
        """Párate entre nuestra primera aguja y el centro del mapa, y mira."""
        ancho, alto = map_info.size
        centro = (ancho // 2, alto // 2)
        lugar = ((self.casa[0] + centro[0]) // 2, (self.casa[1] + centro[1]) // 2)
        explorador.move_to(lugar)
        explorador.say("vigilando")

    def mover_constructor(self, nano_ai, agujas, recolectores, explorador, map_info):
        libres = [sitio.position for sitio in map_info.habitas_points if sitio.owner_id == -1]
        if self.destino not in libres:                   # ¿ya no está libre el punto elegido? elige otra vez
            self.destino = mas_cercano(nano_ai.position, libres)

        quiere_aguja = len(agujas) == 0 or (
            len(recolectores) >= RECOLECTORES_POR_AGUJA * len(agujas) and len(agujas) < MAX_AGUJAS)

        if explorador is None and len(recolectores) >= RECOLECTORES_POR_AGUJA and len(agujas) >= 1:
            if map_info.azn_bank >= COSTO_EXPLORADOR:
                lugar = casilla_libre_junto_a(nano_ai, map_info)
                if lugar is not None:
                    nano_ai.build("NanoExplorer", lugar)
                    nano_ai.say("construyendo un vigía")
                    return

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
            a_tiro = [e for e in map_info.visible_enemies
                      if True and distancia(recolector.position, e["position"]) <= ALCANCE]
            blanco = enemigo_mas_debil(a_tiro)
            if blanco is not None:                         # primero el peligro (capítulo 12)
                recolector.defend(blanco["position"])
                recolector.say("defendiendo")
                numero = numero + 1
                continue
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
