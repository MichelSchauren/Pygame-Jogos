import pygame as pg
import constantes as cst
import sprites as spr
from pygame.locals import *
from sys import exit
import os
import random
import neat
from neat.checkpoint import Checkpointer
import pickle

def criar_populacao():
    if cst.USAR_CHECKPOINT:
        try:
            populacao = spr.CheckpointerSimples.carregar_ultimo_checkpoint(os.path.join(cst.DIRETORIO_LOCAL, 'checkpoint.pkl'))
            print('Treino iniciado apartir do CHECKPOINT!')
        except:
            populacao = neat.Population(cst.CONFIG)
            print('Arquivo de chekpoint não encontrado! Nova população criada.')
    else:
        populacao = neat.Population(cst.CONFIG)

    populacao.add_reporter(neat.StdOutReporter(True))
    populacao.add_reporter(neat.StatisticsReporter())

    if cst.IA_JOGANDO:
        # Chekpoint
        if cst.SALVAR_CHECKPOINT:
            checkpointer = spr.CheckpointerSimples(os.path.join(cst.DIRETORIO_LOCAL, 'checkpoint.pkl'))
            populacao.add_reporter(checkpointer)
        # Campeão / Melhor ia do jogo que será armazenada
        campeao = populacao.run(jogo.novo_jogo, cst.MAX_GERACOES)
        if cst.SALVAR_CAMPEAO:
            print("Salvando campeão em:", cst.CAMINHO_CAMPEAO)

            with open(cst.CAMINHO_CAMPEAO, "wb") as f:
                pickle.dump(campeao, f)
                print("Salvo com sucesso!")
    else:
        populacao.run(None, None)

