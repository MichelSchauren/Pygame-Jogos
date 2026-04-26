import pygame as pg
from pygame.locals import *

import constantes as cst
import utilitarios as utils

class Botao_menu:
    def __init__(self, texto: str, x: int, y: int, w: int=180, h: int=140) -> None:
        self.rect = pg.Rect(0, 0, w, h)
        self.rect.center = (x, y)
        self.texto = texto
        self.cor = cst.PRETO

    def atualizar(self, jogo, pos_mouse, precionado) -> None:
        if self.rect.collidepoint(pos_mouse):
            self.cor = cst.CINZA
            if precionado[0]:
                jogo.mudar_ecra(self.texto.lower())
        else:
            self.cor = cst.PRETO

    def desenhar(self, ecra) -> None:
        pg.draw.rect(ecra.tela, self.cor, self.rect, 0, 12)
        pg.draw.rect(ecra.tela, cst.BRANCO, self.rect, 5, 12)
        ecra.mostrar_texto(self.texto, self.rect.centerx, self.rect.centery, cst.BRANCO, tam=34, fonte="consolas", bold=True, center=True)

class Botao_livre(pg.sprite.Sprite):
    def __init__(self, ecra, x: int, y: int, img: str):
        super().__init__(ecra.botoes_livres, ecra.botoes)
        self.ecra = ecra

        self.ativo = False

        self.image = pg.Surface((44, 44), pg.SRCALPHA)
        pg.draw.circle(self.image, cst.COR_SECUNDARIA, (22, 22), 22)

        self.img = pg.image.load(img)
        self.img = pg.transform.scale(self.img, (32, 32))
        self.rect_img = self.img.get_rect()
        self.rect_img.center = (22, 22)
        self.image.blit(self.img, self.rect_img)
        
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

    def eventos(self, event) -> False:
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.ativo = not self.ativo
                if self.ativo:
                    for botao in self.ecra.botoes_livres:
                        if botao != self:
                            botao.ativo = False
                            botao.atualizar_cor()

                self.atualizar_cor()
                return True

    def atualizar_cor(self) -> None:
        self.image.fill((0, 0, 0, 0))
        cor = cst.COR_PRINCIPAL if self.ativo else cst.COR_SECUNDARIA
        pg.draw.circle(self.image, cor, (22, 22), 22)
        self.image.blit(self.img, self.rect_img)

class Botao_semfundo(pg.sprite.Sprite):
    def __init__(self, ecra, x: int, y: int, img: str):
        super().__init__(ecra.botoes)

        self.image = pg.Surface((44, 44), pg.SRCALPHA)

        self.img = pg.image.load(img)
        self.img = pg.transform.scale(self.img, (32, 32))
        self.rect_img = self.img.get_rect()
        self.rect_img.center = (22, 22)
        self.image.blit(self.img, self.rect_img)
        
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

class Lampada(pg.sprite.Sprite):
    def __init__(self, tela, x: int, y: int, identificacao: int) -> None:
        self.tela = tela
        self.ident = identificacao
        super().__init__(tela.todas_sprites, tela.conectores, tela.lampadas)

        self.imagens = [pg.image.load(cst.LAMPADA_D), pg.image.load(cst.LAMPADA_L)]
        self.image = self.imagens[0]
        self.rect_original = self.image.get_rect()
        self.rect_original.center = (x, y)
        self.rect = self.rect_original.copy()
        rect_ent = pg.Rect(0, 0, 16, 16)
        rect_ent.center = (self.rect.centerx, self.rect.centery-4)

        self.ents = [{'ativo': False, 'pos': (22, 42), 'rect': rect_ent, 'conectores': []}]

    def update(self) -> None:
        # Atualizar posição da lampada
        sx = self.tela.sx
        sy = self.tela.sy
        self.rect.center = (self.rect_original.centerx + sx, self.rect_original.centery + sy)
        # Atualizar posição das entradas
        for ent in self.ents:
            ent['rect'].centerx = self.rect.x + ent['pos'][0]
            ent['rect'].centery = self.rect.y + ent['pos'][1]
            for conect in ent['conectores']:
                conect.said['pos'] = ent['rect'].center

    def __call__(self, e: int=0) -> None:
        self.ents[e]['ativo'] = any([fio.ent['ativo'] for fio in self.ents[e]['conectores']])
        self.image = self.imagens[int(self.ents[0]['ativo'])]

    def get_funcao(self) -> None:
        if len(self.ents[0]['conectores']) > 1:
            funcoes = [fio.get_funcao() for fio in self.ents[0]['conectores']]
            return utils.any_juntar_funcoes(funcoes)
        elif len(self.ents[0]['conectores']) == 1:
            return self.ents[0]['conectores'][0].get_funcao()
        else:
            return "[False]"

