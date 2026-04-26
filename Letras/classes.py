import pygame as pg
import constantes as cst
import os

pg.init()
pg.mixer.init()
class Botao:
    def __init__(self, mensagem=str, cor=tuple, cor_fundo=tuple, pos=tuple, largura=int, altura=int):
        self.mensagem = mensagem
        self.cor = cor
        self.cor_fundo = cor_fundo
        self.rect = pg.Rect(0, 0, largura, altura)
        self.rect.center = pos

    def desenhar(self, tela):
        pg.draw.rect(tela, self.cor, self.rect, 5, 10)
        mostrar_texto(tela, self.mensagem, self.cor, self.rect.center, 25)

    def mostrar_fundo(self, tela, mouse_pos=tuple):
        if self.rect.collidepoint(mouse_pos):
            pg.draw.rect(tela, self.cor_fundo, self.rect, 0, 10)

def mostrar_imagem():
    pass

def mostrar_texto(tela, mensagem=str, cor=tuple, pos=tuple, tamanho=int):
    fonte = pg.font.Font(pg.font.match_font(cst.FONTE, True), tamanho)
    texto = fonte.render(mensagem, True, cor)
    texto_rect = texto.get_rect()
    texto_rect.center = pos
    tela.blit(texto, texto_rect)

class Botao_letra:
    def __init__(self, letra=str, cor=tuple, cor_fundo=tuple, pos=tuple, largura=int, altura=int):
        self.letra = letra
        self.cor = cor
        self.cor_fundo = cor_fundo
        self.rect = pg.Rect(0, 0, largura, altura)
        self.rect.center = pos

    def desenhar(self, tela):
        pg.draw.rect(tela, self.cor, self.rect, 5, 10)
        mostrar_texto(tela, self.letra, self.cor, self.rect.center, 25)

    def mostrar_fundo(self, tela, mouse_pos=tuple):
        if self.rect.collidepoint(mouse_pos):
            pg.draw.rect(tela, self.cor_fundo, self.rect, 0, 10)

    def redefinir_pos(self, pos):
        self.rect.center = pos

class Botao_imagen:
    def __init__(self, pos=tuple, imagem=str):
        self.image = pg.image.load(imagem).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = pos

def mostrar_imagem(tela, imagem, x, y):
    imagem_rect = imagem.get_rect()
    imagem_rect.center = (x, y)
    tela.blit(imagem, imagem_rect)

def mostrar_texto(tela, mensagem=str, cor=tuple, pos=tuple, tamanho=int):
    fonte = pg.font.Font(pg.font.match_font(cst.FONTE, True), tamanho)
    texto = fonte.render(mensagem, True, cor)
    texto_rect = texto.get_rect()
    texto_rect.center = pos
    tela.blit(texto, texto_rect)

class Vida(pg.sprite.Sprite):
    def __init__(self, pos=tuple):
        super().__init__()

        self.image = pg.image.load(cst.IMAGEM_VIDA)
        self.image = pg.transform.scale(self.image, (50, 50))
        self.rect = self.image.get_rect()
        self.rect.bottomright = pos
