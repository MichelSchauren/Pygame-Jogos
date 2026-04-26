import pygame as pg
from pygame.locals import *
import constantes as const
import random

class Peca:
    def __init__(self, pos=tuple, cordenadas=list):
        self.cor = random.choice([const.VERMELHO, const.VERDE, const.AZUL, const.AMARELO, const.LARANJA])
        self.tam_bloco = 40
        self.x = pos[0]
        self.y = pos[1]
        self.cordenadas = cordenadas
        self.estado = random.randint(0, len(cordenadas)-1)
        self.peca = cordenadas[self.estado]
        self.colisores = []
        self.blocos = []
        self.direcao = None

        for f, fileira in enumerate(self.peca):
            for b, bloco in enumerate(fileira):
                if bloco == '1':
                    bloco_rect = pg.Rect(b*40 + self.x, f*40 + self.y, self.tam_bloco, self.tam_bloco)
                    self.blocos.append(bloco_rect)
                    self.colisores.append({'esquerdo': (bloco_rect.left - 1, bloco_rect.centery),
                                           'direito': (bloco_rect.right + 1, bloco_rect.centery),
                                           'cima': (bloco_rect.centerx, bloco_rect.top - 1),
                                           'baixo': (bloco_rect.centerx, bloco_rect.bottom + 1)})

    def update(self, blocos_parados):
        # Gravidade da peça
        if self.blocos[-1].y + self.tam_bloco < const.ALTURA and not self.verificar_colisoes('baixo', blocos_parados):
            self.y += 40
            for bloco in self.blocos:
                bloco.y += 40
        self.atualizar_colisores()
            
        # Movimentação da peça
        if self.direcao is not None:
            self.mover_peca(self.direcao, blocos_parados)
        # Atualizar a posição dos colisores
        self.atualizar_colisores()

    def mover_peca(self, key, blocos_parados):
        # Mover para a direita
        if (key == K_RIGHT or key == K_d) and not self.verificar_colisoes('direito', blocos_parados):
            self.x += 40
            for bloco in self.blocos:
                bloco.x += 40
        # Mover para esquerda
        elif (key == K_LEFT or key == K_a) and not self.verificar_colisoes('esquerdo', blocos_parados):
            self.x -= 40
            for bloco in self.blocos:
                bloco.x -= 40

    def verificar_colisoes(self, lado, blocos_parados):
        # Verificar se é possivel se mover
        for colisor in self.colisores:
            if colisor.get(lado)[0] >= const.LARGURA_MALHA and lado == 'direito':
                return True
            elif colisor.get(lado)[0] <= 0 and lado == 'esquerdo':
                return True
            for bloco in blocos_parados:
                if bloco.collidepoint(colisor.get(lado)):
                    return True
        return False

    def atualizar_colisores(self):
        self.colisores.clear()
        for bloco in self.blocos:
            self.colisores.append({'esquerdo': (bloco.left - 1, bloco.centery),
                                    'direito': (bloco.right + 1, bloco.centery),
                                    'cima': (bloco.centerx, bloco.top - 1),
                                    'baixo': (bloco.centerx, bloco.bottom + 1)})
            
    def girar_peca(self, blocos_parados):
        # Mudar o estado da peça
        novo_estado = (self.estado + 1) % len(self.cordenadas)
        nova_peca = self.cordenadas[novo_estado]
        nova_colisores = []
        nova_blocos = []
        _x = min(max(self.x, 0), const.LARGURA_MALHA - len(nova_peca[0])*40)
        _y = min(max(self.y, 0), const.ALTURA - len(nova_peca)*40)
        for f, fileira in enumerate(nova_peca):
            for b, bloco in enumerate(fileira):
                if bloco == '1':
                    bloco_rect = pg.Rect(b*40 + _x, f*40 + _y, self.tam_bloco, self.tam_bloco)
                    nova_blocos.append(bloco_rect)
                    nova_colisores.append({'esquerdo': (bloco_rect.left - 1, bloco_rect.centery),
                                           'direito': (bloco_rect.right + 1, bloco_rect.centery),
                                           'cima': (bloco_rect.centerx, bloco_rect.top - 1),
                                           'baixo': (bloco_rect.centerx, bloco_rect.bottom + 1)})
        # Verificar se é possivel mudar o estado
        for colisor in nova_colisores:
            for bloco in blocos_parados:
                if bloco.collidepoint(colisor.get('direito')) or bloco.collidepoint(colisor.get('esquerdo')) or bloco.collidepoint(colisor.get('cima')) or bloco.collidepoint(colisor.get('baixo')):
                    return
        self.estado = novo_estado
        self.peca = nova_peca
        self.colisores = nova_colisores
        self.blocos = nova_blocos
        self.x = _x; self.y = _y

    def desenhar(self, surface):
        for bloco in self.blocos:
            pg.draw.rect(surface, self.cor, bloco, 5)
        for colisor in self.colisores:
            for lado in colisor:
                pg.draw.circle(surface, (255, 0, 255), colisor.get(lado), 1)

class Rect_malha:
    def __init__(self, x, y):
        self.rect = pg.Rect(x*40, y*40, 40, 40)
        self.bloco = None
        self.cor_bloco = None

    def desenhar(self, tela):
        pg.draw.rect(tela, const.PRETO, self.rect, 1)

        if self.bloco is not None:
            pg.draw.rect(tela, self.cor_bloco, self.rect, 5)