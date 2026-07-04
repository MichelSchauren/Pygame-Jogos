import pygame as pg
import constantes as cst
import sprites as spr
from pygame.locals import *
from sys import exit
import random
import os
import neat
import pickle

class Jogo:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.largura = cst.LARGURA
        self.altura = cst.ALTURA
        self.tela = pg.display.set_mode((self.largura, self.altura), pg.RESIZABLE)
        self.titulo = pg.display.set_caption(cst.TITULO)
        self.relogio = pg.time.Clock()
        self.todas_sprites = pg.sprite.Group()
        self.fundo = cst.FUNDO_DIA
        self.pontuacao = 0
        self.record = 0
        self.geracao = 0

    def novo_jogo(self):
        pg.mixer.Sound(cst.AUDIO_PULO).play()
        self.pontuacao = 0
        self.tempo_obstaculo = 0
        self.fundo = cst.FUNDO_DIA
        self.velocidade = cst.VEL_INICIAL
        self.criar_sprites()

        if cst.IA_JOGANDO: # IA
            self.geracao += 1

        self.rodar()

    def criar_sprites(self):
        self.todas_sprites = pg.sprite.Group()
        self.obstaculos = pg.sprite.Group()

        # Chao
        self.choes = pg.sprite.Group()
        for chao in range(cst.QUANT_CHOES):
            self.choes.add(spr.Chao((chao*1200, cst.ALTURA_CHAO)))
        # Dinos
        self.dinos = pg.sprite.Group()
        if cst.PLAYER_JOGANDO:
            self.players = pg.sprite.Group()

            player = spr.Dino((60, cst.ALTURA_CHAO-1), cst.VERDE, player=True, direcoes=[K_UP, K_DOWN])
            player2 = spr.Dino((100, cst.ALTURA_CHAO-1), cst.AZUL, player=True, direcoes=[K_w, K_s])
            player3 = spr.Dino((140, cst.ALTURA_CHAO-1), cst.ROSA, player=True, direcoes=[K_SPACE, K_m])
            
            self.players.add(player, player2, player3)
            self.dinos.add(player, player2, player3)
            self.todas_sprites.add(player, player2, player3)
        if cst.IA_JOGANDO:
            try:
                # Carrega o genoma campeão
                with open(os.path.join(cst.DIRETORIO_LOCAL, "campeao.pkl"), "rb") as f:
                    campeao = pickle.load(f)
                # Cria a rede neural que a IA vai usar
                rede = neat.nn.FeedForwardNetwork.create(campeao, cst.CONFIG)
            except:
                print('O arquivo do CAMPEAO não existe!')
            for _ in range(cst.QUANT_BOTS):
                cor_aleatoria = (random.randint(20, 255), random.randint(20, 255), random.randint(20, 255))
                bot = spr.Dino((random.randint(180, 300), cst.ALTURA_CHAO-1), cor_aleatoria, campeao, rede)
                self.dinos.add(bot)
                self.todas_sprites.add(bot)

        self.todas_sprites.add(self.choes)

    def criar_cactos(self, i=int):
        cactos = cst.CACTOS[i]
        largura_cactos = 0
        for cacto in cactos:
            if cacto == 't':
                cacto_pequeno = spr.Cacto_Pequeno((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(cacto_pequeno)
                self.obstaculos.add(cacto_pequeno)
                largura_cactos += 17
            elif cacto == 'T':
                cacto_grande = spr.Cacto_Grande((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(cacto_grande)
                self.obstaculos.add(cacto_grande)
                largura_cactos += 25
            elif cacto == 'W':
                conjunto_cactos = spr.Conjunto_Cactos((self.largura + largura_cactos, cst.ALTURA_CHAO))
                self.todas_sprites.add(conjunto_cactos)
                self.obstaculos.add(conjunto_cactos)
                largura_cactos += 50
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
            self.relogio.tick(cst.FPS)
            self.eventos()
            self.atualizar_sprites()
            self.desenhar()

    def eventos(self):
        for event in pg.event.get():
            self.eventos_padroes(event)

            if event.type == KEYDOWN and cst.PLAYER_JOGANDO:
                for dino in self.players.sprites():
                    # Pular
                    if event.key == dino.direcoes[0] and dino.rect.bottom >= dino.pos_inicial[1] and not dino.agachado:
                        dino.pular()
                        pg.mixer.Sound(cst.AUDIO_PULO).play()
                    # Agachar
                    if event.key == dino.direcoes[1]:
                        dino.agachar()

            if event.type == KEYUP and cst.PLAYER_JOGANDO:
                for dino in self.players:
                    # Levantar
                    if event.key == dino.direcoes[1]:
                        dino.agachado = False

    def atualizar_sprites(self):
        largura_obstaculo = 0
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

        # Verificar colisão do player com obstaculos
        for dino in self.dinos.sprites():
            # Pega o primeiro obstaculo a frente do Dino
            obstaculos_frente = [obstaculo for obstaculo in self.obstaculos if obstaculo.rect.right > dino.rect.left]
            proximo_obstaculo = obstaculos_frente[0] 
            # Verifica se o dino colidiu com esse obstaculo
            dino.verificar_colisao(proximo_obstaculo)
            # Mandar a IA tomar uma decisão
            if not dino.player:
                dino.escolher_acao(proximo_obstaculo, largura_obstaculo, self.velocidade)

        # Terminar jogo
        if len(self.dinos) == 1 and self.dinos.sprites()[0].morto:
            self.record = int(self.pontuacao) if self.pontuacao > self.record else self.record
            self.rodando_jogo = False

        self.todas_sprites.update(self.velocidade)

    def desenhar(self):
        self.tela.fill(self.fundo) # Limpar tela
        
        self.todas_sprites.draw(self.tela) # Desenhar sprites
        self.escrever_numeros(f'{int(self.pontuacao):013d}', (50, 50), False) # Desenhar pontuação
        self.escrever_numeros(f'{self.record}', (50, 100)) # Desenhar record

        pg.display.flip() # Atualizar display

    def eventos_padroes(self, event):
        if event.type == QUIT:
            pg.quit()
            exit()

        if event.type == VIDEORESIZE:
            self.largura = event.w
            self.altura = event.h
            self.tela = pg.display.set_mode((self.largura, self.altura), pg.RESIZABLE)

    def game_over(self):
        self.todas_sprites.add(spr.Botao_Reiniciar((self.largura//2, self.altura//2 - 32)))
        self.todas_sprites.add(spr.Game_over((self.largura//2, self.altura//2 + 32)))
        self.esperar()

    def esperar(self):
        self.esperando = True
        while self.esperando:
            self.desenhar()
            for event in pg.event.get():
                self.eventos_padroes(event)

                if event.type == KEYDOWN:
                    if event.key in (K_KP_ENTER, K_RETURN, K_SPACE, K_UP):
                        self.esperando = False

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
'''
jogo.criar_sprites()
if cst.PLAYER_JOGANDO:
    jogo.esperar()

    # Animação inicial
    for dino in jogo.players:
        dino.pulando = True
        dino.image = dino.imagem_pulando
        dino.rect.y -= cst.PULO
    while jogo.players.sprites()[0].rect.bottom < jogo.players.sprites()[0].pos_inicial[1]:
        jogo.relogio.tick(cst.FPS)
        jogo.players.update()
        jogo.eventos()
        jogo.desenhar()
'''
rodando_programa = True
while rodando_programa:
    jogo.novo_jogo()
    jogo.game_over()