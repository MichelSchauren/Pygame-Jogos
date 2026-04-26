import pygame as pg
from pygame.locals import *

import constantes as cst
import spr
from modo_livre import Livre

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from _Modulos import ecras

pg.init()

class Logica(ecras.Jogo):
    def __init__(self, titulo: str, largura: int, altura: int, escala=1, fps=15, fonte="consolas") -> None:
        super().__init__(titulo, largura, altura, escala, fps, fonte)
        self.fundo = cst.FUNDO

        self.registros["secões"] = self.carregar_registro(cst.SECOES_PORTAS)
        
        self.ecras = {
            "menu": Menu(self),
            "tuturial": Tuturial(self),
            "livre": Livre(self)
        }
        self.ecra_atual = self.ecras["menu"]

class Menu(ecras.Ecra):
    def criar_sprites(self) -> None:
        super().criar_sprites()

        self.banner = pg.image.load(cst.BANNER)
        self.banner = pg.transform.scale(self.banner, (self.tela.get_width(), self.tela.get_height()))
        self.b_tuturial = spr.Botao_menu("Tuturial", self.jogo.largura//4 +40, self.jogo.altura//4*3 +40)
        self.b_livre = spr.Botao_menu("Livre", self.jogo.largura//4*3 -40, self.jogo.altura//4*3 +40)

    def eventos(self) -> None:
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.jogo.mudar_ecra("menu")

    def atualizar(self) -> None:
        super().atualizar()
        pos_mouse = pg.mouse.get_pos()
        precionado = pg.mouse.get_pressed()
        
        self.b_tuturial.atualizar(self.jogo, pos_mouse, precionado)
        self.b_livre.atualizar(self.jogo, pos_mouse, precionado)

    def desenhar(self) -> None:
        super().desenhar()

        self.tela.blit(self.banner, self.banner.get_rect())
        self.b_tuturial.desenhar(self)
        self.b_livre.desenhar(self)
        self.mostrar_texto(cst.VERSAO, self.largura -80, self.altura -20, cst.BRANCO, 18, 'consolas', center=True)

class Tuturial(ecras.Ecra):
    def __init__(self, jogo) -> None:
        super().__init__(jogo)

        self.px = 0
        self.py = 0
        self.pos_mouse = pg.mouse.get_pos()

    def criar_sprites(self):
        super().criar_sprites()
        self.portas = pg.sprite.Group()

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.jogo.mudar_ecra("menu")

    def atualizar(self):
        super().atualizar()

        # Movimentar a tela
        pos_mouse_atual = pg.mouse.get_pos()
        precionado = pg.mouse.get_pressed()
        if precionado[1]:
            self.px += pos_mouse_atual[0] - self.pos_mouse[0]
            self.py += pos_mouse_atual[0] - self.pos_mouse[0]
        self.pos_mouse = pos_mouse_atual

if __name__ == '__main__':
    jogo = Logica("Lógica", 1024, 640, 1, 10, "gabriela")
    jogo.loop()
    pg.quit()

# Atualizações
# - Criar novas seções
# - Interface para estilizar a porta à ser salva
# - Adição do modo Tuturial ...
# - CTRL Z
# - Forma de apagar as portas e seções
# - Zoom
# - Abrir e fechar o section

# BUGS
# Erro ao gerar novas portas que utilizaram outras portas além da Básicas
