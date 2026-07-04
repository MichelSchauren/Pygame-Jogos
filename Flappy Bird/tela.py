import pygame as pg
from pygame.locals import *

import constantes as cst
import spr

from sys import exit

# Classe base para todas as telas
class Tela:
    def __init__(self, jogo):
        self.jogo = jogo
        self.largura = self.jogo.largura
        self.altura = self.jogo.altura
        self.tela = self.jogo.tela
        self.criar_sprites()

    def criar_sprites(self):
        self.todas_sprites = pg.sprite.Group()
         # Fundo
        for i in range(int(self.largura//(288*cst.ESCALA)+1)):
            self.todas_sprites.add(spr.Fundo(int(i*286*cst.ESCALA), self.jogo.registro_config['fundo_noturno']))

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

    def eventos_padrao(self, event):
        if event.type == QUIT:
            self.jogo.salvar_registros(cst.CONFIGURACOES, self.jogo.registro_config)
            self.jogo.salvar_registros(cst.REGISTROS_BIRD, self.jogo.registros_birds)
            self.jogo.salvar_registros(cst.REGISTROS_CHECK, self.jogo.registros_checks)
            self.jogo.rodando = False
            pg.quit()
            exit()
        if event.type == VIDEORESIZE:
            self.jogo.largura = pg.display.get_window_size()[0]
            self.jogo.altura = pg.display.get_window_size()[1]
            self.jogo.tela = pg.display.set_mode((self.jogo.largura, self.jogo.altura), pg.RESIZABLE)
            cst.ESCALA = self.jogo.altura/512
            self.jogo.tela_atual.__init__(self.jogo)

    def atualizar(self):
        self.todas_sprites.update()

    def desenhar(self):
        self.tela.fill(cst.PRETO)
        self.todas_sprites.draw(self.tela)

    def criar_fundo_config(self):
        self.fundo_rect = pg.Rect(int(18*cst.ESCALA), int(18*cst.ESCALA), min(int(300*cst.ESCALA), self.largura-10), self.altura-int(36*cst.ESCALA))
        self.fundo_rect.center = (self.largura//2, self.altura//2)
        self.titulo_rect = pg.Rect(self.fundo_rect.x, self.fundo_rect.y, self.fundo_rect.width, int(58*cst.ESCALA))

    def desenhar_fundo_config(self, titulo=str):
        pg.draw.rect(self.tela, cst.COR1, self.fundo_rect, 0, 10)
        pg.draw.rect(self.tela, cst.COR3, self.fundo_rect, 4, 10)
        pg.draw.rect(self.tela, cst.COR3, self.titulo_rect, 0, 10)
        self.mostrar_texto(titulo, cst.BRANCO, self.titulo_rect.centerx, self.titulo_rect.centery, int(24*cst.ESCALA), bold=True, center=True)

    def mostrar_texto(self, mensagem=str, cor=cst.PRETO, x=None, y=None, tam=32, fonte=cst.FONTE, espacamento=10, bold=False, center=False) -> None:
        x = self.largura//2 if x is None else int(x)
        y = self.altura//2 if y is None else int(y)
        font = pg.font.match_font(fonte)
        font = pg.font.Font(font, tam)
        font.set_bold(bold)
        linhas = mensagem.split('\n')
        for i, linha in enumerate(linhas):
            texto = font.render(linha, True, cor)
            texto_rect = texto.get_rect()
            if center:
                texto_rect.center = (x, y + i*(tam+espacamento))
            else:
                texto_rect.topleft = (x, y + i*(tam+espacamento))
            self.tela.blit(texto, texto_rect)

    def mostrar_numeros(self, numeros:int, x:int, y:int, escala=cst.ESCALA) -> None:
        grupo = pg.sprite.Group()
        for i, n in enumerate(str(numeros)):
            grupo.add(spr.Numero((i*25*escala + x, y), n, escala))
        grupo.draw(self.tela)

    def mostrar_imagem(self, caminho, x, y, escala=1, cor_fill=None) -> None:
        imagem = pg.image.load(caminho)
        imagem = pg.transform.scale(imagem, (int(imagem.get_width()*escala), int(imagem.get_height()*escala)))
        if cor_fill: imagem.fill(tuple(cor_fill), special_flags=pg.BLEND_RGBA_MULT)
        imagem_rect = imagem.get_rect()
        imagem_rect.center = (x, y)
        self.tela.blit(imagem, imagem_rect)

    def desenhar_LD(self, x, y):
        if self.jogo.tempoLD > 0:
            self.jogo.tempoLD -= 1
            if not self.jogo.registro_config['mudo']:
                self.mostrar_texto('Ligado', cst.VERDE, x+36, y, 24, bold=True)
            else:
                self.mostrar_texto('Desligado', cst.VERMELHO, x, y, 24, bold=True)

class Mensagem(Tela):
    def criar_sprites(self):
        self.todas_sprites = pg.sprite.Group()
        
    def eventos(self):
        for event in pg.event.get():
            self.eventos_padrao(event)

    def eventos_padrao(self, event):
        super().eventos_padrao(event)

        if event.type == VIDEORESIZE:
            self.__init__(self.jogo)
            self.jogo.tela_atual.desenhar()

        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                self.rodando = False

    def desenhar(self):
        self.todas_sprites.draw(self.tela)

    def rodar(self):
        self.__init__(self.jogo)
        self.rodando = True
        while self.rodando:
            self.eventos()
            self.atualizar()
            self.desenhar()

            pg.display.flip()
            self.jogo.relogio.tick(cst.FPS)