class Jogo:
    def __init__(self):
        self.largura = cst.LARGURA
        self.altura = cst.ALTURA
        self.relogio = pg.time.Clock()
        self.todas_sprites = pg.sprite.Group()
        self.fundo = cst.FUNDO_DIA
        self.pontuacao = 0
        self.geracao = 0
        self.record = 0
        
        if cst.MOSTRAR_TREINO:
            pg.init()
            pg.mixer.init()
            self.tela = pg.display.set_mode((self.largura, self.altura), pg.RESIZABLE)
            self.titulo = pg.display.set_caption(cst.TITULO)

    def novo_jogo(self, genomas, config):
        self.pontuacao = 0
        self.tempo_obstaculo = 0
        self.fundo = cst.FUNDO_DIA
        self.velocidade = cst.VEL_INICIAL
        self.criar_sprites()

        if cst.IA_JOGANDO: # IA
            self.geracao += 1
            self.dinos = pg.sprite.Group()

            for _, genoma in genomas:
                genoma.fitness = 0
                rede = neat.nn.FeedForwardNetwork.create(genoma, config)

                cor_aleatoria = (random.randint(20, 255), random.randint(20, 255), random.randint(20, 255))
                dino = spr.Dino((random.randint(660, 700), cst.ALTURA_CHAO-1), cor_aleatoria, genoma, rede)

                self.dinos.add(dino)
                self.todas_sprites.add(dino)

        self.rodar()

    def criar_sprites(self):
        self.todas_sprites = pg.sprite.Group()
        self.obstaculos = pg.sprite.Group()

        # Chao
        self.choes = pg.sprite.Group()
        for chao in range(cst.QUANT_CHOES):
            self.choes.add(spr.Chao((chao*1200, cst.ALTURA_CHAO)))

        self.todas_sprites.add(self.choes)

    def criar_cactos(self, i=int):
        cactos = cst.CACTOS[i]
        largura_cactos = 0
        for cacto in cactos:
            if cacto == 't':
                cacto_pequeno = spr.Cacto_Pequeno((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(cacto_pequeno)
                self.obstaculos.add(cacto_pequeno)
                largura_cactos += cacto_pequeno.rect.width
            elif cacto == 'T':
                cacto_grande = spr.Cacto_Grande((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(cacto_grande)
                self.obstaculos.add(cacto_grande)
                largura_cactos += cacto_grande.rect.width
            elif cacto == 'W':
                conjunto_cactos = spr.Conjunto_Cactos((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(conjunto_cactos)
                self.obstaculos.add(conjunto_cactos)
                largura_cactos += conjunto_cactos.rect.width
        return largura_cactos

    def criar_voador(self, i=int):
        voador = spr.Voador((self.largura, cst.ALTURA_CHAO -12 -21*i))
        self.todas_sprites.add(voador)
        self.obstaculos.add(voador)
        return voador.rect.width

    def criar_nuvem(self):
        self.todas_sprites.add(spr.Nuvem((self.largura, random.randint(100, cst.ALTURA_CHAO - 70))))


    def rodar(self):
        self.rodando_jogo = True
        while self.rodando_jogo:
            self.delta_s = self.relogio.tick(cst.FPS)/1000
            if cst.MOSTRAR_TREINO: self.eventos()
            self.atualizar_sprites()
            if cst.MOSTRAR_TREINO: self.desenhar()

    def eventos(self):
        for event in pg.event.get():
            self.eventos_padroes(event)

    def atualizar_sprites(self):
        largura_obstaculo = 0
        self.todas_sprites.update(self.velocidade)
        # Aumentar pontuação
        self.pontuacao += 0.1
        # Aumentar velocidade
        self.velocidade = min(self.velocidade + cst.ACELERACAO, cst.VEL_MAX)

        # Adicionar obstaculos
        self.tempo_obstaculo -= int(self.velocidade)
        if self.tempo_obstaculo <= 0:
            if random.randint(0, 100) <= cst.PORCENTAGEM_VOADOR and self.pontuacao >= cst.PONTUACAO_VOADOR:
                largura_obstaculo = self.criar_voador(random.randint(0, 3))
            else:
                n_max_cacto = min(len(cst.CACTOS)-4, int(self.pontuacao//50))
                largura_obstaculo = self.criar_cactos(random.randint(0, 3 + n_max_cacto))
            self.tempo_obstaculo = random.randint(cst.DISTANCIA_MIN, cst.DISTANCIA_MAX)

        # Adicionar nuvens
        if random.randint(0, 100) < cst.PORCENTAGEM_NUVEM:
            self.criar_nuvem()

        # Terminar jogo
        if len(self.dinos.sprites()) == 0 or self.pontuacao >= cst.PONTUACAO_MAX:
            #atualizar record
            if self.pontuacao > self.record:
                self.record = int(self.pontuacao)
            self.rodando_jogo = False # reiniciar jogo

        # IA
        for dino in self.dinos.sprites():
            obstaculos_frente = [obstaculo for obstaculo in self.obstaculos if obstaculo.rect.right > dino.rect.left]
            proximo_obstaculo = obstaculos_frente[0]

            # Colisão com objetos
            dino.verificar_colisao(proximo_obstaculo)
            # Permitir que o bot tome uma decisão
            dino.escolher_acao(proximo_obstaculo, largura_obstaculo, self.velocidade)

    def desenhar(self):
        self.tela.fill(self.fundo) # Limpar tela
        
        self.todas_sprites.draw(self.tela) # Desenhar sprites
        self.escrever_numeros(f'{int(self.pontuacao):013d}', (50, 50), False) # Desenhar pontuação
        self.escrever_numeros(f'{self.record}', (50, 80)) # Desenhar record
        if cst.IA_JOGANDO:
            self.mostrar_texto(f'Geração: {self.geracao}', 32, cst.PRETO, (50, 140)) # Mostrar Geração
            self.mostrar_texto(f'Dinos Vivos: {len(self.dinos)}', 32, cst.PRETO, (50, 180)) # Mostra a quantidade de dinos vivos
            

        pg.display.flip() # Atualizar display

    def eventos_padroes(self, event):
        if event.type == QUIT:
            pg.quit()
            exit()

        if event.type == VIDEORESIZE:
            self.largura = event.w
            self.altura = event.h
            self.tela = pg.display.set_mode((self.largura, self.altura), pg.RESIZABLE)

    def escrever_numeros(self, valor=str, pos=tuple, hf=True):
        numeros = pg.sprite.Group()
        for p, i in enumerate(valor):
            n = int(i)
            numero = spr.Numero(n, (pos[0] + p*21, pos[1]))
            numeros.add(numero)
        if hf: numeros.add(spr.Numero(10, (pos[0] + len(valor)*21, pos[1])), spr.Numero(11, (pos[0] + (len(valor)+1)*21, pos[1])))
        numeros.draw(self.tela)

    def mostrar_texto(self, mensagem=str, tamanho=int, cor=tuple, pos=tuple):
        fonte = pg.font.match_font(cst.FONTE)
        fonte = pg.font.Font(fonte, tamanho)
        texto = fonte.render(mensagem, 1, cor)
        texto_rect = texto.get_rect()
        texto_rect.topleft = pos
        self.tela.blit(texto, texto_rect)

jogo = Jogo()
criar_populacao()
