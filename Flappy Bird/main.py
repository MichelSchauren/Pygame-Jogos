import pygame as pg
from pygame.locals import *

import constantes as cst
import spr
from tela import *
from registros import *
from gameplay import *

import os
import sys
import json

caminho = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(caminho)
from _Modulos.PGutilitarios import Barra

pg.init()
pg.mixer.init()

# Gerenciador do Jogo
class Jogo:
    def __init__(self):
        self.largura = cst.LARGURA*cst.ESCALA
        self.altura = cst.ALTURA*cst.ESCALA
        self.tela = pg.display.set_mode((self.largura, self.altura), pg.RESIZABLE)
        self.titulo = pg.display.set_caption(cst.TITULO)
        self.relogio = pg.time.Clock()
        self.rodando = True
        self.rodando_treinamento = False
        self.rodando_treino = False

        self.registro_config = self.carregar_registros(cst.CONFIGURACOES)
        self.registros_birds = self.carregar_registros(cst.REGISTROS_BIRD)
        self.registros_checks = self.carregar_registros(cst.REGISTROS_CHECK)

        self.dificuldade = cst.DIFICULDADES[self.registro_config['dificuldade']]
        self.check_ativo = [registro for registro in self.registros_checks if registro['ativo']][0]
        self.tempoLD = 0

        self.telas = {
            "menu": Menu(self),
            "config": Config(self),

            "birds": Tela_Birds(self),
            "criar_bird": Criar_Bird(self),
            "checkpoints": Tela_Chekpoints(self),
            "criar_checkpoint": Criar_Checkpoint(self),

            "gameplay": Gameplay(self),
            "treino_ia": Treino_IA(self)
        }
        self.tela_atual = self.telas["menu"]

        self.mensagens = {
            "pause": Pause(self),
            "confirmacao": Confirmacao(self),
            "alerta": Alerta(self)
        }

    def alternar_mudo(self):
        self.registro_config['mudo'] = not self.registro_config['mudo']
        self.tempoLD = 20
        if self.registro_config['mudo']:
            pg.mixer.music.set_volume(0)
        else:
            pg.mixer.music.set_volume(self.registro_config['volume'])

    def tocar_som(self, caminho):
        if not self.registro_config['mudo']:
            som = pg.mixer.Sound(caminho)
            som.set_volume(self.registro_config['volume'])
            som.play()

    def salvar_registros(self, caminho, registros):
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(registros, f, ensure_ascii=False, indent=2)

    def carregar_registros(self, caminho):
        if os.path.exists(caminho):
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)

    def mudar_tela(self, nome):
        self.tela_atual = self.telas[nome]
        self.tela_atual.__init__(self)

    def loop(self):
        while self.rodando:
            self.eventos = pg.event.get()
            self.tela_atual.eventos()
            self.tela_atual.atualizar()
            self.tela_atual.desenhar()

            pg.display.flip()
            self.relogio.tick(cst.FPS)

    def rodar_treino(self, genomas, config):
        self.tela_atual.criar_sprites(genomas, config)
        self.rodando_treino = True
        while self.rodando_treino:
            self.eventos = pg.event.get()
            self.tela_atual.eventos()
            self.tela_atual.atualizar()
            self.tela_atual.desenhar()

