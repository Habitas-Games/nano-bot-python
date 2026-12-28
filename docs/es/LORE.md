<!-- translated-from: docs/LORE.md sha256:7945ac2d853d -->
# Las Pruebas

## Nunca los vas a ver trabajar.

Los bots que estás por programar son más chicos que un glóbulo rojo. Toda
la operación, de la inyección a la extracción, dura más o menos lo que
dura aguantar la respiración. Para cuando una señal de tu mano llegara
hasta ellos, ya habría terminado.

Así que no los manejas.

Escribes la mente que llevan consigo, y después los sueltas.

---

## El paciente

En algún lugar bajo la piel, un tratamiento está fallando.

El compuesto que lo arreglaría, el **AZN**, no se puede inyectar
simplemente en la sangre. Si se entrega a lo loco, se descompone mucho
antes de llegar al tejido que lo necesita. Hay que llevarlo, molécula por
molécula, hasta ciertos **sitios receptores** escondidos en lo profundo del
cuerpo, y mantenerlo ahí con un implante de entrega mientras hace su
trabajo.

Ese es todo el trabajo. Encontrar los sitios. Llevar la medicina. Aguantar.

Una **NanoNeedle** anclada en un sitio receptor empieza a hacer algo desde
el momento en que aterriza, pero una aguja vacía casi no es tratamiento.
Aliméntala, y la dosis que entrega sube mucho. Los mejores protocolos no
solo plantan agujas. Las mantienen alimentadas.

---

## El cuerpo no sabe que lo estás ayudando

Esta es la parte que todos los equipos nuevos subestiman.

El sistema inmunitario no tiene idea de qué eres. Para un glóbulo blanco,
un nanobot es un cuerpo extraño del tamaño de una bacteria, que se mueve
con un propósito por un tejido que juró defender. Hace lo que siempre ha
hecho.

No es maldad. Es el propio cuerpo del paciente, funcionando bien,
tratando de salvar una vida, y tu enjambre está en el camino.

Puedes rodear las patrullas. Puedes dejarlas afuera con muros. Puedes, si
no te queda otra, apuntarle con el emisor de un recolector a una y
derribarla; no vuelven. Cada equipo decide por su cuenta cuánto del tiempo
de tratamiento está dispuesto a gastar peleando contra el paciente que
vino a salvar.

---

## El terreno está vivo

Nada de esto es un nivel diseñado para ti.

El **tejido** cambia. El tejido suelto se cruza rápido; el tejido denso te
frena. El **hueso** no negocia: lo rodeas.

Los **torrentes sanguíneos** van en un solo sentido, y van rápido. Súbete
a uno y cruzarás el cuerpo en una fracción del tiempo. Entra contra la
corriente y te vas a arrepentir. Comprometerse con el flujo es una
decisión de verdad: es el camino más rápido del cuerpo y en él no puedes
darte vuelta.

Y no puedes ver muy lejos. Tus bots solo perciben lo que tienen cerca. En
algún lugar está el enjambre de otro equipo y no vas a saber dónde hasta
que algo tuyo deje de reportarse, a menos que gastes la masa en un
**Explorer** y te compres unos ojos.

---

## Por qué son dos

Solo un protocolo llega a usarse en un paciente de verdad.

Por eso los candidatos se enfrentan cara a cara, en el mismo cuerpo
simulado, sobre el mismo tejido que falla, contra el mismo reloj. Dos
enjambres, un solo conjunto de sitios receptores, una sola reserva de AZN.
El protocolo que mantenga estable más parte del paciente cuando se cierre
la ventana es el que se usa.

Tu rival no es un monstruo. Es el código de otro equipo, escrito por gente
exactamente igual de lista que tú, y quiere los mismos sitios que tú.

---

## La ventana

Tienes **1500 turnos**. Esa es toda la ventana del tratamiento: después de
eso el compuesto se degrada y la operación termina, esté lista o no.

En cada turno, cada uno de tus bots puede hacer exactamente una cosa.
Moverse. Recolectar. Entregar. Construir. Defender. Una.

Y tu código tiene **50 milisegundos** para decidirlo todo. Tampoco es una
regla arbitraria: es lo que el enjambre puede esperar sus órdenes antes de
que pase el momento por el que estaba preguntando. Si tardas más, el turno
simplemente se pierde, y tus bots se quedan parados en el torrente
sanguíneo de alguien sin hacer nada.

---

## Lo que de verdad estás aprendiendo

Esta es la parte que nadie te cuenta al principio.

Debajo del tejido y las patrullas, este es uno de los problemas más
difíciles y más útiles de la informática: **lograr que agentes autónomos
hagan lo correcto cuando tú no estás ahí para decírselo.**

Vas a terminar buscando rutas con costos de movimiento reales, porque la
distancia en línea recta miente. Vas a hacer logística de recursos, porque
un recolector que camina quince turnos de más en cada viaje es una dosis
que nunca llega. Vas a evaluar riesgos, porque expandirse a un segundo
sitio que no puedes defender es como pierden los buenos equipos. Y vas a
hacer todo eso dentro de un límite de tiempo estricto, que es la
restricción bajo la que vive todo sistema robótico de verdad.

Es el mismo tipo de problema que una bodega llena de robots, un equipo de
drones de búsqueda y rescate o, sí, un microenjambre médico de verdad. El
tejido es imaginario. Las habilidades no.

---

## Tu primer enjambre

Empiezas con un bot: el **NanoAI**. Lleva tu código, y es lo único en el
cuerpo que puede construir todo lo demás. Todo lo que llegue a ser tu
enjambre lo construye él, con el AZN que recolectes.

Protégelo. Si cae, tu enjambre se queda con lo que tenía y nunca más puede
construir: un tratamiento al que de a poco se le acaban las manos.

Después decide qué tipo de equipo eres.

Algunos equipos se atrincheran: un sitio, alimentado hasta el tope, con
muros y vigilado, y te desafían a venir a quitárselo. Otros se abren con
ambición, dos sitios, tres recolectores, sumando puntos más rápido de lo
que tú puedes hacerles daño. Otros salen de cacería, y tratan de que
ningún protocolo termine salvo el suyo.

Cada uno de esos estilos les ha ganado a los otros. Ninguno gana siempre.

La ventana está abierta. Escribe algo bueno.

---

*¿Nunca has escrito código? El
[libro](https://github.com/Habitas-Games/nano-bot-python/blob/master/nano-bot-book/es/README.md)
empieza desde cero, y también
[`learn_to_program.html`](../learn_to_program.html). Si no,
[`TUTORIAL.md`](TUTORIAL.md) te lleva de una aguja a una estrategia que
sobrevive a un atacante, en cuatro etapas que puedes ejecutar.
[`STRATEGY_API.md`](STRATEGY_API.md) es la API completa en una página.*
