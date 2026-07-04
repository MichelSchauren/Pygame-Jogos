import pygame as pg
import constantes as cst
import random
import os
import neat
import pickle

spritesheet = pg.image.load(cst.SPRITESHEET)

class Dino(pg.sprite.Sprite):
    def __init__(self, pos, cor=cst.BRANCO, genoma=None, rede=None, player=False, direcoes=None):
        super().__init__()

        # Imagens caminhando normalmente
        self.imagens = []
        for i in range(2):
            img = spritesheet.subsurface((1514 + 88*i, 0), (88, 96))
            if cst.MOSTRAR_TREINO: img = pg.transform.scale(img, (88//2, 96//2)).convert_alpha()
            img.fill(cor, special_flags=pg.BLEND_RGBA_MULT)
            self.imagens.append(img)
        # Imagens caminhando agachado
        self.imagens_agachado = []
        for i in range(2):
            img = spritesheet.subsurface((1867 + 118*i, 0), (118, 96))
            img = pg.transform.scale(img, (118//2, 96//2))
            if cst.MOSTRAR_TREINO: img = img.convert_alpha()
            img.fill(cor, special_flags=pg.BLEND_RGBA_MULT)
            self.imagens_agachado.append(img)
        # Imagem pulando
        self.imagem_pulando = spritesheet.subsurface((1338, 0), (88, 96))
        self.imagem_pulando = pg.transform.scale(self.imagem_pulando, (88//2, 96//2))
        if cst.MOSTRAR_TREINO: self.imagem_pulando = self.imagem_pulando.convert_alpha()
        self.imagem_pulando.fill(cor, special_flags=pg.BLEND_RGBA_MULT)
        # Imagem morto
        self.imagem_morto = spritesheet.subsurface((1690, 0), (88, 96))
        self.imagem_morto = pg.transform.scale(self.imagem_morto, (88//2, 96//2))
        if cst.MOSTRAR_TREINO: self.imagem_morto = self.imagem_morto.convert_alpha()
        self.imagem_morto.fill(cor, special_flags=pg.BLEND_RGBA_MULT)
        # IMAGE e RECT
        self.image = spritesheet.subsurface((75, 0), (88, 96)) # Imagem inicial
        self.image = pg.transform.scale(self.image, (88//2, 96//2))
        if cst.MOSTRAR_TREINO: self.image = self.image.convert_alpha()
        self.image.fill(cor, special_flags=pg.BLEND_RGBA_MULT)
        self.rect = self.image.get_rect()
        self.pos_inicial = pos
        self.rect.bottomleft = self.pos_inicial
        # Variaveis
        self.delta_vel = 0
        self.atual = 0
        self.pulando = False
        self.agachado = False
        self.morto = False
        # Player
        self.player = player
        self.direcoes = direcoes
        # IA
        self.genoma = genoma
        self.rede = rede

    def update(self, velocidade=cst.VEL_INICIAL):
        if not self.morto:
            if not self.player: self.genoma.fitness += 0.1 # Aumentar um pouco a fitness do bot
            if not self.player and self.genoma.fitness > 50: self.genoma.fitness += 0.4
            self.mover()
            if not self.pulando:
                self.animar()
        else:
            # Mover para traz
            self.delta_vel += velocidade
            self.rect.x -= int(self.delta_vel)
            self.delta_vel -= int(self.delta_vel)
            if self.rect.right < 0 or not self.player:
                self.kill()

    def escolher_acao(self, proximo_obstaculo, largura_obstaculo, velocidade):
        # ENTRADAS
        input1 = proximo_obstaculo.rect.left - self.rect.right # Distancia entre o Dino e o Obstaculo
        input2 = largura_obstaculo # Largura do obstaculo
        input3 = proximo_obstaculo.rect.top # Altura do obstaculo
        input4 = proximo_obstaculo.rect.bottom # Parte de baixo do obstaculo
        input5 = int(velocidade) # Velocidade do jogo
        input6 = self.rect.top # Altura do Dino
        
        # SAÍDA -1 < x < 1
        if not self.morto:
            output = self.rede.activate((input1, input2, input3, input4, input5, input6))
            if output[0] > 0.5:
                self.pular()
            if output[1] > 0.5:
                self.agachar()
            else:
                self.agachado = False

    def pular(self):
        if self.rect.bottom >= self.pos_inicial[1]:
            self.pulando = True
            self.image = self.imagem_pulando

    def agachar(self):
        if self.rect.bottom <= self.pos_inicial[1]:
            self.pulando = False
            self.agachado = True

    def animar(self):
        self.atual += 0.2
        if self.atual >= 2:
            self.atual = 0
        
        if self.agachado:
            self.image = self.imagens_agachado[int(self.atual)]
        else:
            self.image = self.imagens[int(self.atual)]

    def mover(self):
        # Pular
        if self.pulando:
            self.rect.y -= cst.PULO + (self.rect.bottom-cst.ALTURA_LIMITE)//50
            if self.rect.bottom <= cst.ALTURA_LIMITE:
                self.pulando = False

        # Cair
        elif not self.pulando and self.rect.bottom + cst.GRAVIDADE < self.pos_inicial[1]:
            if self.agachado:
                self.rect.y += cst.GRAVIDADE*2
            else:
                self.rect.y += cst.GRAVIDADE + (self.rect.bottom-cst.ALTURA_LIMITE)//50
        else:
            self.rect.bottom = self.pos_inicial[1]

    def verificar_colisao(self, proximo_obstaculo):
        if pg.sprite.collide_mask(self, proximo_obstaculo) and not self.morto:
            # Morreu
            self.morto = True
            self.image = self.imagem_morto
            if cst.MOSTRAR_TREINO: pg.mixer.Sound(cst.AUDIO_MORTE).play()
            if not self.player:
                # Diminuir o fitness
                if proximo_obstaculo.__class__ is Voador.__class__:
                    self.genoma.fitness -= 8
                else:
                    self.genoma.fitness -= 4

class Chao(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.pos_inicial = pos
        self.delta_vel = 0

        self.image = spritesheet.subsurface((0, 102), (2404, 28))
        self.image = pg.transform.scale(self.image, (2404//2, 28//2))
        if cst.MOSTRAR_TREINO: self.image = self.image.convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.bottomleft = self.pos_inicial

    def update(self, velocidade):
        self.delta_vel += velocidade
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right <= 0:
            self.rect.x = 1200*(cst.QUANT_CHOES-1)

class Cacto_Pequeno(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.delta_vel = 0

        self.imagens = []
        for i in range(6):
            img = spritesheet.subsurface((446 + 34*i, 0), (34, 74))
            img = pg.transform.scale(img, (34//2, 74//2))
            if cst.MOSTRAR_TREINO: img = img.convert_alpha()
            self.imagens.append(img)

        self.image = self.imagens[random.randint(0, 5)]
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

    def update(self, velocidade):
        self.delta_vel += velocidade
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right < 0:
            self.kill()

class Cacto_Grande(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.delta_vel = 0

        self.imagens = []
        for i in range(3):
            img = spritesheet.subsurface((652 + 50*i, 0), (50, 100))
            img = pg.transform.scale(img, (50//2, 100//2))
            if cst.MOSTRAR_TREINO: img = img.convert_alpha()
            self.imagens.append(img)

        self.image = self.imagens[random.randint(0, 2)]
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

    def update(self, velocidade):
        self.delta_vel += velocidade
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right < 0:
            self.kill()

class Conjunto_Cactos(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.delta_vel = 0

        self.image = spritesheet.subsurface((850, 0), (100, 100))
        self.image = pg.transform.scale(self.image, (100//2, 100//2))
        if cst.MOSTRAR_TREINO: self.image = self.image.convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

    def update(self, velocidade):
        self.delta_vel += velocidade
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right < 0:
            self.kill()

class Voador(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.delta_vel = 0

        self.imagens = []
        for i in range(2):
            img = spritesheet.subsurface((260 + 92*i, 2), (92, 80))
            img = pg.transform.scale(img, (92//2, 80//2))
            if cst.MOSTRAR_TREINO: img = img.convert_alpha()
            self.imagens.append(img)

        self.atual = 0
        self.image = self.imagens[self.atual]
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

    def update(self, velocidade):
        self.animar()

        self.delta_vel += velocidade
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right < 0:
            self.kill()

    def animar(self):
        self.atual += 0.02
        if self.atual >= 2:
            self.atual = 0
        self.image = self.imagens[int(self.atual)]

class Numero(pg.sprite.Sprite):
    def __init__(self, numero, pos):
        super().__init__()

        self.imagens = []
        for n in range(12):
            img = spritesheet.subsurface((955 + 20*n, 0), (19, 22))
            self.imagens.append(img)

        self.image = self.imagens[numero]
        self.rect = self.image.get_rect()
        self.rect.topleft = pos

    def mudar_valor(self, numero):
        self.image = self.imagens[numero]

class Nuvem(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.delta_vel = 0

        # aleatorio = random.randint(1, 5)
        largura = 92//2 # aleatorio*92//4
        altura = 32//2 # aleatorio*32//4
        self.image = spritesheet.subsurface((166, 0), (92, 32))
        self.image = pg.transform.scale(self.image, (largura, altura))
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

    def update(self, velocidade):
        self.delta_vel += velocidade/4
        self.rect.x -= int(self.delta_vel)
        self.delta_vel -= int(self.delta_vel)

        if self.rect.right < 0:
            self.kill()

class Botao_Reiniciar(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.image = spritesheet.subsurface((0, 0), (76, 68))
        self.rect = self.image.get_rect()
        self.rect.center = pos

class Game_over(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.image = spritesheet.subsurface((955, 24), (384, 32))
        self.rect = self.image.get_rect()
        self.rect.center = pos

class CheckpointerSimples(neat.Checkpointer):
    def __init__(self, filename=os.path.join(cst.DIRETORIO_LOCAL, "checkpoint.pkl"), generation_interval=1):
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
    def carregar_ultimo_checkpoint(filename=os.path.join(cst.DIRETORIO_LOCAL, "checkpoint.pkl")):
        with open(filename, 'rb') as f:
            config, population, species_set, generation = pickle.load(f)

        pop = neat.Population(config, (population, species_set, generation))
        return pop