# Tela de Início
class Menu(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        # Botoes
        self.settings = spr.Botao((10*cst.ESCALA, 10*cst.ESCALA), 'settings')
        self.som = spr.Botao((self.largura -44 - 10*cst.ESCALA, 10*cst.ESCALA), 'som')
        self.ajuda = spr.Botao_Caseiro(10*cst.ESCALA, 55*cst.ESCALA, 44, 44, '?', cst.AZUL, tam_texto=32)

        self.botao_birds = spr.Botao((self.largura -44 - 10*cst.ESCALA, 55*cst.ESCALA), 'pessoa')
        self.botao_checkpoints = spr.Botao((self.largura -44 - 10*cst.ESCALA, 100*cst.ESCALA), 'bandeira')

        self.play = spr.Botao((self.largura//2 -36, self.altura//2 + 140*cst.ESCALA), 'play')
        self.treinar = spr.Botao_Caseiro(self.largura//2 -50, self.altura//2 + 190*cst.ESCALA, 100, 44, 'Treinar IA', cst.AZUL)

        self.botoes = pg.sprite.Group()
        self.botoes.add(self.play, self.settings, self.som, self.botao_birds, self.botao_checkpoints)
        self.botoes_caseiros = [self.treinar, self.ajuda]

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_KP_ENTER:
                    self.jogo.mudar_tela("gameplay")
                elif event.key == pg.K_c:
                    self.jogo.mudar_tela("config")

            if event.type == pg.MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes:
                    if botao.rect.collidepoint(pos_mouse):
                        botao.pressionar()
                # Botão de treinar IA
                if self.treinar.rect.collidepoint(pos_mouse):
                    self.jogo.mudar_tela("treino_ia")
                    criar_populacao(self.jogo)
                    if self.jogo.tela_atual is self.jogo.telas["treino_ia"]:
                        self.jogo.mudar_tela("menu")

            if event.type == pg.MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                # Botão de play
                if self.play.precionado:
                    self.play.despressionar()
                    if self.play.rect.collidepoint(pos_mouse): self.jogo.mudar_tela("gameplay")
                # Botão de settings
                if self.settings.precionado:
                    self.settings.despressionar()
                    if self.settings.rect.collidepoint(pos_mouse): self.jogo.mudar_tela("config")
                # Botão de som
                if self.som.precionado:
                    self.som.despressionar()
                    if self.som.rect.collidepoint(pos_mouse): self.jogo.alternar_mudo()
                # Botão dos birds
                if self.botao_birds.precionado:
                    self.botao_birds.despressionar()
                    if self.botao_birds.rect.collidepoint(pos_mouse): self.jogo.mudar_tela("birds")
                # Botão de escolher checkpoints
                if self.botao_checkpoints.precionado:
                    self.botao_checkpoints.despressionar()
                    if self.botao_checkpoints.rect.collidepoint(pos_mouse): self.jogo.mudar_tela("checkpoints")
                # Botão de ajuda
                if self.ajuda.precionado:
                    self.ajuda.despressionar()
                    if self.ajuda.rect.collidepoint(pos_mouse): print("Função de ajuda ainda não implementada.")

    def desenhar(self):
        super().desenhar()
        # Botões
        self.botoes.draw(self.tela)
        for botao in self.botoes_caseiros:
            botao.desenhar(self.tela)
        # Ligado / Desligado
        self.desenhar_LD(self.largura - 170 - 10*cst.ESCALA, 11*cst.ESCALA)

        self.mostrar_imagem(cst.MENSAGEM, self.largura//2, self.altura//2 - 50*cst.ESCALA)

# Tela de Configurações
class Config(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.botoes = pg.sprite.Group()

        # Barras
        self.barra_volume = Barra((self.fundo_rect.x +int(30*cst.ESCALA), int(110*cst.ESCALA)), self.fundo_rect.width-int(60*cst.ESCALA),
         int(40*cst.ESCALA), [str(i) for i in range(101)], int(self.jogo.registro_config['volume']*100), mostrar_niveis=False)
        self.barra_dificuldade = Barra((self.fundo_rect.x +int(30*cst.ESCALA), int(180*cst.ESCALA)), self.fundo_rect.width-int(60*cst.ESCALA),
         int(40*cst.ESCALA), list(cst.DIFICULDADES), list(cst.DIFICULDADES).index(self.jogo.registro_config['dificuldade']))
        self.barras = [self.barra_volume, self.barra_dificuldade]

        # Botões
        self.marcador_fundo_dianoite = spr.Marcador((self.fundo_rect.right -int(20*cst.ESCALA) -44, self.fundo_rect.centery -11), self.jogo.registro_config['fundo_noturno'])
        self.marcador_paraquedas = spr.Marcador((self.fundo_rect.right -int(20*cst.ESCALA) -44, self.fundo_rect.centery -11 +int(60*cst.ESCALA)), self.jogo.registro_config['paraquedas'])
        self.marcador_mostrar_nomes = spr.Marcador((self.fundo_rect.right -int(20*cst.ESCALA) -44, self.fundo_rect.centery -11 +int(120*cst.ESCALA)), self.jogo.registro_config['mostrar_nomes'])
        self.voltar = spr.Botao((self.fundo_rect.right -int(18*cst.ESCALA) -76, self.fundo_rect.bottom -int(18*cst.ESCALA) -45), 'exit')

        self.botoes.add(self.marcador_fundo_dianoite, self.marcador_paraquedas, self.marcador_mostrar_nomes, self.voltar)

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)
            
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.jogo.mudar_tela("menu")
                    self.jogo.dificuldade = cst.DIFICULDADES[self.jogo.registro_config['dificuldade']]

            if event.type == pg.MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes:
                    if botao.rect.collidepoint(pos_mouse):
                        botao.pressionar()

                # Botão de fundo diurno/noturno
                if self.marcador_fundo_dianoite.rect.collidepoint(pos_mouse):
                    self.jogo.registro_config['fundo_noturno'] = not self.jogo.registro_config['fundo_noturno']
                # Botão de paraquedas
                if self.marcador_paraquedas.rect.collidepoint(pos_mouse):
                    self.jogo.registro_config['paraquedas'] = not self.jogo.registro_config['paraquedas']
                # Botão de mostrar nomes
                if self.marcador_mostrar_nomes.rect.collidepoint(pos_mouse):
                    self.jogo.registro_config['mostrar_nomes'] = not self.jogo.registro_config['mostrar_nomes']

            if event.type == pg.MOUSEBUTTONUP: 
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes:
                    if botao.precionado:
                        botao.despressionar()
                # Botão de voltar
                if self.voltar.rect.collidepoint(pos_mouse):
                    if self.voltar.rect.collidepoint(pos_mouse):
                        self.jogo.mudar_tela("menu")
                        self.jogo.dificuldade = cst.DIFICULDADES[self.jogo.registro_config['dificuldade']]

    def atualizar(self):
        super().atualizar()
        self.jogo.registro_config['volume'] = int(self.barra_volume.atualizar())/100
        self.jogo.registro_config['dificuldade'] = self.barra_dificuldade.atualizar()

    def desenhar(self):
        super().desenhar()
        self.desenhar_fundo_config('Configurações')
        
        # Textos
        self.mostrar_texto('Volume:', cst.BRANCO, self.fundo_rect.x +18*cst.ESCALA, 90*cst.ESCALA, int(16*cst.ESCALA), bold=True)
        self.mostrar_texto('Dificuldade:', cst.BRANCO, self.fundo_rect.x +18*cst.ESCALA, 160*cst.ESCALA, int(16*cst.ESCALA), bold=True)

        self.mostrar_texto('Fundo Diurno/Noturno:', cst.BRANCO, self.fundo_rect.x +18*cst.ESCALA, self.fundo_rect.centery , int(16*cst.ESCALA), bold=True)
        self.mostrar_texto('Paraquedas:', cst.BRANCO, self.fundo_rect.x +18*cst.ESCALA, self.fundo_rect.centery +60*cst.ESCALA, int(16*cst.ESCALA), bold=True)
        self.mostrar_texto('Mostrar Nomes:', cst.BRANCO, self.fundo_rect.x +18*cst.ESCALA, self.fundo_rect.centery +120*cst.ESCALA, int(16*cst.ESCALA), bold=True)

        # Barras
        for barra in self.barras:
            barra.desenhar(self.tela)

        self.botoes.draw(self.tela)

# Rodar o jogo
jogo = Jogo()
jogo.loop()
pg.quit()

# Atualizações:
    # Ajuda
    # Barra de rolagem

# Bugs:
    # Redimencionar corretamente os elementos na tela
    # Chão do jogo
    # Erro ao excluir birds/checkpoints