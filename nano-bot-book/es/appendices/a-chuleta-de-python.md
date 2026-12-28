# Apéndice A · Chuleta de Python
<!-- nav -->
[← 19 · ¿Y ahora qué?](../chapters/19-y-ahora-que.md) · [Índice](../README.md) · [B · Referencia rápida →](b-referencia-rapida.md)
<!-- /nav -->
<!-- translated-from: nano-bot-book/appendices/a-python-cheat-sheet.md sha256:ac19d7b32067 -->

Todo el Python que usa este libro, en unas pocas páginas. El número entre
paréntesis es el capítulo que lo explica.

## Notas y valores

```python
# Un comentario: Python ignora todo lo que va después del #     (1)

42          # un int: un número entero                          (2)
3.5         # un float: un número con decimales
"hola"      # un str (string, texto): texto, entre comillas
True, False # un bool: sí o no                                  (4)
None        # «nada», «todavía no elegido»                      (7)
(16, 3)     # una tupla: unos pocos valores juntos, como una posición (1)
```

## Nombres y cuentas

```python
pasos = 12                  # guarda un valor bajo un nombre: una variable (2)
pasos = pasos + 1           # cámbialo: primero se calcula el lado derecho
total = 3 + 4 * 2           # + - * /   (multiplicar antes de sumar, como en matemáticas)
entero = 17 // 5            # 3: divide, y tira lo que sobra
sobra = 17 % 5              # 2: lo que sobra                          (2)
lejos = abs(-7)             # 7: sin el signo menos                    (6)
x, y = (16, 3)              # desempacar: x es 16, y es 3              (2)
mensaje = f"en {x}, {y}"    # un f-string: {nombre} se cambia por su valor (2)
```

## Preguntas y decisiones

```python
a == b      a != b          # ¿igual? ¿distinto?                       (4)
a < b       a <= b          # ¿menor? ¿menor o igual?
a > b       a >= b          # ¿mayor? ¿mayor o igual?
cosa is None                # ¿es nada?                                (7)
cosa is not None
x in una_lista              # ¿x está en algún lugar de la lista?      (11)
x not in una_lista

if pasos == 1 and banco >= 40:  # las dos tienen que ser True          (6)
    ...
elif pasos > 1 or perdido:      # al menos una tiene que ser True
    ...
else:                           # ninguna de las anteriores
    ...
if not listo:                   # cambia True por False y al revés
    ...
```

## Listas

```python
paradas = [(3, 3), (9, 3), (9, 7)]      # una lista, entre corchetes   (5)
paradas[0]                              # el primer elemento: (3, 3)
paradas[-1]                             # el último elemento
len(paradas)                            # cuántos: 3
paradas.append((3, 7))                  # agrega uno al final          (8)
min(numeros), max(numeros), sum(numeros)  # el menor, el mayor, el total (18)

# Una comprensión de lista: una lista nueva a partir de otra           (10)
recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]
```

## Diccionarios

```python
trabajos = {}                           # vacío, entre llaves          (10)
trabajos[7] = "recolectando"            # guarda un valor bajo una clave
trabajos[7]                             # léelo (se rompe si la clave no está)
trabajos.get(7, "recolectando")         # léelo, o un valor por defecto si no está
enemigo["position"]                     # los diccionarios del juego funcionan igual (12)
```

## Ciclos

```python
for bot in my_bots:                     # una vez por cada elemento    (7)
    bot.say("hola")

for y in range(3, 22, 9):               # 3, 12, 21: inicio, para antes del fin, salto (13)
    print(y)

for sitio in sitios:
    if sitio.owner_id != -1:
        continue                        # salta al siguiente elemento  (15)
    ...
```

## Funciones

```python
def distancia(a, b):                    # def, un nombre, los parámetros (8)
    """Pasos entre dos casillas."""     # un docstring: lo que hace
    return abs(a[0] - b[0]) + abs(a[1] - b[1])   # devuelve la respuesta

pasos = distancia((1, 2), (4, 6))       # llámala: pasos es 7
```

`return` termina la función en ese mismo momento, incluso dentro de un
ciclo. Un `return` solo devuelve `None`; en `what_to_do_next` significa
«eso es todo por este turno» (9).

## Clases y objetos

```python
class Cargador:                         # un plano                     (19)
    def __init__(self, nodo):           # se ejecuta una vez, cuando se crea uno
        self.nodo = nodo                # self.: lo que recuerda ESTE
        self.viajes = 0

    def actuar(self, recolector):       # un método: self va primero
        recolector.move_to(self.nodo)

cerebro = Cargador((3, 10))             # crea un objeto
cerebro.actuar(recolector)              # llama a su método
```

Tu estrategia también es una clase: `class MyStrategy(NanoStrategy):`, con
`__init__` (3) y `what_to_do_next`, y tus propios métodos (15), que se
llaman con `self.mover_constructor(...)`.

## Ver lo que hace tu código

```python
print(f"turno {map_info.turn}: banco {map_info.azn_bank}")  # debajo de print() (16)
bot.say("recolectando")                                     # una burbuja    (1)
self.mark((9, 3), "siguiente", "yellow")                    # un anillo      (7)
self.line(a, b, "cyan")                                     # una línea      (3)
```

Los colores (`"yellow"`, `"cyan"`, `"red"`, `"green"`, `"white"`…) se
escriben en inglés, porque el juego los entiende así.

## Cuando Python se queja

| Error | Casi siempre significa | Capítulo |
|---|---|---|
| `SyntaxError` | falta un `:`, un paréntesis o una comilla; un `=` donde querías `==` | 1, 4 |
| `IndentationError` | los espacios al principio de la línea no están alineados | 4 |
| `NameError` | un nombre que no existe: un error de escritura, o nunca se guardó | 2 |
| `UnboundLocalError` | un nombre que se usa antes de recibir un valor en este método; guárdalo en `self` | 3 |
| `TypeError` | un tipo de valor equivocado, o una llamada con la cantidad equivocada de valores | 1, 8, 15 |
| `AttributeError` | pediste `.algo` que esa cosa no tiene, o usaste un punto en un diccionario | 11, 12 |
| `IndexError` | no hay ningún elemento en ese lugar de la lista | 5 |
| `KeyError` | no hay nada guardado bajo esa clave en el diccionario | 10, 13 |
| `ZeroDivisionError` | dividiste por cero | |

El reporte del error debajo de tu código nombra el error, muestra la
línea, da una pista en palabras simples (en inglés) y muestra tus variables
en ese momento. Léelo antes de cambiar nada.

---

<!-- nav -->
[← 19 · ¿Y ahora qué?](../chapters/19-y-ahora-que.md) · [Índice](../README.md) · [B · Referencia rápida →](b-referencia-rapida.md)
<!-- /nav -->
