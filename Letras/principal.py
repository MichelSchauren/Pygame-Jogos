import pygame as pg
from pygame.locals import *
from sys import exit
import constantes as cst
import classes
import os
import random

class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.tela = pg.display.set_mode((cst.LARGURA, cst.ALTURA), pg.RESIZABLE)
        self.titulo = pg.display.set_caption(cst.TITULO)
        self.som_duolingo = True

    # Tela Inical
    def tela_inicial(self):
        self.botao_decorar = classes.Botao('Modo decorar', cst.PRETO, cst.VERDE_CLARO, (cst.LARGURA//4, cst.ALTURA//2), 240, 200)
        self.botao_ouvir = classes.Botao('Modo ouvir', cst.PRETO, cst.VERDE_CLARO, (cst.LARGURA - cst.LARGURA//4, cst.ALTURA//2), 240, 200)

        # Definir o botão de voltar
        self.botao_voltar = classes.Botao_imagen((cst.LARGURA - 50, 50), cst.IMAGEM_VOLTAR)
        # Definir o botão de áudio
        self.botao_audio = classes.Botao_imagen((cst.LARGURA - 150, cst.ALTURA//2), cst.IMAGEM_SOM)

        rodando_tela_inicial = True
        while rodando_tela_inicial:
            for event in pg.event.get():
                self.eventos_padrao(event)
                
                if event.type == MOUSEBUTTONDOWN:
                    mouse_pos = pg.mouse.get_pos()
                    # Clicou botão esquerdo
                    if event.button == 1:
                        if self.botao_decorar.rect.collidepoint(mouse_pos):
                            self.novo_decorar()
                        if self.botao_ouvir.rect.collidepoint(mouse_pos):
                            self.novo_ouvir()
            # desenhar
            self.tela.fill(cst.FUNDO)
            self.botao_decorar.mostrar_fundo(self.tela, pg.mouse.get_pos())
            self.botao_decorar.desenhar(self.tela)
            self.botao_ouvir.mostrar_fundo(self.tela, pg.mouse.get_pos())
            self.botao_ouvir.desenhar(self.tela)
            classes.mostrar_imagem(self.tela, pg.image.load(cst.IMAGEM_ABC), 200, 100)
            classes.mostrar_imagem(self.tela, pg.image.load(cst.IMAGEM_DUOLINGO), cst.LARGURA - 200, 100)
            pg.display.flip()

    # Modo decorar
    def novo_decorar(self):
        # Definir a posição dos botões das letras
        self.pos_botoes = []
        for fileira in range(4):
            for coluna in range(7):
                if len(self.pos_botoes) < 26:
                    self.pos_botoes.append((coluna*(cst.LARGURA//8) + cst.LARGURA//8, fileira*(cst.ALTURA//6) + cst.ALTURA//4))
        random.shuffle(self.pos_botoes)
        self.criar_objetos()
        self.botao_certo = self.botoes_letras[0]

        self.rodando_decorar = True
        while self.rodando_decorar:
            self.eventos_decorar()
            self.desenhar(mostrar_som=False)

    def eventos_decorar(self):
        for event in pg.event.get():
            self.eventos_padrao(event)

            if (event.type == MOUSEBUTTONDOWN and event.button == 1) or event.type == KEYDOWN:
                mouse_pos = pg.mouse.get_pos()
                # Clicou no botão voltar
                if self.botao_voltar.rect.collidepoint(mouse_pos) and event.type == MOUSEBUTTONDOWN:
                    self.rodando_decorar = False
                # Clicou em alguma letra
                for botao in self.botoes_letras:
                    if botao.rect.collidepoint(mouse_pos) and event.type == MOUSEBUTTONDOWN: # Verica qual letra foi precionado
                        som = os.path.join(cst.DIRETORIO_AUDIOS, f'{botao.letra}.mp3')
                        pg.mixer.Sound(som).play() # Toca o som da letra
                    
                        if botao is self.botao_certo: # Verifica se a letra precionada é a certa
                            botao.cor = cst.VERDE
                            botao.cor_fundo = cst.VERDE_CLARO # Muda a cor da letra para verde

                            self.desenhar(mostrar_som=False) # Atualiza imagem
                            pg.time.delay(1000) # Pausa de 1 seg. 

                            if len(self.botoes_letras) == 1: # Verifica se está é a ultima letra
                                self.vitoria()
                                self.rodando_decorar = False
                            else:
                                self.botoes_letras.pop(0) # Apaga a letra
                                self.botao_certo = self.botoes_letras[0] # Define uma nova letra certa
                        else:
                            botao.cor = cst.VERMELHO # Muda a cor da letra pra vermelho
                            botao.cor_fundo = cst.VERMELHO_CLARO
                            for pos, botao2 in enumerate(self.botoes_letras):
                                # Muda a cor da letra certa pra laranja
                                if botao2 is self.botao_certo:
                                    botao2.cor = cst.LARANJA
                                    break

                            self.desenhar(mostrar_som=False)
                            pg.time.delay(500)
                            
                            self.pos_botoes = []
                            for fileira in range(4):
                                for coluna in range(7):
                                    if len(self.pos_botoes) < 26:
                                        self.pos_botoes.append((coluna*(cst.LARGURA//8) + cst.LARGURA//8, fileira*(cst.ALTURA//6) + cst.ALTURA//4))
                            random.shuffle(self.pos_botoes)
                            self.criar_objetos()
                            self.botao_certo = self.botoes_letras[0]
                        break

    # Modo ouvir
    def novo_ouvir(self):
        # Definir a posição dos botões da letras
        self.pos_botoes = []
        for fileira in range(5):
            for coluna in range(6):
                if len(self.pos_botoes) < 26:
                    self.pos_botoes.append((coluna*(cst.LARGURA//10) + cst.LARGURA//10, fileira*(cst.ALTURA//6) + cst.ALTURA//6))
        self.criar_objetos()
        self.botao_certo = random.choice(self.botoes_letras)

        self.rodando_ouvir = True
        while self.rodando_ouvir:
            self.eventos_ouvir()
            self.desenhar()

    def eventos_ouvir(self):
        for event in pg.event.get():
            mouse_pos = pg.mouse.get_pos()
            self.eventos_padrao(event)
            if event.type == KEYDOWN:
                if event.key == K_UP:
                    self.som_duolingo = True
                elif event.key == K_DOWN:
                    self.som_duolingo = False

            if (event.type == MOUSEBUTTONDOWN and event.button == 1) or event.type == KEYDOWN:
                # Clicou no botão voltar
                if self.botao_voltar.rect.collidepoint(mouse_pos) and event.type == MOUSEBUTTONDOWN:
                    self.rodando_ouvir = False
                # Clicou no botão do áudio
                if self.botao_audio.rect.collidepoint(mouse_pos) and event.type == MOUSEBUTTONDOWN:
                    pg.mixer.Sound(os.path.join(cst.DIRETORIO_AUDIOS, f'{self.botao_certo.letra}.mp3')).play()
                # Clicou em uma letra
                for botao in self.botoes_letras:
                    if (botao.rect.collidepoint(mouse_pos) and event.type == MOUSEBUTTONDOWN) or (event.type == KEYDOWN and event.key == 97 + cst.ALFABETO.index(botao.letra)):
                        if botao is self.botao_certo:
                            if self.som_duolingo: pg.mixer.Sound(cst.AUDIO_ACERTOU).play(); # Toca o som 'ACERTOU'
                            botao.cor = cst.VERDE
                            botao.cor_fundo = cst.VERDE_CLARO # Muda a cor da letra para verde

                            self.desenhar() # Atualiza imagem
                            pg.time.delay(1000) # Pausa de 1 seg. 

                            if len(self.botoes_letras) == 1: # Verifica se está é a ultima letra
                                self.vitoria()
                                self.rodando_ouvir = False
                            else:
                                self.botoes_letras.remove(self.botao_certo) # Apaga a letra certa
                                self.botao_certo = random.choice(self.botoes_letras) # Define um novo botao_certo
                            break
                        else:
                            if self.som_duolingo: pg.mixer.Sound(cst.AUDIO_ERROU).play(); # Toca o som 'ERROU'
                            botao.cor = cst.VERMELHO
                            botao.cor_fundo = cst.VERMELHO_CLARO # Muda a cor da letra para vermelho

                            self.desenhar() # Atualiza imagem
                            pg.time.delay(1000) # Pausa de 1 seg.

                            botao.cor = cst.PRETO
                            botao.cor_fundo = cst.CINZA # Redefine a cor padrão
                            self.vidas.sprites()[0].kill() # Perder vida
                            # Caso perder todas as vidas
                            if len(self.vidas) == 0:
                                self.criar_objetos()

    def desenhar(self, mostrar_som=True):
        self.tela.fill(cst.FUNDO)

        # Desenhar botão de voltar
        self.tela.blit(self.botao_voltar.image, self.botao_voltar.rect)
        # Desenhar botões das letra
        for botao in self.botoes_letras:
            botao.mostrar_fundo(self.tela, pg.mouse.get_pos())
            botao.desenhar(self.tela)
        # Desenhar vidas
        self.vidas.draw(self.tela)
        # Desenhar botão de áudio    
        if mostrar_som:
            self.tela.blit(self.botao_audio.image, self.botao_audio.rect)

        pg.display.flip()

    def criar_objetos(self):
        # Definer os botões
        self.botoes_letras = []
        for pos, letra in enumerate(cst.ALFABETO):
            self.botoes_letras.append(classes.Botao_letra(letra, cst.PRETO, cst.CINZA, self.pos_botoes[pos], 80, 80))
        # Definir vidas
        self.vidas = pg.sprite.Group()
        for i in range(5):
            self.vidas.add(classes.Vida((cst.POS_VIDAS[0] - 52*i, cst.POS_VIDAS[1])))

    # Vitoria
    def vitoria(self):
        self.tela.fill(cst.VERDE_CLARO)

        pg.mixer.Sound(cst.AUDIO_COMPLETOU_FASE).play()
        classes.mostrar_texto(self.tela, 'PARABÉNS!', cst.VERDE, (cst.LARGURA//2, cst.ALTURA//2), 40)

        pg.display.flip()
        pg.time.delay(3000)

    def eventos_padrao(self, event):
        if event.type == QUIT:
                exit()

        if event.type == VIDEORESIZE:
            self.tela = pg.display.set_mode((event.w, event.h), pg.RESIZABLE)
            cst.LARGURA = event.w
            cst.ALTURA = event.h
            self.botao_decorar = classes.Botao('Modo decorar', cst.PRETO, cst.VERDE_CLARO, (cst.LARGURA//4, cst.ALTURA//2), 240, 200)
            self.botao_ouvir = classes.Botao('Modo ouvir', cst.PRETO, cst.VERDE_CLARO, (cst.LARGURA - cst.LARGURA//4, cst.ALTURA//2), 240, 200)
            # Definir o botão de voltar
            self.botao_voltar = classes.Botao_imagen((cst.LARGURA - 50, 50), cst.IMAGEM_VOLTAR)
            # Definir o botão de áudio
            self.botao_audio = classes.Botao_imagen((cst.LARGURA - 150, cst.ALTURA//2), cst.IMAGEM_SOM)

while True:
    jogo = Game()
    jogo.tela_inicial()