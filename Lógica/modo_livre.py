import pygame as pg
from pygame.locals import *

import constantes as cst
import spr
import utilitarios as utils

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from _Modulos import ecras
from _Modulos import PGutilitarios

class Livre(ecras.Ecra):
    def __init__(self, jogo) -> None:
        super().__init__(jogo, ecras.SCROLLX, ecras.SCROLLY)

        self.selecionado = None
        self.criando_fio = None

        self.section = Section(self)

    def criar_sprites(self):
        super().criar_sprites()
        self.conectores = pg.sprite.Group()
        self.interruptores = pg.sprite.Group()
        self.lampadas = pg.sprite.Group()
        self.portas = pg.sprite.Group()
        self.fios = []

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)
            self.section.eventos(event)

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.jogo.mudar_ecra("menu")

            pos_mouse = pg.mouse.get_pos()
            if event.type == MOUSEBUTTONDOWN:
                if event.button == 1:
                    # Criar fios
                    if self.section.colocar_fios.ativo and self.criando_fio is None:
                        fio = spr.Fio(self, len(self.fios)+1)
                        self.criando_fio = fio ; self.fios.append(fio)
                    # Cancelar criação do fio
                    if self.criando_fio is not None and not self.section.colocar_fios.ativo:
                        self.criando_fio.kill()

                    for conect in self.conectores.sprites():
                        if conect.rect.collidepoint(pos_mouse):
                            # Selecionar objetos
                            if not any([botao.ativo for botao in self.section.botoes_livres]):
                                self.selecionado = conect

                            # Ligar interruptor
                            elif self.section.click.ativo:
                                for interruptor in self.interruptores:
                                    if interruptor.rect.collidepoint(pos_mouse):
                                        interruptor()

                            # Apagar objetos
                            elif self.section.apagar.ativo:
                                # Apagar fios conectados ao objeto
                                if hasattr(conect, 'saids'):
                                    for said in conect.saids:
                                        conectores = said['conectores'].copy()
                                        for c in conectores:
                                            c.kill()
                                if hasattr(conect, 'ents'):
                                    for ent in conect.ents:
                                        conectores = ent['conectores'].copy()
                                        for c in conectores:
                                            c.kill()
                                conect.kill()

                            # Criando fios
                            elif self.criando_fio is not None:
                                # Conectou a entrada do fio na saida de uma porta
                                if hasattr(conect, 'saids'):
                                    for i, said in enumerate(conect.saids):
                                        if said['rect'].collidepoint(pos_mouse) and self.criando_fio.ent['conector'] is None:
                                            fio = self.criando_fio
                                            fio.ent['conector'] = conect; fio.ent['i'] = i
                                            fio.ent['pos'] = said['rect'].center
                                            said['conectores'].append(fio)
                                            fio(fio.ent['conector'].saids[fio.ent['i']]['ativo'])
                                            if self.criando_fio.said['conector'] is not None:
                                                fio.criando = False
                                                self.criando_fio = None
                                            break
                                # Conectou a saida do fio na entrada de uma porta
                                if hasattr(conect, 'ents'):
                                    for i, ent in enumerate(conect.ents):
                                        if ent['rect'].collidepoint(pos_mouse) and self.criando_fio.said['conector'] is None:
                                            fio = self.criando_fio
                                            fio.said['conector'] = conect; fio.said['i'] = i
                                            fio.said['pos'] = ent['rect'].center
                                            ent['conectores'].append(fio) # Adicionar o fio à porta
                                            if self.criando_fio.ent['conector'] is not None:
                                                fio.criando = False
                                                self.criando_fio = None
                                                fio(fio.ent['conector'].saids[fio.ent['i']]['ativo'])
                                            break 
            if event.type == MOUSEBUTTONUP:
                self.selecionado = None

            if event.type == MOUSEMOTION:
                # Movimentar objetos na tela
                if self.selecionado is not None:
                    self.selecionado.rect_original.centerx = event.pos[0] - self.sx
                    self.selecionado.rect_original.centery = event.pos[1] - self.sy

    def atualizar(self):
        for fio in self.fios: fio.update() # Atualizar fios
        super().atualizar()

    def desenhar(self):
        super().desenhar()

        for fio in self.fios:
            fio.desenhar(self.tela)

        self.section.desenhar(self.tela)

