import pygame as pg
from pygame.locals import *

import constantes as cst
import spr
from tela import *

import random
import os
from sys import exit

import neat
from neat.checkpoint import Checkpointer
import pickle

# Tela de Gameplay
class Gameplay(Tela):
    def __init__(self, jogo):
        self.rodando_derrota = False
        self.time_tubos = cst.FREQUENCIA_TUBOS
        self.tubos_verdes_adicionados = 0
        super().__init__(jogo)
    def criar_sprites(self):
        super().criar_sprites()
        
        # Base
        for i in range(int(self.largura//(336*cst.ESCALA)+2)):
            self.todas_sprites.add(spr.Base(self.jogo, i*334*cst.ESCALA, int(self.largura//(336*cst.ESCALA)+2)))
        # Birds
        self.birds = pg.sprite.Group()
        for pos, registro in enumerate(self.jogo.registros_birds):
            if registro['bot']:
                CONFIG = neat.config.Config(
                    neat.DefaultGenome,
                    neat.DefaultReproduction,
                    neat.DefaultSpeciesSet,
                    neat.DefaultStagnation,
                    os.path.join(cst.DIR_CONFIG, 'molde.txt')
                )
                with open(os.path.join(cst.DIR_CAMPEOES, registro['campeao']), "rb") as f:
                    campeao = pickle.load(f)
                rede = neat.nn.FeedForwardNetwork.create(campeao, CONFIG)
                bird = spr.Bird(self.jogo, registro, campeao, rede, principal=True if pos == 0 else False)
            else:
                bird = spr.Bird(self.jogo, registro, principal=True if pos == 0 else False)
            self.birds.add(bird)
            self.todas_sprites.add(bird)
        self.bird_principal = self.birds.sprites()[0]  # O primeiro bird é o principal
        # Tubos
        self.tubos = pg.sprite.Group()
        self.adicionar_tubos()
        # Botoes
        self.pause = spr.Botao((self.largura -97 - 10*cst.ESCALA, 10*cst.ESCALA), 'pause')
        self.restart = spr.Botao_Caseiro(self.largura//2 -50, self.altura//2 + 80*cst.ESCALA, 100, 44, 'Restart', cst.AMARELO)
        self.todas_sprites.add(self.pause)

    def adicionar_tubos(self):
        posY_espaco = random.randint(int(cst.MIN_POS_ESPACO*cst.ESCALA), int(self.altura + cst.MAX_POS_ESPACO*cst.ESCALA))
        tam_espaco = random.randint(int(self.jogo.dificuldade['min_espaco']*cst.ESCALA), int(self.jogo.dificuldade['max_espaco']*cst.ESCALA))
        tubo_vermelho = random.random() < self.jogo.dificuldade['probabilidade_red'] and self.tubos_verdes_adicionados >= 3 and self.jogo.registro_config['paraquedas']
        if not tubo_vermelho: self.tubos_verdes_adicionados += 1 
        else: self.tubos_verdes_adicionados = 0

        tubo1 = spr.Tubo(self.jogo, self.largura, posY_espaco, tam_espaco, True, red=tubo_vermelho)
        tubo2 = spr.Tubo(self.jogo, self.largura, posY_espaco, tam_espaco, False, red=tubo_vermelho)

        self.tubos.add(tubo1, tubo2)
        self.todas_sprites.add(tubo1, tubo2)

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)            
            if event.type == QUIT:
                self.jogo.rodando = False
                self.rodando_derrota = False

            if event.type == KEYDOWN:
                # Voltar para o menu
                if event.key == K_ESCAPE:
                    self.jogo.mudar_tela("menu")
                # Pausar o jogo
                if event.key == K_p:
                    self.pause.pressionar()
                    self.jogo.mudar_tela("pause")

                # Controlar os Birds
                for bird in self.birds.sprites():
                    if event.key == bird.teclas[0]:
                        bird.pular()

                    if event.key == bird.teclas[1]:
                        if self.jogo.registro_config['paraquedas']: bird.paraquedar()

                if event.key in (K_SPACE, K_KP_ENTER, K_RETURN) and self.rodando_derrota:
                    self.__init__(self.jogo)


            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                if self.pause.rect.collidepoint(pos_mouse):
                    self.pause.pressionar()
                if self.rodando_derrota and self.restart.rect.collidepoint(pos_mouse):
                    self.__init__(self.jogo)
            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                if self.pause.precionado:
                    self.pause.despressionar()
                    if self.pause.rect.collidepoint(pos_mouse): self.jogo.mensagens['pause'].rodar()

    def atualizar(self):
        if not self.rodando_derrota:
            super().atualizar()

            # Adicionar tubos
            self.time_tubos -= 1
            if self.time_tubos <= 0:
                self.time_tubos = cst.FREQUENCIA_TUBOS
                self.adicionar_tubos()

            # Aumentar pontuação
            for bird in self.birds.sprites():
                prox_tubo = bird.get_prox_tubo(self.tubos.sprites())
                if prox_tubo is not bird.prox_tubo:
                    if bird.prox_tubo is not None:
                        bird.pontuacao += 1
                        if bird is self.bird_principal: self.jogo.tocar_som(cst.SOM_PONTO)
                    bird.prox_tubo = prox_tubo

                # Bot decide oque vai fazer
                if bird.bot:
                    try:
                        tubos_frente = [tubo for tubo in self.tubos.sprites() if tubo.rect.right > bird.rect.left]
                        distanciaX = tubos_frente[0].rect.centerx - bird.rect.centerx
                        distanciaY = tubos_frente[0].y_espaco - bird.rect.centery

                        bird.tomar_decisao(distanciaX, distanciaY, tubos_frente[0].tam_espaco)
                    except:
                        bird.tomar_decisao(self.largura//2, self.altura//2 - bird.rect.centery, self.altura)

                # Matar Bird
                bird.matar(self.tubos.sprites(), self.altura - cst.ALTURA_CHAO*cst.ESCALA)

            # Terminar jogo
            if len(self.birds) == 1 and self.birds.sprites()[0].morto or len(self.birds) == 0:
                self.rodando_derrota = True

    def desenhar(self):
        super().desenhar()
        self.mostrar_numeros(self.bird_principal.pontuacao, self.largura//16, 20)
        
        if self.jogo.registro_config['mostrar_nomes']:
            for bird in self.birds:
                self.mostrar_texto(bird.nome, cst.BRANCO, bird.rect.centerx, bird.rect.centery -32, 18, bold=True, center=True)
        
        if self.rodando_derrota:
            self.mostrar_imagem(cst.GAMEOVER, self.largura//2, self.altura//2)
            self.restart.desenhar(self.tela)

class Pause(Mensagem):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.botoes = pg.sprite.Group()

        # Botões
        self.ajuda = spr.Botao_Caseiro(self.fundo_rect.x +20, self.fundo_rect.y +80, 44, 44, '?', cst.AZUL, tam_texto=32)
        self.som = spr.Botao((self.fundo_rect.right -64, self.fundo_rect.y +80), 'som')
        self.menu = spr.Botao((self.fundo_rect.centerx -38, self.fundo_rect.centery - 80*cst.ESCALA), 'menu')
        self.settings = spr.Botao((self.fundo_rect.centerx -49, self.fundo_rect.centery), 'settings')
        self.restart = spr.Botao_Caseiro(self.fundo_rect.centerx -50, self.fundo_rect.centery + 80*cst.ESCALA, 100, 44, 'Restart', cst.AMARELO)
        self.exit = spr.Botao((self.fundo_rect.centerx -38, self.fundo_rect.centery + 160*cst.ESCALA), 'exit')

        self.botoes.add(self.som, self.menu, self.settings, self.exit)

    def eventos(self):
        for event in pg.event.get():
            self.eventos_padrao(event)
            
            if event.type == KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.jogo.tela_atual = self.jogo.telas["gameplay"]
                    self.rodando = False

            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites() + [self.ajuda, self.restart]:
                    if botao.rect.collidepoint(pos_mouse):
                        botao.pressionar()

            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                # Botão de som
                if self.som.precionado:
                    self.som.despressionar()
                    if self.som.rect.collidepoint(pos_mouse): self.jogo.alternar_mudo()
                # Botão de menu
                if self.menu.precionado:
                    self.menu.despressionar()
                    if self.menu.rect.collidepoint(pos_mouse):
                        self.jogo.mudar_tela("menu")
                        self.rodando = False
                        self.jogo.rodando_treino = False
                        self.jogo.rodando_treinamento = False
                # Botão de settings
                if self.settings.precionado:
                    self.settings.despressionar()
                    if self.settings.rect.collidepoint(pos_mouse):
                        self.jogo.mudar_tela("config")
                        self.rodando = False
                        self.jogo.rodando_treino = False
                        self.jogo.rodando_treinamento = False
                # Botão de restart
                if self.restart.precionado:
                    self.restart.despressionar()
                    if self.restart.rect.collidepoint(pos_mouse):
                        self.jogo.tela_atual.__init__(self.jogo)
                        self.rodando = False
                        self.jogo.rodando_treino = False
                # Botão de exit
                if self.exit.precionado:
                    self.exit.despressionar()
                    if self.exit.rect.collidepoint(pos_mouse):
                        self.rodando = False

    def desenhar(self):
        super().desenhar()
        self.desenhar_fundo_config('Pausado')

        self.botoes.draw(self.tela)
        self.ajuda.desenhar(self.tela)
        self.restart.desenhar(self.tela)
        self.desenhar_LD(self.largura - 204, 105)

class CheckpointerSimples(neat.Checkpointer):
    def __init__(self, filename=os.path.join(cst.DIR_CHECKPOINTS, "checkpoint.pkl"), generation_interval=1):
        self.filename = filename
        self.generation_interval = generation_interval
        self.last_generation_checkpointed = None

    def start_generation(self, generation):
        self.generation = generation

    def end_generation(self, config, population, species_set):
        if self.last_generation_checkpointed is None or \
           self.generation - self.last_generation_checkpointed >= self.generation_interval:

            self.save_checkpoint(config, population, species_set, self.generation)
            self.last_generation_checkpointed = self.generation

    def save_checkpoint(self, config, population, species_set, generation):
        with open(self.filename, 'wb') as f:
            pickle.dump((config, population, species_set, generation), f)
        print(f"[CheckpointerSimples] Salvou em: {self.filename}")

    @staticmethod
    def carregar_ultimo_checkpoint(filename=os.path.join(cst.DIR_LOCAL, "checkpoint.pkl")):
        with open(filename, 'rb') as f:
            config, population, species_set, generation = pickle.load(f)

        pop = neat.Population(config, (population, species_set, generation))
        return pop

def criar_populacao(jogo):
    CONFIG = neat.config.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        os.path.join(cst.DIR_CONFIG, jogo.check_ativo['config'])
    )
    # Verificar checkpoint ativo
    caminho_check = os.path.join(cst.DIR_CHECKPOINTS, jogo.check_ativo['check'])
    caminho_campeao = os.path.join(cst.DIR_CAMPEOES, jogo.check_ativo['campeao'])

    try:
        populacao = CheckpointerSimples.carregar_ultimo_checkpoint(caminho_check)
    except:
        populacao = neat.Population(CONFIG)

    populacao.add_reporter(neat.StdOutReporter(True))
    populacao.add_reporter(neat.StatisticsReporter())

    # Salvar Chekpoint
    checkpointer = CheckpointerSimples(caminho_check, jogo.check_ativo['intervalo_salvamento'])
    populacao.add_reporter(checkpointer)

    # Rodar treinamento
    jogo.rodando_treinamento = True
    for _ in range(jogo.check_ativo['max_geracoes']):
        jogo.check_ativo['geracao'] = populacao.generation
        campeao = populacao.run(jogo.rodar_treino, 1) # Rodar o treinamento e salvar campeão
        
        if not jogo.rodando_treinamento:
            break # Interromper treinamento
    
    print("Salvando campeão em:", caminho_campeao)
    with open(caminho_campeao, "wb") as f:
        pickle.dump(campeao, f)
        print("Salvo com sucesso!")

# Tela de Treino da IAcheckpoint 
class Treino_IA(Gameplay):
    def __init__(self, jogo):
        self.jogo = jogo
        self.largura = self.jogo.largura
        self.altura = self.jogo.altura
        self.tela = self.jogo.tela

        self.record = 0
        
    def criar_sprites(self, genomas, config):
        self.genomas = genomas
        self.config = config
        self.time_tubos = cst.FREQUENCIA_TUBOS
        self.tubos_verdes_adicionados = 0
        Tela.criar_sprites(self)
        
        # Base
        for i in range(int(self.largura//(336*cst.ESCALA)+2)):
            self.todas_sprites.add(spr.Base(self.jogo, i*334*cst.ESCALA, int(self.largura//(336*cst.ESCALA)+2)))
        # Tubos
        self.tubos = pg.sprite.Group()
        self.adicionar_tubos()
        # Botoes
        self.pause = spr.Botao((self.largura -97 - 10*cst.ESCALA, 10*cst.ESCALA), 'pause')
        self.todas_sprites.add(self.pause)

        # Bird / Bots
        self.birds = pg.sprite.Group()
        for i, genoma in genomas:
            genoma.fitness = 0
            rede = neat.nn.FeedForwardNetwork.create(genoma, config)
            registro = {
                'nome': f'Bot {i}',
                'cor': random.choice(['yellow', 'blue', 'red']),
                'teclas': [None, None],
                'bot': True
            }
            bot = spr.Bird(self.jogo, registro, genoma, rede)

            self.birds.add(bot)
            self.todas_sprites.add(bot)
        print(f'Birds criados: {len(self.birds.sprites())}')

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)            
            if event.type == QUIT:
                pg.quit()
                exit()
            if event.type == VIDEORESIZE:
                self.criar_sprites(self.genomas, self.config)

            if event.type == KEYDOWN:
                # Voltar para o menu
                if event.key == K_ESCAPE:
                    self.jogo.mudar_tela("menu")
                # Pausar o jogo
                if event.key == K_p:
                    self.pause.pressionar()
                    self.jogo.mudar_tela("pause")


            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                if self.pause.rect.collidepoint(pos_mouse):
                    self.pause.pressionar()
            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                if self.pause.precionado:
                    self.pause.despressionar()
                    if self.pause.rect.collidepoint(pos_mouse): self.jogo.mensagens['pause'].rodar()

    def atualizar(self):
        Tela.atualizar(self)

        # Adicionar tubos
        self.time_tubos -= 1
        if self.time_tubos <= 0:
            self.time_tubos = cst.FREQUENCIA_TUBOS
            self.adicionar_tubos()

        # Birds
        for bird in self.birds.sprites():
            # Pular ou não pular?
            try:
                tubos_frente = [tubo for tubo in self.tubos.sprites() if tubo.rect.right > bird.rect.left]
                distanciaX = tubos_frente[0].rect.centerx - bird.rect.centerx
                distanciaY = tubos_frente[0].y_espaco - bird.rect.centery

                bird.tomar_decisao(distanciaX, distanciaY, tubos_frente[0].tam_espaco)
            except:
                bird.tomar_decisao(self.largura//2, self.altura//2 - bird.rect.centery, self.altura)
            
            # Matar Bird
            bird.matar(self.tubos.sprites(), self.altura - cst.ALTURA_CHAO*cst.ESCALA)

            # Aumentar pontuação
            prox_tubo = bird.get_prox_tubo(self.tubos.sprites())
            if prox_tubo is not bird.prox_tubo:
                if bird.prox_tubo is not None:
                    bird.pontuacao += 1
                    bird.genoma.fitness += 1
                bird.prox_tubo = prox_tubo

        # Terminar jogo
        if len(self.birds) == 1 and self.birds.sprites()[0].morto or len(self.birds) == 0:
            self.record = max(self.birds.sprites()[0].pontuacao if len(self.birds) != 0 else self.record, self.record)
            self.jogo.rodando_treino = False

    def desenhar(self, atualizar=True):
        Tela.desenhar(self)
        if len(self.birds.sprites()) > 0:
            self.mostrar_numeros(self.birds.sprites()[0].pontuacao, self.largura//16, 20)
            try:
                tubos_frente = [tubo for tubo in self.tubos.sprites() if tubo.rect.right > self.birds.sprites()[0].rect.left]
                TuboX = tubos_frente[0].rect.centerx
                TuboY = tubos_frente[0].y_espaco
                BirdX = self.birds.sprites()[0].rect.centerx
                BirdY = self.birds.sprites()[0].rect.centery
                pg.draw.line(self.tela, cst.VERMELHO, (BirdX, TuboY), (TuboX, TuboY))
                pg.draw.line(self.tela, cst.VERDE, (BirdX, BirdY), (BirdX, TuboY))
            except:
                pass
            
        self.mostrar_texto('Record: ', cst.BRANCO, self.largura//16, 64, 18, bold=True)
        self.mostrar_numeros(self.record, self.largura//16 +68, 64, 0.5*cst.ESCALA)
        
        self.mostrar_texto('Geração: ', cst.BRANCO, self.largura -97 - 10*cst.ESCALA, 64, 18, bold=True)
        self.mostrar_numeros(self.jogo.check_ativo['geracao'], self.largura -20 - 10*cst.ESCALA, 64, 0.5*cst.ESCALA)
        
        self.mostrar_texto('Vivos: ', cst.BRANCO, self.largura -97 - 10*cst.ESCALA, 96, 18, bold=True)
        self.mostrar_numeros(len(self.birds.sprites()), self.largura -46 - 10*cst.ESCALA, 96, 0.5*cst.ESCALA)

        if atualizar: pg.display.flip()
