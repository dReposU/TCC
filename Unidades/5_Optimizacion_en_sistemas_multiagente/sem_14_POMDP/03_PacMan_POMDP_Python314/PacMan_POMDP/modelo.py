"""Estado oculto, movimiento y filtro de Bayes. Sin dependencias gráficas."""
from collections import deque
from random import Random

MAPA = (
    "#############",
    "#P....#....F#",
    "#.###.#.###.#",
    "#...#...#...#",
    "###.#.#.#.#.#",
    "#F..#.#...#.#",
    "#.#...###.#.#",
    "#...#.....#F#",
    "#############",
)
DIRECCIONES = ((0, -1), (1, 0), (0, 1), (-1, 0))
FIABILIDAD = 0.85
RADIO = 3
LIMITE = 60


def normalizar(pesos):
    total = sum(pesos.values())
    if total <= 0:
        raise ValueError("La evidencia debe ser compatible con al menos un estado")
    return {pos: peso / total for pos, peso in pesos.items()}


def distancias(origen, vecinos):
    distancia = {origen: 0}
    cola = deque([origen])
    while cola:
        pos = cola.popleft()
        for vecina in vecinos[pos]:
            if vecina not in distancia:
                distancia[vecina] = distancia[pos] + 1
                cola.append(vecina)
    return distancia


class Partida:
    def __init__(self, semilla=None):
        self.azar = Random(semilla)
        suelo = {}
        for y, fila in enumerate(MAPA):
            for x, simbolo in enumerate(fila):
                if simbolo != "#":
                    suelo[x, y] = simbolo
        self.jugador = next(pos for pos in suelo if suelo[pos] == "P")
        self.frutas = {pos for pos in suelo if suelo[pos] == "F"}
        self.vecinos = {
            (x, y): [(x + dx, y + dy) for dx, dy in DIRECCIONES
                     if (x + dx, y + dy) in suelo]
            for x, y in suelo
        }
        self.dist = {pos: distancias(pos, self.vecinos) for pos in suelo}
        candidatas = [pos for pos in suelo if self.dist[self.jugador][pos] >= 4]
        self.fantasma = self.azar.choice(candidatas)
        self.creencia = normalizar({p: float(p in candidatas) for p in suelo})
        self.prediccion = self.creencia.copy()
        self.turno = 0
        self.puntos = 0
        self.fin = ""
        self.lectura = "Sin lectura"
        self.mensaje = "Recoge las tres cerezas en un máximo de 60 turnos."

    def cerca(self, pos):
        return self.dist[self.jugador][pos] <= RADIO

    def avanzar_creencia(self):
        # El jugador sobrevivió al entrar. El fantasma no estaba en esa celda.
        anterior = self.creencia.copy()
        anterior[self.jugador] = 0.0
        predicha = dict.fromkeys(anterior, 0.0)
        for origen, masa in anterior.items():
            opciones = self.vecinos[origen]
            for destino in opciones:
                predicha[destino] += masa / len(opciones)
        # También sobrevivió al movimiento del fantasma.
        predicha[self.jugador] = 0.0
        self.prediccion = normalizar(predicha)
        self.creencia = self.prediccion.copy()

    def escanear(self):
        real = self.cerca(self.fantasma)
        lectura = real if self.azar.random() < FIABILIDAD else not real
        self.lectura = "CERCA" if lectura else "LEJOS"
        pesos = {}
        for pos, prob in self.prediccion.items():
            verosimilitud = FIABILIDAD if self.cerca(pos) == lectura else 1 - FIABILIDAD
            pesos[pos] = prob * verosimilitud
        self.creencia = normalizar(pesos)
        self.mensaje = "Radar activo. Compara las dos capas con Tab."

    def captura(self):
        self.fin = "¡Te encontró el fantasma!"
        self.mensaje = "Pulsa R para volver a jugar."
        self.puntos -= 20
        self.creencia = {pos: float(pos == self.fantasma) for pos in self.vecinos}
        self.prediccion = self.creencia.copy()

    def actuar(self, direccion=None):
        """Una dirección mueve al jugador. None activa el radar."""
        if self.fin:
            return
        if direccion is not None:
            dx, dy = direccion
            destino = (self.jugador[0] + dx, self.jugador[1] + dy)
            if destino not in self.vecinos[self.jugador]:
                self.mensaje = "Hay una pared. El turno sigue disponible."
                return
            self.jugador = destino
        self.turno += 1
        self.puntos -= 1
        self.lectura = "Sin lectura"
        if self.jugador == self.fantasma:
            self.captura()
            return
        self.fantasma = self.azar.choice(self.vecinos[self.fantasma])
        if self.jugador == self.fantasma:
            self.captura()
            return
        self.avanzar_creencia()
        self.mensaje = "El fantasma avanzó una casilla."
        if direccion is None:
            self.escanear()
        if self.jugador in self.frutas:
            self.frutas.remove(self.jugador)
            self.puntos += 10
            self.mensaje = "¡Cereza recogida! +10 puntos."
        if not self.frutas:
            self.fin = "¡Laberinto completado!"
        elif self.turno >= LIMITE:
            self.fin = "Se acabaron los turnos"
        if self.fin:
            self.mensaje = "Pulsa R para volver a jugar."
