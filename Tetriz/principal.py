import pygame as pg
from pygame.locals import *
from sys import exit
import constantes as const
import classes
import random

class Jogo:
    def __init__(self):
        pg.init()
        self.tela = pg.display.set_mode((const.LARGURA, const.ALTURA))
        self.titulo = pg.display.set_caption(const.TITULO)
        self.fonte = pg.font.match_font(const.FONTE)

    def novo_jogo(self):
        # Pontuacao
        self.pontuacao = 0
        # Malha rects
        self.fileiras = []
        for f in range(const.ALTURA//40):
            fileira = []
            for i in range(const.LARGURA_MALHA//40):
                fileira.append(classes.Rect_malha(i, f))
            self.fileiras.append(fileira)
        # Peças
        self.blocos_parados = []
        self.peca_atual = classes.Peca((160, 0), const.PECAS[random.randint(0, len(const.PECAS)-1)])
        self.proxima_peca = classes.Peca((const.LARGURA_MALHA + 30, 120), const.PECAS[random.randint(0, len(const.PECAS)-1)])

        self.rodar_jogo()

    def rodar_jogo(self):
        self.rodando_jogo = True
        while self.rodando_jogo:
            pg.time.Clock().tick(const.FPS)
            self.eventos()
            self.atualizar()
            self.desenhar()

    def eventos(self):
        for event in pg.event.get():
            if event.type == QUIT:
                exit()
            # Mover peça_atual
            if event.type == KEYDOWN:
                self.peca_atual.direcao = event.key
                if (event.key == K_SPACE or event.key == K_UP or event.key == K_w):
                    self.peca_atual.girar_peca(self.blocos_parados)
            if event.type == KEYUP:
                if event.key == self.peca_atual.direcao:
                    self.peca_atual.direcao = None

    def atualizar(self):
        self.peca_atual.update(self.blocos_parados) # Atualizar altura da peça atual
        self.peca_colidiu()
        self.fileira_preenchida()
    
    def peca_colidiu(self):
        # Verificar se a peça_atual colidiu e então difinir uma nova peça_atual
        if self.peca_atual.blocos[-1].bottom >= const.ALTURA or self.peca_atual.verificar_colisoes('baixo', self.blocos_parados):
            for bloco in self.peca_atual.blocos: # Adiciona os devidos blocos da peça
                self.blocos_parados.append(bloco)

            self.peca_atual = self.proxima_peca # Define uma no peça_atual
            d1 = self.peca_atual.x - 160; d2 = self.peca_atual.y
            self.peca_atual.x = 160; self.peca_atual.y = 0 # Define a posição da nova peça_atual
            for bloco in self.peca_atual.blocos: # Atualiza a posição dos blocos
                bloco.x -= d1; bloco.y -= d2

            self.peca_atual.atualizar_colisores() # Atualiza os colisores da nova peça_atual
            if self.peca_atual.verificar_colisoes('cima', self.blocos_parados): # Caso acabar o espaço GAME OVER
                self.rodando_jogo = False
                
            # Definir uma nova proxima peça
            self.proxima_peca = classes.Peca((const.LARGURA_MALHA + 30, 120), const.PECAS[random.randint(0, len(const.PECAS)-1)])

    def fileira_preenchida(self):
        # Verificar se uma fileira foi preenchida
        preenchidos = []
        n_preenchidos = []
        fils_preenchidas = 0
        _fileira = const.ALTURA//40 + 1
        for fileira in range(const.ALTURA//40 + 1):
            linha = pg.Rect(0, fileira*40 + 20, const.LARGURA_MALHA, 1)
            blocos_colididos = []
            for bloco in self.blocos_parados:
                if linha.colliderect(bloco):
                    blocos_colididos.append(bloco)

            if len(blocos_colididos) >= 11:
                preenchidos.extend(blocos_colididos)
                fils_preenchidas += 1
                _fileira = fileira
            else:
                n_preenchidos.extend(blocos_colididos)

        self.blocos_parados = n_preenchidos

        if len(preenchidos) > 0:
            self.animacao_preenchidos(preenchidos)
            self.gravidade_blocos(_fileira, fils_preenchidas)

    def animacao_preenchidos(self, preenchidos):
        self.desenhar()
        for bloco in preenchidos:
            pg.draw.rect(self.tela, const.VERDE, bloco, 5)
        pg.display.flip()
        pg.time.delay(200)
        for _ in preenchidos:
            self.desenhar()
            preenchidos.pop()
            for bloco in preenchidos:
                pg.draw.rect(self.tela, const.VERDE, bloco, 5)
            pg.display.flip()
            pg.time.delay(10)

    def gravidade_blocos(self, fileira, f):
        # Gravidade dos blocos apos uma fileira ser preenchida
        rodando = True
        for _ in range(f):
            for bloco in self.blocos_parados:
                if (bloco.y//40 < fileira):
                    bloco.y += 40
            self.desenhar()
            pg.time.delay(100)

    def desenhar(self):
        self.tela.fill(const.FUNDO)
        # Malha rects
        for fileira in self.fileiras:
            for rect in fileira:
                rect.desenhar(self.tela)
        # Painel
        self.mostrar_texto('TETRIZ', const.BRANCO, 40, ((const.LARGURA-const.LARGURA_MALHA)//2 + const.LARGURA_MALHA, 20))
        pg.draw.line(self.tela, const.BRANCO, (const.LARGURA_MALHA, 0), (const.LARGURA_MALHA, const.ALTURA), 4)
        # Peças
        self.peca_atual.desenhar(self.tela)
        self.proxima_peca.desenhar(self.tela)
        for bloco in self.blocos_parados:
            pg.draw.rect(self.tela, const.ROXO, bloco, 5)

        pg.display.flip()

    def game_over(self):
        rodando_game_over = True
        while rodando_game_over:
            self.mostrar_texto('Game over', const.VERMELHO, 32, (const.LARGURA_MALHA//2, const.ALTURA//2))
            for event in pg.event.get():
                if event.type == QUIT:
                    exit()
                if event.type == KEYDOWN and event.key == K_KP_ENTER:
                    rodando_game_over = False
            pg.display.flip()

    def mostrar_texto(self, mensagem, cor, tamanho, pos):
        fonte = pg.font.Font(self.fonte, tamanho)
        texto = fonte.render(mensagem, True, cor)
        texto_rect = texto.get_rect()
        texto_rect.midtop = pos
        self.tela.blit(texto, texto_rect)

    def tela_inicial(self):
        pass

jogo = Jogo()
jogo.tela_inicial()

rodando_programa = True
while rodando_programa:
    jogo.novo_jogo()
    jogo.game_over()