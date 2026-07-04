import pygame as pg
import os
import constantes as cst

import random

class Fundo(pg.sprite.Sprite):
    def __init__(self, x, noite=False):
        super().__init__()

        self.imagens = []
        Idia = pg.image.load(cst.FUNDO_DIA).convert()
        Idia = pg.transform.scale(Idia, (Idia.get_width()*cst.ESCALA, Idia.get_height()*cst.ESCALA))
        self.imagens.append(Idia)
        Inoite = pg.image.load(cst.FUNDO_NOITE).convert_alpha()
        Inoite = pg.transform.scale(Inoite, (Inoite.get_width()*cst.ESCALA, Inoite.get_height()*cst.ESCALA))
        self.imagens.append(Inoite)

        self.image = self.imagens[1 if noite else 0]
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, 0)

class Base(pg.sprite.Sprite):
    def __init__(self, jogo, x, quantbases=int):
        super().__init__()
        self.jogo = jogo
        self.quatbases = quantbases
        self.image = pg.image.load(cst.IMAGEM_CHAO).convert()
        self.image = pg.transform.scale(self.image, (self.image.get_width()*cst.ESCALA, self.image.get_height()*cst.ESCALA))
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, (cst.ALTURA-cst.ALTURA_CHAO)*cst.ESCALA)

    def update(self):
        self.rect.x -= self.jogo.dificuldade['vel_mapa']*cst.ESCALA
        if self.rect.right <= 0:
            self.rect.right = 334*cst.ESCALA * self.quatbases