class Interruptor(pg.sprite.Sprite):
    def __init__(self, tela, x: int, y: int, identificacao: int) -> None:
        self.tela = tela
        self.ident = identificacao
        super().__init__(tela.todas_sprites, tela.conectores, tela.interruptores)

        self.imagens = [pg.image.load(cst.INTERRUPTOR_D), pg.image.load(cst.INTERRUPTOR_L)]
        self.image = self.imagens[0]
        self.rect_original = self.image.get_rect()
        self.rect_original.center = (x, y)
        self.rect = self.rect_original.copy()
        rect_said = pg.Rect(0, 0, 16, 16)
        rect_said.center = self.rect.midtop

        self.saids = [{'ativo': False, 'pos': self.rect.midtop, 'rect': rect_said, 'conectores': []}]

    def update(self) -> None:
        # Atualizar posição do interruptor
        sx = self.tela.sx
        sy = self.tela.sy
        self.rect.center = (self.rect_original.centerx + sx, self.rect_original.centery + sy)
        # Atualizar posição das saidas
        for said in self.saids:
            said['rect'].center = self.rect.midtop
            for conect in said['conectores']:
                conect.ent['pos'] = said['rect'].center
    
    def __call__(self, e: bool=None) -> None:
        for said in self.saids:
            self.saids[0]['ativo'] = not self.saids[0]['ativo'] if e is None else e
            self.image = self.imagens[int(self.saids[0]['ativo'])]
            for conect in said['conectores']: 
                conect(self.saids[0]['ativo'])
            said['ativo'] = self.saids[0]['ativo']

    def get_funcao(self, i: int=0) -> None:
        return f'[i{self.ident}]'

class Fio:
    def __init__(self, ecra, identificacao: int):
        self.ecra = ecra
        self.criando = True
        self.ident = identificacao
        self.cores = [cst.COR_FIO_D, cst.COR_FIO_L]

        self.ent = {'ativo': False, 'pos': None, 'conector': None, 'i': -1}
        self.said = {'ativo': False, 'pos': None, 'conector': None, 'i': -1}

    def update(self):
        if self.criando:
            pos_mouse = pg.mouse.get_pos()
            if self.ent['conector'] is None: self.ent['pos'] = pos_mouse
            if self.said['conector'] is None: self.said['pos'] = pos_mouse

    def desenhar(self, tela):
        if self.ent['pos'] is not None and self.said['pos'] is not None:
            pg.draw.line(tela, self.cores[int(self.ent['ativo'])], self.ent['pos'], self.said['pos'], 9)

    def __call__(self, e: bool) -> None:
        self.ent['ativo'] = e
        self.said['ativo'] = e
        if self.said['conector'] is not None:
            self.said['conector'](e=self.said['i'])

    def get_funcao(self) -> None:
        return self.ent['conector'].get_funcao(self.ent['i'])
    
    def kill(self) -> None:
        if self in self.ecra.fios: self.ecra.fios.remove(self)
        if self.ecra.criando_fio is self: self.ecra.criando_fio = None

        if self.ent['conector'] is not None: self.ent['conector'].saids[ self.ent['i']]['conectores'].remove(self)
        if self.said['conector'] is not None: self.said['conector'].ents[ self.said['i']]['conectores'].remove(self)