class Section:
    def __init__(self, ecra) -> None:
        self.ecra = ecra
        self.jogo = ecra.jogo

        self.mostrando = True

        self.largura = self.ecra.largura//4
        self.altura = self.ecra.altura
        self.off_alt = self.altura//24
        
        self.rect = pg.Rect(0, 0, self.largura, self.altura)
        self.titulo_rect = pg.Rect(0, 0, self.largura, self.off_alt*4)
        self.intlap_rect = pg.Rect(0, self.off_alt*4, self.largura, self.off_alt*6)
        self.secoes_rect = pg.Rect(0, self.off_alt*10, self.largura, self.off_alt*1)
        self.portas_rect = pg.Rect(0, self.off_alt*11, self.largura, self.off_alt*13)

        self.tam_conect = self.largura//3
        self.intlap_rects = {
            'interruptor': pg.Rect(0, 0, self.tam_conect, self.tam_conect),
            'lampada': pg.Rect(0, 0, self.tam_conect, self.tam_conect)
        }
        self.intlap_rects['interruptor'].center = (int(self.largura*(1/4)), self.intlap_rect.centery)
        self.intlap_rects['lampada'].center = (int(self.largura*(3/4)), self.intlap_rect.centery)

        self.secoes_portas = self.jogo.carregar_registro(cst.SECOES_PORTAS)
        self.secoes = {}
        for secao in self.secoes_portas.keys():
            font = pg.font.SysFont("consolas", 16)
            w = font.size(secao)[0] + 10
            x = 0 
            for s in self.secoes.values(): 
                x += s['rect'].width +5 

            surface = pg.Surface((w, self.secoes_rect.height))
            rect = surface.get_rect()
            rect.topleft = (x, self.secoes_rect.y +3)

            surface.fill(cst.COR_SECUNDARIA)
            self.jogo.mostrar_texto(surface, secao, surface.get_width()//2, surface.get_height()//2, cst.BRANCO, 16, center=True)

            self.secoes[secao] = {'surface': surface, 'rect': rect}

        self.mudar_secao('Básico')

        self.botoes = pg.sprite.Group()
        self.botoes_livres = pg.sprite.Group()
        self.menu = spr.Botao_semfundo(self, self.largura +33, 33, cst.MENU)
        self.salvar = spr.Botao_semfundo(self, self.largura +33, 88, cst.SALVAR)
        self.reiniciar = spr.Botao_semfundo(self, self.largura +33, 143, cst.REINICIAR)
        self.apagar = spr.Botao_livre(self, self.largura +33, self.altura -33, cst.APAGAR)
        self.colocar_fios = spr.Botao_livre(self, self.largura +33, self.altura -88, cst.FIO)
        self.click = spr.Botao_livre(self, self.largura +33, self.altura -143, cst.CLICK)

        self.section_criar_porta = Section_criar_porta(self.ecra)

    def mudar_secao(self, secao_str: str) -> None:
        self.secao_atual = secao_str

        for key, secao in self.secoes.items():
            cor = cst.COR_PRINCIPAL if key == secao_str else cst.COR_SECUNDARIA
            secao['surface'].fill(cor)
            self.jogo.mostrar_texto(secao['surface'], key, secao['surface'].get_width()//2, secao['surface'].get_height()//2,
                                    cst.BRANCO, 16, center=True)

        self.portas = {}
        for i, item in enumerate(self.secoes_portas[secao_str].items()):
            key, porta = item
            rect = pg.Rect(0, 0, self.tam_conect, self.tam_conect)
            rect.centerx = int(self.largura*(1/4)) if i % 2 == 0 else int(self.largura*(3/4))
            rect.top = self.portas_rect.top + self.tam_conect//3 + (self.tam_conect//3 + self.tam_conect)*(i//2)
            
            surface = pg.Surface((int(porta["w"]*(2/3)), int(porta["h"]*(2/3))))
            surface.fill(porta["cor"])
            self.jogo.mostrar_texto(surface, porta["nome"], surface.get_width()//2, surface.get_height()//2, cst.PRETO, 8, center=True)
            sur_rect = surface.get_rect()
            sur_rect.center = rect.center

            rect_apagar = pg.Rect(0, 0, 16, 16)
            rect_apagar.topright = (rect.topright[0] -2, rect.topright[1] +2)

            self.portas[key] = {'rect': rect, 'surface': surface, 'sur_rect': sur_rect,
                                 'rect_apagar': rect_apagar}

    def eventos(self, event) -> None:
        pos_mouse = pg.mouse.get_pos()

        # Colocar conectores
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            # Trocar de seção
            for key, secao in self.secoes.items():
                if secao['rect'].collidepoint(pos_mouse) and self.secoes_rect.collidepoint(pos_mouse):
                    self.mudar_secao(key)

            if self.intlap_rects['interruptor'].collidepoint(pos_mouse): # Criar interruptor
                self.ecra.selecionado = spr.Interruptor(self.ecra, pos_mouse[0], pos_mouse[1], len(self.ecra.interruptores)+1)
            if self.intlap_rects['lampada'].collidepoint(pos_mouse): # Criar lampada
                self.ecra.selecionado = spr.Lampada(self.ecra, pos_mouse[0], pos_mouse[1], len(self.ecra.lampadas)+1)
            # Verificar click nas portas lógicas
            for key in self.secoes_portas[self.secao_atual].keys():
                rect = self.portas[key]['rect']
                rect_apagar = self.portas[key]['rect_apagar']
                # Colidiu?
                if rect.collidepoint(pos_mouse) and self.portas_rect.collidepoint(pos_mouse):
                    # Excluir portas lógicas
                    if rect_apagar.collidepoint(pos_mouse) and self.secao_atual != 'Básico':
                        del self.portas[key]
                        # Excluir seção caso não houver mais portas lógicas nela
                        if (len(self.secoes_portas[self.secao_atual]) <= 1):
                            del self.secoes_portas[self.secao_atual]
                            self.jogo.salvar_registro(cst.SECOES_PORTAS, self.secoes_portas)
                            self.__init__(self.ecra)
                        else: # excluir apenas a porta
                            del self.secoes_portas[self.secao_atual][key]
                            self.jogo.salvar_registro(cst.SECOES_PORTAS, self.secoes_portas)
                    # Colocar portas lógicas
                    else:
                        self.ecra.selecionado = spr.Porta_Logica(self.ecra, pos_mouse[0], pos_mouse[1],
                                                                 self.secoes_portas[self.secao_atual][key])
                    break

            # Voltar para o menu
            if self.menu.rect.collidepoint(pos_mouse):
                self.jogo.mudar_ecra("menu")
            # Salvar circuito
            if self.salvar.rect.collidepoint(pos_mouse):
                self.section_criar_porta.rodar()
                self.jogo.salvar_registro(cst.SECOES_PORTAS, self.secoes_portas)
                self.__init__(self.ecra)
                
            # Reiniciar circuito
            if self.reiniciar.rect.collidepoint(pos_mouse):
                self.ecra.__init__(self.jogo)

            self.apagar.eventos(event)
            self.colocar_fios.eventos(event)
            self.click.eventos(event)

        if event.type == MOUSEWHEEL:
            # Rolagem das seções
            if self.secoes_rect.collidepoint(pos_mouse) and \
             ((event.y > 0 and list(self.secoes.values())[0]['rect'].left < 0) or \
              (event.y < 0 and list(self.secoes.values())[-1]['rect'].right > self.largura)):
                for secao in self.secoes.values():
                    secao['rect'].x += event.y*12
            # Rolagem das portas
            if self.portas_rect.collidepoint(pos_mouse) and len(self.portas) > 0 and \
             ((event.y > 0 and list(self.portas.values())[0]['rect'].top < self.portas_rect.top +self.tam_conect//3) or \
              (event.y < 0 and list(self.portas.values())[-1]['rect'].bottom > self.portas_rect.bottom -self.tam_conect//3)):
                for porta in self.portas.values():
                    porta['rect'].y += event.y*12
                    porta['sur_rect'].y += event.y*12

    def desenhar(self, tela) -> None:
        self.botoes.draw(tela)

        if self.mostrando:
            # Linhas
            pg.draw.line(tela, cst.COR_PRINCIPAL, self.rect.topright, self.rect.bottomright, 5)
            pg.draw.line(tela, cst.COR_PRINCIPAL, self.titulo_rect.bottomleft, self.titulo_rect.bottomright, 5)
            pg.draw.line(tela, cst.COR_PRINCIPAL, self.intlap_rect.bottomleft, self.intlap_rect.bottomright, 5)

            self.ecra.mostrar_texto("Lógica", self.titulo_rect.centerx,  self.titulo_rect.centery,
                                    cst.BRANCO, tam=32, fonte="consolas", bold=True, center=True) # Título
            
            # Interruptor e lampada
            pg.draw.rect(tela, cst.CINZA, self.intlap_rects['interruptor'], 0, 10)
            pg.draw.rect(tela, cst.CINZA, self.intlap_rects['lampada'], 0, 10)
            self.ecra.mostrar_imagem(cst.INTERRUPTOR_D, self.intlap_rects['interruptor'].centerx, self.intlap_rects['interruptor'].centery)
            self.ecra.mostrar_imagem(cst.LAMPADA_D, self.intlap_rects['lampada'].centerx,  self.intlap_rects['lampada'].centery)

            # Seções
            for secao in self.secoes.values():
                if secao['rect'].right <= self.largura:
                    tela.blit(secao['surface'], secao['rect'])

            # Portas
            for porta in self.portas.values():
                if self.portas_rect.top <= porta['rect'].top <= self.portas_rect.bottom:
                    pg.draw.rect(tela, cst.CINZA, porta['rect'], 0, 10)
                    tela.blit(porta['surface'], porta['sur_rect'])
                    if self.secao_atual != 'Básico':
                        self.ecra.mostrar_imagem(cst.APAGAR, porta['rect_apagar'].centerx, porta['rect_apagar'].centery, escala=0.32)

            # Desenhar selecionado
            if self.ecra.selecionado is not None and self.ecra.selecionado.rect.colliderect(self.rect):
                pg.sprite.Group(self.ecra.selecionado).draw(tela)

class Section_criar_porta(ecras.SubEcra):
    def __init__(self, ecra) -> None:
        self.escala = ecra.jogo.escala
        self.w = self.escala*600
        self.h = self.escala*460
        self.rect = pg.Rect(0, 0, self.w, self.h)
        self.rect.center = (ecra.largura*0.625, ecra.altura*0.5)

        self.pcor = "#00ff00"

        super().__init__(ecra)

    def criar_sprites(self) -> None:
        super().criar_sprites()
        # botão cancelar
        self.rect_cancelar = pg.Rect(self.rect.right -30*self.escala, self.rect.y +10*self.escala, self.escala*20, self.escala*20)
        self.rect_salvar = pg.Rect(self.rect.centerx +20*self.escala, self.rect.bottom -85*self.escala, self.escala*250, self.escala*50)
        # botão salvar
        self.rpl = pg.Rect(self.rect.x +20*self.escala, self.rect.y +20*self.escala, self.escala*270, self.escala*420)
        self.rconfigs = pg.Rect(self.rect.centerx +10*self.escala, self.rect.y +20*self.escala, self.escala*270, self.escala*420)
        # escolher cor
        self.rect_cor = pg.Rect(self.rconfigs.x +20*self.escala, self.rconfigs.y +15*self.escala, self.escala*240, self.escala*50)
        self.caixa_cor = PGutilitarios.Caixa_Texto(self.rect_cor.centerx, self.rect_cor.centery, 10, "consolas", 24, "#00ff00", contorno=0, max_len=7, center=True)
        # escolher nome
        self.caixa_nome = PGutilitarios.Caixa_Texto(self.rconfigs.x +20*self.escala, self.rconfigs.y +160*self.escala, self.escala*240, "consolas", 24, "Nome", cst.PRETO, max_len=16)
        # escolher seção
        self.caixa_secao = PGutilitarios.Caixa_Texto(self.rconfigs.x +20*self.escala, self.rconfigs.y +260*self.escala, self.escala*240, "consolas", 24, "Seção", cst.PRETO, max_len=16)

        self.cor = (0, 0, 250)

    def eventos(self) -> None:
        for event in pg.event.get():
            self.eventos_padrao(event)

            if (event.type == pg.MOUSEBUTTONDOWN):
                pos_mouse = pg.mouse.get_pos()
                # sair
                if (self.rect_cancelar.collidepoint(pos_mouse)):
                    self.rodando = False
                
                # salvar
                if (self.rect_salvar.collidepoint(pos_mouse)):
                    nome = self.caixa_nome.texto
                    secao = self.caixa_secao.texto
                    funcao_circuito = utils.get_funcao_circuito(self.ecra.interruptores.sprites(), self.ecra.lampadas.sprites())
                    pos_ents = [(int(60/(len(self.ecra.interruptores)+1)*i), 55) for i in range(1, len(self.ecra.interruptores)+1)]
                    pos_saids = [(int(60/(len(self.ecra.lampadas)+1)*i), 5) for i in range(1, len(self.ecra.lampadas)+1)]

                    if (secao != "Básico"):
                        if (not secao in self.ecra.section.secoes_portas):
                            self.ecra.section.secoes_portas[secao] = {}
                        self.ecra.section.secoes_portas[secao][nome] = {'nome': nome, 'funcao': funcao_circuito, 'w': 60, 'h': 60, 'cor': self.pcor, 'pos_ents': pos_ents, 'pos_saids': pos_saids}

                        self.rodando = False

            self.caixa_cor.eventos(event)
            if not (self.caixa_cor.selecionado):
                if (len(self.caixa_cor.texto) == 7 and self.caixa_cor.texto[0] == '#'):
                    self.pcor = self.caixa_cor.texto
                else:
                    self.caixa_cor.texto = "#00ff00"
            self.caixa_nome.eventos(event)
            self.caixa_secao.eventos(event)

    def desenhar(self):
        super().desenhar()
        # fundo
        pg.draw.rect(self.ecra.tela, cst.COR_SECUNDARIA, self.rect, 0, 10)
        pg.draw.rect(self.ecra.tela, cst.COR_PRINCIPAL, self.rect, 5, 10)

        self.mostrar_texto("X", self.rect.right -15*self.escala, self.rect.y +15*self.escala, tam=16, bold=True, center=True)

        pg.draw.rect(self.ecra.tela, cst.PRETO, self.rpl, 1)
        pg.draw.rect(self.ecra.tela, cst.BRANCO, self.rconfigs, 0, 10)

        try: pg.draw.ellipse(self.ecra.tela, self.pcor, self.rect_cor)
        except: self.pcor = "#00ff00"; self.caixa_cor.texto = "#00ff00"
        pg.draw.ellipse(self.ecra.tela, cst.PRETO, self.rect_cor, 1)

        self.caixa_cor.desenhar(self.ecra.tela)

        self.mostrar_texto("Nome:", self.rconfigs.x + 10*self.escala, self.rconfigs.y + 130*self.escala, tam=20)
        self.caixa_nome.desenhar(self.ecra.tela)

        self.mostrar_texto("Seção:", self.rconfigs.x + 10*self.escala, self.rconfigs.y + 230*self.escala, tam=20)
        self.caixa_secao.desenhar(self.ecra.tela)

        pg.draw.rect(self.ecra.tela, "#66ff66", self.rect_salvar, 0, 10)
        self.mostrar_texto("SALVAR", self.rect_salvar.centerx, self.rect_salvar.centery, center=True)