class Tubo(pg.sprite.Sprite):
    def __init__(self, jogo, x, y_espaco=int, tam_espaco=int, reverso=False, red=False):
        super().__init__()
        self.jogo = jogo
        self.y_espaco = y_espaco
        self.tam_espaco = self.jogo.dificuldade['espaco_red']*cst.ESCALA if red else tam_espaco

        if red:
            self.image = pg.image.load(cst.TUBO_VERMELHO).convert_alpha()
        else:
            self.image = pg.image.load(cst.TUBO_VERDE).convert_alpha()
        self.image = pg.transform.scale(self.image, (self.image.get_width()*cst.ESCALA, self.image.get_height()*cst.ESCALA))
        self.rect = self.image.get_rect()

        self.reverso = reverso
        if reverso: self.image = pg.transform.rotate(self.image, 180)
        self.set_pos(x)

    def update(self):
       self.rect.x -= self.jogo.dificuldade['vel_mapa']*cst.ESCALA
       if self.rect.right <= 0:
           self.kill()

    def set_pos(self, x=cst.LARGURA):
        if self.reverso:
            self.rect.bottomleft = (x, self.y_espaco - self.tam_espaco//2)
        else:
            self.rect.topleft = (x, self.y_espaco + self.tam_espaco//2)

class Bird(pg.sprite.Sprite):
    def __init__(self, jogo, registro, genoma=None, rede=None, principal=False):
        super().__init__()
        self.jogo = jogo
        self.nome = registro['nome']
        self.teclas = registro['teclas']
        
        self.bot = registro['bot'] and genoma and rede
        self.genoma = genoma
        self.rede = rede
        # Imagens e animação
        self.imagens = []
        for arquivo in cst.IMAGENS_BIRD[registro['cor']]:
            img = pg.image.load(arquivo).convert_alpha()
            img = pg.transform.scale(img, (img.get_width()*cst.ESCALA, img.get_height()*cst.ESCALA))
            self.imagens.append(img)
        # Paraquedas
        self.imagem_paraquedas = self.imagens[3]

        self.atual = 0
        self.rotacao = 0
        self.pontuacao = 0
        self.duracao_paraquedas = 0
        self.tempo_paraquedas = self.jogo.dificuldade['tempo_paraquedas']

        self.image = self.imagens[self.atual]
        self.rect = self.image.get_rect()
        if principal:
            pos = (self.jogo.largura//4 + 40, self.jogo.altura//2)
        else:
            pos = (random.randint(int(self.jogo.largura//10), int(self.jogo.largura//4 + 30)), random.randint(int(self.jogo.altura//10), int((self.jogo.altura - cst.ALTURA_CHAO*cst.ESCALA)-self.jogo.altura//4)))
        self.rect.center = pos

        self.altura_inicial = self.rect.centery
        self.pulando = False
        self.paraquedas = False
        self.morto = False
        self.prox_tubo = None

    def update(self):
        self.movimentar()
        self.animar()
        if self.tempo_paraquedas > 0: self.tempo_paraquedas -= 1
        if not self.morto and self.bot: self.genoma.fitness += 0.02

    def animar(self):
        self.atual += 0.1
        if self.atual >= 3:
            self.atual = 0
        if not self.paraquedas:
            self.image = self.imagens[int(self.atual)]
            self.image = pg.transform.rotate(self.image, float(self.rotacao))

    def matar(self, tubos, alt_chao) -> False:
        # Bateu em um tubo
        for tubo in tubos:
            if pg.sprite.collide_mask(self, tubo) and not self.morto:
                self.morto = True
                if not self.bot: self.jogo.tocar_som(cst.SOM_BATIDA)
                if self.bot:
                    self.genoma.fitness -= 1
                return True
        # Caiu no chão
        if self.rect.bottom >= alt_chao:
            self.morto = True
            if not self.bot: self.jogo.tocar_som(cst.SOM_MORTE)
            if self.bot:
                self.genoma.fitness -= 1
            return True

    def pular(self):
        if not self.paraquedas and self.rect.top > 0 and not self.morto:
            self.pulando = True
            self.altura_inicial = self.rect.centery
            self.rotacao = 85
            if not self.bot: self.jogo.tocar_som(cst.SOM_PULO)

    def paraquedar(self):
        if self.tempo_paraquedas == 0 and not self.morto:
            self.tempo_paraquedas = self.jogo.dificuldade['tempo_paraquedas']
            self.pulando = False
            self.paraquedas = True
            self.rotacao = 0
            self.image = self.imagem_paraquedas
            self.rect = self.image.get_rect(center=self.rect.center)
            self.duracao_paraquedas = self.jogo.dificuldade['duracao_paraquedas']
            if not self.bot: self.jogo.tocar_som(cst.SOM_PARAQUEDAS)

    def movimentar(self):
        if self.morto:
            self.rect.x -= self.jogo.dificuldade['vel_mapa']*cst.ESCALA
            if self.rect.bottom < self.jogo.altura - cst.ALTURA_CHAO:
                self.rect.y += cst.VEL_BIRD*cst.ESCALA*2
                self.rotacao -= 15
            if self.rect.right < 0:
                self.kill()
        elif self.pulando: # Pular
            # Se o passaro estiver abaixo da altura limite
            if self.rect.centery > self.altura_inicial - self.jogo.dificuldade['pulo']*cst.ESCALA:
                self.rect.y -= cst.VEL_BIRD*cst.ESCALA
                self.rotacao -= cst.VEL_BIRD
            else:
                self.pulando = False
                self.altura_inicial = self.rect.centery

        elif self.paraquedas: # Paraquedas
            self.duracao_paraquedas -= 1
            if self.duracao_paraquedas <= 0:
                self.paraquedas = False
                self.image = self.imagens[int(self.atual)]
                self.rect = self.image.get_rect(center=self.rect.center)

        else: # Cair / Gravidade
            self.rect.y += cst.VEL_BIRD*cst.ESCALA
            if self.rotacao > -40:
                self.rotacao -= cst.VEL_BIRD

    def get_prox_tubo(self, tubos):
        prox_tubo = None
        for tubo in tubos:
            if tubo.rect.right >= self.rect.left:
                if prox_tubo is None or tubo.rect.right < prox_tubo.rect.right:
                    prox_tubo = tubo
        return prox_tubo

    def tomar_decisao(self, x, y, tam_espaco):          
        output = self.rede.activate((x, y, tam_espaco))
        if output[0] > 0.5:
            self.pular()
        if output[1] > 0.5:
            self.paraquedar()

class Game_over(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        caminho = os.path.join(cst.DIR_SPRITES, 'gameover.png')
        self.image = pg.image.load(caminho).convert_alpha()
        self.image = pg.transform.scale(self.image, (self.image.get_width()*cst.ESCALA, self.image.get_height()*cst.ESCALA))
        self.rect = self.image.get_rect()
        self.rect.center = pos

class Numero(pg.sprite.Sprite):
    def __init__(self, pos=tuple, n=str, escala=cst.ESCALA):
        super().__init__()

        caminho = os.path.join(cst.DIR_SPRITES, f'{n}.png')
        self.image = pg.image.load(caminho)
        self.image = pg.transform.scale(self.image, (self.image.get_width()*escala, self.image.get_height()*escala))
        self.rect = self.image.get_rect()
        self.rect.topleft = pos

class Botao(pg.sprite.Sprite):
    def __init__(self, pos=tuple, botao=str, reverso=False):
        super().__init__()

        spritesheet = pg.image.load(cst.BOTOES).convert_alpha()
        self.parados = spritesheet.subsurface((14, 15), (313, 150))
        self.precionados = spritesheet.subsurface((14, 189), (313, 150))

        self.cordenadas = {
            'settings': ((0, 0), (97, 44)),
            'pessoa': ((163, 0), (44, 44)),
            'bandeira': ((110, 0), (44, 44)),
            'pause': ((216, 0), (97, 44)),
            'play': ((0, 52), (71, 44)),
            'menu': ((79, 52), (76, 44)),
            'seta': ((163, 52), (44, 44)),
            'certo': ((216, 52), (44, 44)),
            'errado': ((269, 52), (44, 44)),
            'exit': ((79, 104), (76, 45)),
            'som': ((216, 104), (44, 44)),
        }

        self.precionado = False
        self.botao_parado = self.parados.subsurface(self.cordenadas[botao][0], self.cordenadas[botao][1])
        self.botao_precionado = self.precionados.subsurface(self.cordenadas[botao][0], self.cordenadas[botao][1])

        if reverso:
            self.botao_parado = pg.transform.flip(self.botao_parado, True, False)
            self.botao_precionado = pg.transform.flip(self.botao_precionado, True, False)

        self.image = self.botao_parado
        self.rect = self.image.get_rect()
        self.rect.topleft = pos

    def pressionar(self):
        self.precionado = True
        self.image = self.botao_precionado

    def despressionar(self):
        self.precionado = False
        self.image = self.botao_parado

class Marcador(Botao):
    def __init__(self, pos=tuple, certo=True):
        super().__init__(pos, 'certo' if certo else 'errado')
        self.certo_parado = self.parados.subsurface(self.cordenadas['certo'][0], self.cordenadas['certo'][1])
        self.errado_parado = self.parados.subsurface(self.cordenadas['errado'][0], self.cordenadas['errado'][1])
        self.certo_precionado = self.precionados.subsurface(self.cordenadas['certo'][0], self.cordenadas['certo'][1])
        self.errado_precionado = self.precionados.subsurface(self.cordenadas['errado'][0], self.cordenadas['errado'][1])
        self.certo = certo

    def pressionar(self):
        self.certo = not self.certo
        self.botao_parado = self.certo_parado if self.certo else self.errado_parado
        self.botao_precionado = self.certo_precionado if self.certo else self.errado_precionado
        super().pressionar()

    def despressionar(self):
        super().despressionar()

class Botao_Caseiro():
    def __init__(self, x, y, largura, altura, texto='botão', cor_fundo=cst.VERDE, cor_texto=cst.BRANCO, tam_texto=16):
        self.rect = pg.Rect(x, y, largura, altura)
        self.texto = texto
        self.cor_fundo = cor_fundo
        self.cor_texto = cor_texto
        self.tam_texto = tam_texto
        self.precionado = False

    def pressionar(self):
        self.precionado = True

    def despressionar(self):
        self.precionado = False

    def desenhar(self, tela):
        pg.draw.rect(tela, self.cor_fundo, self.rect, border_radius=8)
        pg.draw.rect(tela, cst.PRETO, self.rect, 2, border_radius=8)

        fonte = pg.font.match_font(cst.FONTE)
        fonte = pg.font.Font(fonte, self.tam_texto)
        texto_renderizado = fonte.render(self.texto, True, self.cor_texto)
        texto_rect = texto_renderizado.get_rect(center=self.rect.center)
        tela.blit(texto_renderizado, texto_rect)