# Essa po**a deu trabalho
class Porta_Logica(pg.sprite.Sprite):
    def __init__(self, tela, x: int, y: int, registro: dict) -> None:
        self.tela = tela
        self.jogo = tela.jogo
        super().__init__(tela.todas_sprites, tela.conectores, tela.portas)

        self.nome = registro["nome"]
        self.cor = registro["cor"]

        self.funcao = eval(registro["funcao"])
        self.funcao.__source__ = registro["funcao"]

        self.ents = [{'ativo': False, 'pos': pos, 'rect': None, 'conectores': []} for pos in registro["pos_ents"]]
        self.saids = [{'ativo': False, 'pos': pos, 'rect': None, 'conectores': []} for pos in registro["pos_saids"]]
        
        self.image = pg.Surface((registro["w"], registro["h"]))
        self.image.fill(self.cor)
        self.jogo.mostrar_texto(self.image, self.nome, registro["w"]//2, registro["h"]//2, cst.PRETO, 8, bold=True, center=True)

        for ent in self.ents:
            surface = pg.Surface((11, 11))
            surface.fill(cst.PRETO)
            ent['rect'] = surface.get_rect()
            ent['rect'].center = ent['pos']
            self.image.blit(surface, ent['rect'])

        for said in self.saids:
            surface = pg.Surface((11, 11))
            surface.fill(cst.PRETO)
            said['rect'] = surface.get_rect()
            said['rect'].center = said['pos']
            self.image.blit(surface, said['rect'])

        self.rect_original = self.image.get_rect()
        self.rect_original.center = (x, y)
        self.rect = self.rect_original.copy()

        s = self.__call__()
        for i, said in enumerate(self.saids):
            said['ativo'] = s[i]

    def update(self) -> None:
        # Atualizar posição da porta
        sx = self.tela.sx
        sy = self.tela.sy
        self.rect.center = (self.rect_original.centerx + sx, self.rect_original.centery + sy)
        # Atualizar posição das entradas e saidas da porta
        for ent in self.ents:
            ent['rect'].centerx = self.rect.x + ent['pos'][0]
            ent['rect'].centery = self.rect.y + ent['pos'][1]
            for conect in ent['conectores']:
                conect.said['pos'] = ent['rect'].center
        for said in self.saids:
            said['rect'].centerx = self.rect.x + said['pos'][0]
            said['rect'].centery = self.rect.y + said['pos'][1]
            for conect in said['conectores']:
                conect.ent['pos'] = said['rect'].center

    def __call__(self, e: int=-1) -> None: # a lógica disso aqui me quebro a cabeça
        if e != -1:
            self.ents[e]['ativo'] = any([fio.ent['ativo'] for fio in self.ents[e]['conectores']])
        else:
            for ent in self.ents:
                ent['ativo'] = any([fio.ent['ativo'] for fio in ent['conectores']])

        s = self.funcao(*[ent['ativo'] for ent in self.ents])
        for i, saida in enumerate(self.saids):
            if s[i] != saida['ativo']:
                try:
                    saida['ativo'] = s[i]
                    for conect in saida['conectores']:
                        conect(s[i])
                except RecursionError:
                    print(f'Porta {self.nome} entrou em um loop')
                
        return s

    def get_funcao(self, i: int=0) -> None:
        try:
            principal = self.funcao.__source__
            funcoes_param = []
            for ent in self.ents:
                if len(ent['conectores']) > 1:
                    funcoes = [fio.get_funcao() for fio in ent['conectores']]
                    funcoes_param.append(utils.any_juntar_funcoes(funcoes))
                elif len(ent['conectores']) == 1:
                    funcoes_param.append(ent['conectores'][0].get_funcao())
                else:
                    funcoes_param.append('[False]')

            return utils.juntar_funcoes(principal, funcoes_param, i)
        except (RecursionError, SyntaxError):
            print('Há algum loop infinito em seu circuito!')
            return 'False'
