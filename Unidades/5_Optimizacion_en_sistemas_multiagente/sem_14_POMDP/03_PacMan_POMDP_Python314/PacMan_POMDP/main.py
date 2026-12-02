"""Pac-Man en la niebla. Ejecuta: python main.py"""
import argparse
import math

import pygame

from modelo import LIMITE, MAPA, RADIO, Partida

ANCHO, ALTO = 936, 524
CELDA = 42
ORIGEN = (24, 85)
FONDO = (12, 16, 30)
TINTA = (236, 242, 255)
SUAVE = (173, 187, 214)
MENTA = (101, 235, 203)
ORO = (255, 209, 74)
ROSA = (255, 101, 132)
TECLAS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def color_mapa(p):
    # Escala absoluta. A partir de 10 % se usa la intensidad máxima.
    factor = min(1.0, p / 0.1)
    return tuple(round(a + (b - a) * factor)
                 for a, b in zip((22, 32, 51), (187, 68, 125)))


def cereza(lienzo, x, y):
    pygame.draw.lines(lienzo, MENTA, False, [(x-4,y), (x+1,y-8), (x+5,y)], 2)
    for dx in (-4, 4):
        pygame.draw.circle(lienzo, ROSA, (x+dx, y+3), 5)


def personaje(lienzo, x, y, rumbo):
    pygame.draw.circle(lienzo, ORO, (x, y), 15)
    angulo = math.atan2(rumbo[1], rumbo[0])
    boca = 0.35 + 0.13 * math.sin(pygame.time.get_ticks() / 100)
    bordes = [(x + round(17 * math.cos(angulo + delta)),
               y + round(17 * math.sin(angulo + delta))) for delta in (-boca, boca)]
    pygame.draw.polygon(lienzo, FONDO, [(x,y), *bordes])


def fantasma(lienzo, x, y):
    pygame.draw.circle(lienzo, ROSA, (x,y-3), 12)
    pygame.draw.polygon(lienzo, ROSA, [(x-12,y-3), (x+12,y-3), (x+12,y+12),
                        (x+6,y+8), (x,y+13), (x-6,y+8), (x-12,y+12)])
    for dx in (-4, 4):
        pygame.draw.circle(lienzo, TINTA, (x+dx,y-4), 3)
        pygame.draw.circle(lienzo, FONDO, (x+dx+1,y-4), 1)


def dibujar(pantalla, fuentes, juego, rumbo, previo, revelar):
    def texto(frase, xy, tam=22, color=TINTA):
        pantalla.blit(fuentes[tam].render(frase, True, color), xy)

    pantalla.fill(FONDO)
    texto("Pac-Man en la niebla", (24, 15), 40)
    texto(f"Recoge las tres cerezas. El radar detecta hasta {RADIO} pasos de pasillo.",
          (25, 55), 22, SUAVE)
    mapa = juego.prediccion if previo else juego.creencia
    for y, fila in enumerate(MAPA):
        for x, simbolo in enumerate(fila):
            rect = pygame.Rect(ORIGEN[0]+x*CELDA, ORIGEN[1]+y*CELDA, CELDA, CELDA)
            centro = rect.center
            if simbolo == "#":
                pygame.draw.rect(pantalla, (32,53,87), rect.inflate(-2,-2), border_radius=7)
                pygame.draw.rect(pantalla, (62,91,147), rect.inflate(-2,-2), 1, border_radius=7)
                continue
            pygame.draw.rect(pantalla, color_mapa(mapa[x,y]), rect.inflate(-1,-1))
            if (x,y) in juego.frutas:
                cereza(pantalla, *centro)
            if (x,y) == juego.jugador:
                personaje(pantalla, *centro, rumbo)
            if (x,y) == juego.fantasma and (revelar or juego.fin):
                fantasma(pantalla, *centro)
    columna = 592
    texto(f"Turno {juego.turno}/{LIMITE}     Puntos {juego.puntos}", (columna, 90), 25)
    texto(f"Cerezas recogidas   {3-len(juego.frutas)} / 3", (columna, 125))
    texto("LECTURA DEL TURNO", (columna, 170), 20, SUAVE)
    texto(juego.lectura, (columna, 193), 30, MENTA)
    texto("MAPA DE PROBABILIDAD", (columna, 243), 20, SUAVE)
    etiqueta = "Predicción previa al radar" if previo else "Creencia actual"
    texto(etiqueta, (columna, 266), 25)
    for i in range(150):
        pygame.draw.line(pantalla, color_mapa(0.10*i/149),
                         (columna+i,302), (columna+i,312))
    texto("0 %", (columna, 317), 20, SUAVE)
    texto("10 % o más", (columna+95, 317), 20, SUAVE)
    riesgo = sum(p for pos,p in mapa.items() if juego.cerca(pos))
    texto(f"Prob. de estar cerca: {riesgo:.1%}", (columna, 347))
    texto("Flechas / WASD   Mover", (columna, 399), 21)
    texto("Espacio   Radar      Tab   Capa", (columna, 423), 21)
    texto("V   Revelar      R   Reiniciar", (columna, 447), 21)
    texto(juego.fin or juego.mensaje, (24, 479), 24, MENTA)
    if juego.fin:
        texto("R   Volver a jugar", (columna, 482), 22, MENTA)
    elif revelar:
        texto("Vista docente activa", (columna, 482), 22, ORO)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, help="Reproduce la misma secuencia al reiniciar")
    args = parser.parse_args()
    pygame.display.init()
    pygame.font.init()
    try:
        try:
            pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED)
        except pygame.error:
            pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Pac-Man en la niebla | POMDP")
        fuentes = {n: pygame.font.Font(None, n) for n in (20,21,22,24,25,30,40)}
        reloj = pygame.time.Clock()
        juego = Partida(args.semilla)
        rumbo = (1,0)
        previo = revelar = False
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return
                if evento.type != pygame.KEYDOWN:
                    continue
                tecla = evento.key
                if tecla == pygame.K_ESCAPE:
                    return
                if tecla == pygame.K_r:
                    juego = Partida(args.semilla)
                    rumbo = (1,0)
                    previo = revelar = False
                elif tecla == pygame.K_v:
                    revelar = not revelar
                elif tecla == pygame.K_TAB:
                    previo = not previo
                elif not juego.fin and tecla in TECLAS:
                    rumbo = TECLAS[tecla]
                    juego.actuar(rumbo)
                    previo = False
                elif not juego.fin and tecla == pygame.K_SPACE:
                    juego.actuar()
                    previo = False
            dibujar(pantalla, fuentes, juego, rumbo, previo, revelar)
            pygame.display.flip()
            reloj.tick(30)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
